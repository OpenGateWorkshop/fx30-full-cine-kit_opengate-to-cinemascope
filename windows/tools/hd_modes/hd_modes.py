"""Which sensor drive mode the FX30 6.01 asks for in each movie setting: read from a saved dumphd session (2026-12-05).

  python -I -B windows/tools/hd_modes/hd_modes.py <session folder or readcheck_result.txt>     (writes hd_modes_report.txt and
                                                                                                  hd_modes_disasm.txt next to it)
  python -I -B windows/tools/hd_modes/hd_modes.py --selftest                                     (a built-in example function)

Needs:  python -m pip install unicorn==2.1.4 capstone==5.0.7     (only on the PC that reads the folder; the kit does not need them)

The read-only library dumphd (windows/dump_hd_modes.cmd) copies, besides the ordinary dump's pages, the two 4 KB pages of coprocessor
code that hold the drive-mode choice (base kit PR #34, contrib/fx30-6.01-1080p-oversample, its static proof):
  RecGetMode   [0x0046bc00, 0x0046bdd4)  in page 0x0046B000   (recording)
  LiveGetMode  [0x00a7c1b8, 0x00a7c2f0)  in page 0x00A7C000   (live view and standby)
This script
  1. says whether the four 1080 HQ instruction sites hold the stock bytes (0x0B20) or 1080 HQ's (0x0820);
  2. disassembles both functions (Thumb-2) into hd_modes_disasm.txt;
  3. runs each function in an emulator (Unicorn) for every value its inputs can usefully take, and lists each distinct path with the
     inputs that lead to it and the drive mode it picks. The inputs are whatever the function reads that is not its own code: the fields
     of the structures its arguments point to ("arg0+0x3f4"), other memory ("mem 0x1234567"), and what the functions it calls return
     ("ret 0x..."). Their candidate values are 0 to 16 and every immediate the function compares with or loads.
  4. marks the path that runs the 1080 HQ sites (in stock firmware: 1080p 59.94p and 50p, mode 0x0B20) and the 4K 60p path (the
     contributor's static proof: the instructions at 0x00a7c2a8 / 0x0046bd78, mode 0x0820). For each mode: the sensor matrix column
     (fx30_reference.json) and what that column is.
What it cannot do by itself: name the frame rate of each input value. The firmware has no names for them. The path that runs the 1080 HQ
sites fixes which values mean 59.94p / 50p; the other values of the same input are the other HD frame rates, and the report lists the
mode each one picks. If a mode other than 0x0B20 (3x3 line skipping) appears there, that rate reads the sensor differently.
Nothing here talks to a camera.
"""
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parents[0] / "camera_tests" / "CT6_memory_read_check" / "helper_fx30" / "fx30_reference.json"
FUNCS = (  # name, page, start, end, the two 1080 HQ sites, the 4K 60p instruction pair
    ("RecGetMode (recording)", 0x46B000, 0x46BC00, 0x46BDD4, (0x46BD9C, 0x46BDA0), (0x46BD78, 0x46BD7C)),
    ("LiveGetMode (live view, standby)", 0xA7C000, 0xA7C1B8, 0xA7C2F0, (0xA7C2B8, 0xA7C2BC), (0xA7C2A8, 0xA7C2AC)),
)
SITE_STOCK = (bytes.fromhex("4ff43266"), bytes.fromhex("4ff43261"))       # MOV.W r6, #0xb20 ; MOV.W r1, #0xb20
SITE_HQ = (bytes.fromhex("4ff40266"), bytes.fromhex("4ff40261"))          # MOV.W r6, #0x820 ; MOV.W r1, #0x820
COLUMN = {1: "1:1, the full 6K read-out (4K 60p class)", 4: "3x3 line skipping (stock 1080p 59.94/50p)"}
ARG = 0x60000000                                  # r0..r3 point into ARG + n * 0x100000 + 0x80000
STACK, STOP = 0x7F000000, 0x7E000000
MAX_RUNS, MAX_INSNS = 60000, 20000


def pages_of(path):
    p = Path(path)
    f = p / "readcheck_result.txt" if p.is_dir() else p
    text = f.read_text(encoding="utf8", errors="replace")
    head = text.split("\n", 1)[0]
    pages = {}
    for ln in text.split("\n"):
        if ln.startswith("cppage "):
            _, name, addr, hx = ln.split(" ", 3)
            pages[int(addr, 16)] = bytes.fromhex(hx.strip())
    return f, head, pages


def modes_info():
    try:
        r = json.loads(REF.read_text(encoding="utf8"))
    except OSError:
        return {}
    out = {}
    for m, col in zip(r["mode_ids"], r["column_map"]):
        out[int(m, 16)] = col
    return out


# ------------------------------------------------------------------------------------------------------------------- disassembly
def disasm(code, base, start, end):
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
    md.skipdata = True
    return [(i.address, i.bytes.hex(), i.mnemonic, i.op_str) for i in md.disasm(code[start - base:end - base], start)]


def candidates(listing, known=()):
    """0 to 16 and every immediate (and its neighbours) the function compares with or subtracts before a compare; never a drive mode,
    so that a mode handed on is never an input passed through."""
    vals = set(range(17))
    for _a, _b, mn, ops in listing:
        if mn.split(".")[0] in ("cmp", "cmn", "tst", "teq", "sub", "subs", "subw"):
            for x in re.findall(r"#(-?0x[0-9a-f]+|-?\d+)", ops):
                v = int(x, 0)
                for w in (v - 1, v, v + 1):
                    if 0 <= w < 1 << 32:
                        vals.add(w)
    return sorted(vals - set(known))


# ------------------------------------------------------------------------------------------------------------------- emulation
class Run:
    def __init__(self):
        self.path, self.reads, self.writes, self.calls, self.r0, self.bad = set(), [], [], [], None, None


def reg_default(n):
    return ARG + n * 0x100000 + 0x80000


def emulate(code_pages, entry, fixed):
    """One run of the function at `entry` with the inputs in `fixed` (others 0). Returns a Run."""
    from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_HOOK_CODE, \
        UC_HOOK_MEM_READ_UNMAPPED, UC_HOOK_MEM_WRITE_UNMAPPED, UC_HOOK_MEM_FETCH_UNMAPPED, UC_PROT_ALL
    from unicorn import arm_const as A
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    r = Run()
    r.inputs = set(fixed.values())
    for a, b in code_pages.items():
        uc.mem_map(a, 0x1000, UC_PROT_ALL)
        uc.mem_write(a, b)
    uc.mem_map(STACK, 0x10000, UC_PROT_ALL)
    uc.mem_map(STOP, 0x1000, UC_PROT_ALL)
    uc.mem_write(STOP, b"\x70\x47" * 0x800)
    for n in range(4):                             # the four register arguments are inputs too; not fixed, each points to its own area
        uc.mem_map(ARG + n * 0x100000, 0x100000, UC_PROT_ALL)
        uc.reg_write((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)[n], fixed.get("r%d" % n, reg_default(n)))
    r.reads += ["r0", "r1", "r2", "r3"]
    uc.reg_write(A.UC_ARM_REG_SP, STACK + 0xF000)
    uc.reg_write(A.UC_ARM_REG_LR, STOP | 1)
    written, stubs, ncall = set(), set(), {}

    def name(addr):
        if ARG <= addr < ARG + 0x400000:
            n, off = divmod(addr - ARG, 0x100000)
            off -= 0x80000
            return "arg%d%s%#x" % (n, "+" if off >= 0 else "-", abs(off))
        return "mem %#x" % addr

    def unmapped(uc_, access, addr, size, value, _):
        page = addr & ~0xFFF
        uc_.mem_map(page, 0x1000, UC_PROT_ALL)
        if access == UC_MEM_FETCH_UNMAPPED:            # a call out of the copied pages: a stub "bx lr" whose r0 is an input
            uc_.mem_write(page, b"\x70\x47" * 0x800)
            stubs.add(page)
        return True

    from unicorn import UC_MEM_FETCH_UNMAPPED

    def on_read(uc_, access, addr, size, value, _):
        if any(a <= addr < a + 0x1000 for a in code_pages) or STACK <= addr < STACK + 0x10000 or (addr & ~0xFFF) in stubs:
            return
        if any(w <= addr < w + s for w, s in written):
            return
        key = name(addr)
        if size == 4 or key not in fixed:
            pass
        r.reads.append(key)
        uc_.mem_write(addr, (fixed.get(key, 0) & ((1 << (8 * size)) - 1)).to_bytes(size, "little"))

    def on_write(uc_, access, addr, size, value, _):
        if STACK <= addr < STACK + 0x10000:
            return
        written.add((addr, size))
        r.writes.append((name(addr), size, value & ((1 << (8 * size)) - 1)))

    def on_code(uc_, addr, size, _):
        if STOP <= addr < STOP + 0x1000:
            r.r0 = uc_.reg_read(A.UC_ARM_REG_R0)
            uc_.emu_stop()
            return
        page = addr & ~0xFFF
        if page in stubs:
            k = ncall.get(addr, 0)
            ncall[addr] = k + 1
            key = "ret %#x#%d" % (addr, k)
            r.calls.append((addr, [uc_.reg_read(x) for x in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)]))
            r.reads.append(key)
            uc_.reg_write(A.UC_ARM_REG_R0, fixed.get(key, 0))
            r.path.add(("call", addr))
            return
        r.path.add(addr)

    uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED | UC_HOOK_MEM_WRITE_UNMAPPED | UC_HOOK_MEM_FETCH_UNMAPPED, unmapped)
    uc.hook_add(UC_HOOK_MEM_READ, on_read)
    uc.hook_add(UC_HOOK_MEM_WRITE, on_write)
    uc.hook_add(UC_HOOK_CODE, on_code)
    try:
        uc.emu_start(entry | 1, STOP + 0x1000, count=MAX_INSNS)
    except UcError as e:
        r.bad = str(e)
    if r.r0 is None and not r.bad:
        r.bad = "did not return within %d instructions" % MAX_INSNS
    r.path = frozenset(r.path)
    return r


def explore(code_pages, entry, cands, known):
    """Every distinct path: [(decisive inputs {name: [values]}, Run)]. Depth-first: the first input a run reads that is not fixed yet is
    tried with every candidate; candidates that give the same instructions AND the same drive modes are one group (a table lookup runs
    the same instructions for every value); each group is followed on."""
    leaves, runs = [], [0]

    def go(fixed, decisive):
        runs[0] += 1
        res = emulate(code_pages, entry, fixed)
        free = [k for k in dict.fromkeys(res.reads) if k not in fixed]
        if not free or res.bad or runs[0] > MAX_RUNS:
            leaves.append((decisive, res))
            return
        k = free[0]
        reg = re.fullmatch(r"r[0-3]", k)
        default = reg_default(int(k[1])) if reg else 0
        groups = {}
        for v in cands + ([default] if reg else []):
            runs[0] += 1
            rr = emulate(code_pages, entry, dict(fixed, **{k: v}))
            groups.setdefault((rr.path, tuple(picked_modes(rr, known))), []).append(v)
        if len(groups) == 1:
            go(dict(fixed, **{k: default}), decisive)
            return
        for vals in groups.values():
            shown = ([v for v in vals if v != default] or ["a pointer"]) if reg else vals
            go(dict(fixed, **{k: vals[0]}), dict(decisive, **{k: shown}))

    go({}, {})
    return leaves, runs[0]


def picked_modes(res, known):
    """The drive modes a run hands on (its result, what it stores, what it passes to a call), but not an input value passed through."""
    vals = [res.r0] + [v for _n, _s, v in res.writes] + [x for _a, args in res.calls for x in args]
    return [v for v in dict.fromkeys(vals) if v in known and v not in res.inputs]


def short(vals, every):
    if vals == ["a pointer"]:
        return "anything else (a pointer)"
    if len(vals) >= len(every):
        return "any"
    if len(vals) > 12:
        rest = sorted(set(every) - set(vals))
        return "anything but " + ", ".join(hex(v) if v > 16 else str(v) for v in rest[:12]) + (" ..." if len(rest) > 12 else "")
    return ", ".join(hex(v) if v > 16 else str(v) for v in vals)


# ------------------------------------------------------------------------------------------------------------------- report
def report(pages, known, out_lines, dis_lines):
    say = out_lines.append
    for name, page, start, end, sites, fourk in FUNCS:
        say("== %s  [%#x, %#x)" % (name, start, end))
        code = pages.get(page)
        if code is None:
            say("   page %#x is not in this session: run dump_hd_modes (the dumphd library), not dump_info." % page)
            continue
        got = tuple(code[a - page:a - page + 4] for a in sites)
        state = ("stock (0x0B20)" if got == SITE_STOCK else "1080 HQ applied (0x0820)" if got == SITE_HQ else
                 "UNEXPECTED bytes %s: another firmware or another patch" % " ".join(g.hex() for g in got))
        say("   1080 HQ sites %#x, %#x: %s" % (sites[0], sites[1], state))
        listing = disasm(code, page, start, end)
        dis_lines.append("== %s" % name)
        dis_lines += ["%08x  %-10s %s %s" % (a, b, m, o) for a, b, m, o in listing]
        dis_lines.append("")
        cands = candidates(listing, known)
        leaves, n = explore({page: code}, start, cands, known)
        say("   %d emulated runs, %d distinct paths:" % (n, len(leaves)))
        for k, (dec, res) in enumerate(leaves, 1):
            modes = picked_modes(res, known)
            tags = []
            if all(a in res.path for a in sites):
                tags.append("RUNS THE 1080 HQ SITES (stock: 1080p 59.94p / 50p)")
            if all(a in res.path for a in fourk):
                tags.append("runs the 4K 60p pair")
            cond = "; ".join("%s = %s" % (key, short(v, cands)) for key, v in dec.items()) or "(no input decides)"
            what = ", ".join("%#06x (column %s: %s)" % (m, known[m], COLUMN.get(known[m], "see the sensor matrix")) for m in modes) or "no known mode"
            say("   %2d. %s" % (k, cond))
            say("       -> %s%s%s" % (what, ("   [" + "; ".join(tags) + "]") if tags else "", ("   !! " + res.bad) if res.bad else ""))
            say("          returns %s; second argument of each call: %s" % ("%#x" % res.r0 if res.r0 is not None else "-",
                                                                         ", ".join("%#x(%#x)" % (a, args[1]) for a, args in res.calls) or "no call"))
        say("")


SELFTEST_CODE = bytes.fromhex(
    "10000000010000005a00000001000000d0f8f42322f00102022a02bf4ff4026008607047d0f8fc23013a042a07d24bf66440c0f2460050f822000860704710b5"
    "d0f8f8030c4694f5dbf9024621464ff4fc60002a08bf40f2e270bde8104008607047d4d4200b0000c00b0000e00a0000200b0000")


def selftest():
    """A small function built for this test (zig cc, Thumb-2, at 0x46bc10): arg0+0x3f4 in {2, 3} -> 0x820; else arg0+0x3fc 1 or 4 ->
    0xb20, 2 -> 0xbc0, 3 -> 0xae0 (a table in the page); else the result of a call out of the page decides 0x7e0 / 0x7e2."""
    page = bytearray(0x1000)
    page[0xC00:0xC00 + len(SELFTEST_CODE)] = SELFTEST_CODE
    known = {0x820: 1, 0xb20: 4, 0xbc0: 4, 0xae0: 4, 0x7e0: 0, 0x7e2: 0}
    cands = candidates(disasm(bytes(page), 0x46B000, 0x46BC10, 0x46BC62), known)
    leaves, n = explore({0x46B000: bytes(page)}, 0x46BC10, cands, known)
    got = sorted(repr((tuple(sorted((k, tuple(v) if len(v) < 5 else "many") for k, v in dec.items())), tuple(picked_modes(r, known))))
                 for dec, r in leaves)
    want = sorted(repr(w) for w in [
        ((("arg0+0x3f4", (2, 3)),), (0x820,)),
        ((("arg0+0x3f4", "many"), ("arg0+0x3fc", (1, 4))), (0xb20,)),
        ((("arg0+0x3f4", "many"), ("arg0+0x3fc", (2,))), (0xbc0,)),
        ((("arg0+0x3f4", "many"), ("arg0+0x3fc", (3,))), (0xae0,)),
        ((("arg0+0x3f4", "many"), ("arg0+0x3fc", "many"), ("ret %#x#0" % 0x200000, (0,))), (0x7e2,)),
        ((("arg0+0x3f4", "many"), ("arg0+0x3fc", "many"), ("ret %#x#0" % 0x200000, "many")), (0x7e0,)),
    ])
    ok = got == want and all(not r.bad for _d, r in leaves)
    print("selftest: %d runs, %d paths: %s" % (n, len(leaves), "as expected" if ok else "NOT as expected"))
    if not ok:
        for g in got:
            print("  got ", g)
        for w in want:
            print("  want", w)
    return 0 if ok else 1


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if len(argv) != 1:
        print(__doc__)
        return 2
    f, head, pages = pages_of(argv[0])
    out, dis = ["hd_modes.py on %s" % f, "first line: %s" % head, ""], []
    if "hd-modes" not in head:
        out.append("!! this result is not from the dumphd library (its first line says 'fx30read_v2 hd-modes dump').")
    report(pages, modes_info(), out, dis)
    (f.parent / "hd_modes_report.txt").write_text("\n".join(out) + "\n", encoding="utf8")
    if dis:
        (f.parent / "hd_modes_disasm.txt").write_text("\n".join(dis) + "\n", encoding="utf8")
    print("\n".join(out))
    print("Written: %s and %s" % (f.parent / "hd_modes_report.txt", f.parent / "hd_modes_disasm.txt"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

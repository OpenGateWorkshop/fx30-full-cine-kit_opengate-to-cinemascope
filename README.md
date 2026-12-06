# FX30 cinema kit: open gate, cinema bands and a guided app (firmware 6.01)

For the Sony FX30 (ILME-FX30) on firmware **6.01**. This kit adds three things to the camera:

- a **3:2 open gate** at 3.8K or 5.7K;
- **cinema aspect-ratio bands**, recorded at their real size;
- **higher bit rates**.

A guided desktop app runs it in one click. The kit changes only the camera's running memory: take the battery out and the camera
is stock again.

It is built on the [FX30 open-gate kit by ArcaneLantern](https://github.com/ArcaneLantern/fx30-open-gate-test). That kit is the
foundation of everything here: the access method, the runner, the firmware map, the open-gate and 5.7K states. Its own README is
kept as [README-BASE-KIT.md](README-BASE-KIT.md). Where a file of the kit says "see README.md", it means that file.

Not affiliated with Sony. Use at your own risk.

## Compared with the base kit

The base kit does the hard part. It reaches the camera's memory over USB, records the 3.8K open gate (3840×2560) and the 5.7K state
(5760×3840, about 300 Mbit/s), and shows 3:2 on the rear screen. Every step is a pinned library that checks the camera's values
before it writes. You run it with one launcher per step, or from its desktop window of buttons.

This kit keeps all of that unchanged and adds:

| | Base kit | This kit |
|---|---|---|
| Formats | 3.8K and 5.7K open gate, 3:2 | The same, plus **cinema bands recorded at their real size**: 9 on the 3.8K and 9 on the 5.7K, from 1.66 to 2.66. The sensor reads only the band, the file is that size, and the rear screen shows the band. The bands' generator is included. |
| Bit rates | 5.7K at about 300 Mbit/s | Also **150 and 70 Mbit/s on the 5.7K**, and **4:2:2 10-bit at 70 Mbit/s on the 3.8K** (U19) |
| How you run it | A launcher or a button per step, in the right order | **A guided app**. You pick base, ratio and quality. It shows a preview at the file's real size, what to set in the camera's menu and what the file records, MB/s, GB per minute and per hour, and the card class you need. One click then loads the whole package in one USB connection. It also has Check and Back to UHD, English and Italian, and a Windows program (FX30.exe). |
| Rear screen | 3:2 view | Also a **mark** that shows which state is applied, and the band's frame for each band |
| After the run | Unplug to set Movie | The camera can be **ejected from the PC**, so Movie can be set with the cable in |
| Clip metadata | NRT XML design (contrib) | **NRT XML as a step** (A19 / A20) that writes the file's real size, bands included |
| From other contributors | Each in its own folder | **ddxbase** (dead and hot pixels in open gate) and **1080 HQ** (1080p read 1:1), as options in the app, renamed so that they do not clash with this kit's steps. See "Parts taken from other contributors". |
| Tests | — | **1:1 at 2560×2560** (T2) as a command, not in the app yet; a read-only dump of the 1080p read-out code (`dump_hd_modes`) |

What touches the camera works the same way in both kits:
- the read-only check comes first;
- every library is pinned;
- every write is guarded by the old values;
- the battery out returns the camera to stock.

The base kit's other parts are still in this repository and work as there, but this kit's app does not offer them: the external
flash, sensor variant B, the Android app and the base kit's own desktop window.

## What you get

**Base**
- **3.8K open gate**: 3840×2560.
- **5.7K open gate**: 5760×3840.

**Cinema bands**
- The sensor reads only the band, so the file is the band's real size and the MP4 headers say so.
- On the 3.8K: 1.66, 1.85, 1.90 (DCI), 2.00, 2.10, 2.20, 2.35, 2.39/2.40, 2.66.
- On the 5.7K: 16:9, 17:9, 2.00, 2.10, 2.20, 2.35, 2.39, 2.50, 2.66.
- The rear screen shows the band.

**Quality** (H.265 4:2:2 10-bit)
- On the 5.7K: about 300, 150 or 70 Mbit/s.
- On the 3.8K: about 70 Mbit/s (U19).
- The bit rate is the same for every format.
- The app shows which menu setting to pick for each choice and what the file records.

**Optional, off by default**
- Card-speed check off: for an NVMe drive in a CFexpress Type A adapter.
- Playback fix.
- NRT XML: the clip's XML says the file's real size.
- Dead and hot pixels corrected in open gate (ddxbase, from another contributor: see "Parts taken from other contributors").
- 1080 HQ: in 1080p 59.94p / 50p the camera reads the sensor 1:1 instead of skipping lines (from another contributor). Only with the
  camera at stock: not together with the open gate or the bands.

Each one is applied separately from the package, at your own risk.

## The app

Pick the base, the ratio and the quality. The app shows:
- the file's real size;
- what to set in the camera's menu and what the file records;
- how much space it takes and which card it needs.

One click then loads the whole package in one USB connection. English or Italian, with one button.

![The 5.7K with the 2.39:1 band: preview at the file's real size, camera menu to file, file size and card](docs/screenshots/app-57k-band-239.png)

*The 5.7K with the 2.39:1 band. Under the main buttons is the Optional section; under that, the warnings.*

![The 3.8K with the 1.90:1 band in Classic quality: the camera's own XAVC HS values](docs/screenshots/app-38k-band-190-classic.png)

*Classic quality shows the camera's own XAVC HS values; Best shows what the kit records.*

![Before the run: the checklist on the camera, the firmware check and YES to write to memory](docs/screenshots/app-before-run.png)

*Before each run: what to set on the camera, the firmware version and YES. The button lights up when the camera is connected.*

## Quick start (Windows)

1. Download the zip from **Releases** and unzip it anywhere. Keep its folders as they are: the program finds the kit's files
   beside it.
2. Install the camera's USB driver once, with [Zadig](https://zadig.akeo.ie):
   - Options > List All Devices;
   - pick the camera;
   - choose libusb-win32;
   - Replace Driver.

   The first run switches the camera to service mode, where it shows up as a new device. Install the driver for that one too,
   then run again.
3. Start `app\dist\FX30\FX30.exe`.
4. In the app, pick the base (3.8K or 5.7K), the ratio and the quality. Set the camera as the app says, then click Apply.

From the source instead of the program:
1. Install Python 3.10 or later.
2. Run `windows\setup.cmd`.
3. Do the Zadig step above.
4. Run `windows\avvia_app.cmd`.

**macOS**
- Run `macos/setup.command`, then `macos/avvia_app.command`.
- No driver is needed: each run asks for your password.

**Linux**
- Run `linux/setup.sh` and `linux/installa-regola-udev.sh`, then `linux/avvia-app.sh`.

**Without a camera:** `--a-vuoto` runs every command as a dry run, and nothing is sent.

## Before you start

- **Firmware.** The camera's menu must show Ver. 6.01.
- **USB Connection Mode:** Mass Storage.
- **Battery:** charged.
- **Power Save:** Off.
- **Apply in Movie.** The package and the bands are applied with the camera in Movie.
- **Playback.** Never play open-gate clips back on the camera.
- **HDMI monitor:** set HDMI Info. Display to Off.
- **Going back to stock.** Take the battery out for 10 seconds. Do the same at the first odd sign: lines, wrong colours, black
  parts, a stop or a restart.

## What has run on a camera

Tested on one FX30, firmware 6.01, NTSC, in early December 2026:

- the 3.8K open gate at about 70 Mbit/s (U19), in one USB session;
- the 5.7K open gate at about 300, 150 and 70 Mbit/s;
- the 3.8K bands 1.90 and 2.40, with their screen step;
- the 5.7K band 2.66 (5760×2176) at 300 and 70 Mbit/s, with its screen step;
- the screen mark.

Everything else is built with the same rules and tested on the PC only. That includes the other bands, the optional steps, NRT XML,
ddxbase, 1080 HQ and the 1:1 below.

## Commands

The app runs the kit's own commands, and only those. The same commands run from the launchers in `windows/`. On a Mac they run
through the app.

| Part | Command | What it does |
|---|---|---|
| 3.8K with U19 | `fx30_apply.py apply --con-u19` (`open_gate_apply_u19.cmd`) | Open gate (L5, L16, L19, S16), then U19. U19: XAVC HS 4K 30M 4:2:0 records 3840×2560 4:2:2 10-bit at about 70 Mbit/s. |
| 5.7K bit rates | `fx30_apply.py apply --57 --con-150 --con-422-70` | On top of K19: R19 (50M at about 150 Mbit/s; Q19 for 4:2:0) and T19 (30M 4:2:0 recorded 4:2:2 at about 70 Mbit/s). |
| 3.8K bands | `fx30_apply.py band<c>` (`cinema_band_<c>_*.cmd`) | The band instead of the open gate: file 3840 wide at the band's ratio. |
| 5.7K bands | `fx30_apply.py band57-<c>` (`cinema_band57_<c>_*.cmd`) | File 5760 wide. The height is a multiple of 64, because on the 5.7K the encoder takes no other. |
| Screen mark | `fx30_apply.py mark-top`, `mark-bottom` | The 3:2 view at the top or the bottom of the rear screen. |
| Eject | `fx30_espelli.py --solo` | The camera leaves its USB screen, so Movie can be set with the cable in. |
| NRT XML | `fx30_apply.py nrt-xml` / `nrt-xml-putback` | A19 / A20, from the base kit's `contrib/fx30_nrt_xml`. Goes after the package, in the same power-on. |
| 1:1, 2560×2560 (test) | `fx30_apply.py square2560` / `square2560-putback` (`stretti_t2_*.cmd`) | A square file on the 3.8K base. Not in the app yet. |
| Dead and hot pixels | `fx30_apply.py ddxbase` / `ddxbase-putback` / `ddxbase-check` (`ddxbase_*.cmd`), or `--ddxbase` with `apply` / `putback` | DDX1 to DDX5: in the open-gate movie modes the camera's defect-pixel correction uses its full-sensor table. Acts on the open gate, the 5.7K, the 1:1 and the 1.66 and 5.7K 1.78 bands; on the other bands nothing changes. After it, leave Movie and enter it again. |
| 1080 HQ modes (read-only) | `fx30_run.py dumphd` (`dump_hd_modes.cmd`) | The dump plus the two coprocessor code pages that pick the 1080p drive mode (0x0046B000 RecGetMode, 0x00A7C000 LiveGetMode). `windows/tools/hd_modes/hd_modes.py <session folder>` then disassembles both functions and lists the drive mode each input picks (it needs `pip install unicorn capstone`). |
| 1080 HQ | `fx30_apply.py hq1080` / `hq1080-putback` (`hq1080_*.cmd`) | HQ1080_1 / HQ1080_2: in 1080p at 59.94p and 50p the camera asks for the 4K 60p 1:1 sensor read-out instead of the 3x3 line-skipping one, and scales to 1920×1080. It changes the sensor read-out, not the codec, so it applies to every HD file format at those rates. Only with the camera at stock: `hq1080` runs only right after a read-only check that says READY, in the same session; while the saved sessions show it applied, `apply`, the switches, the bands and `square2560` refuse until `hq1080-putback` has run (after a battery pull it says NOTHING TO DO). The app takes it out by itself before the package or a band. |

This kit's code lives in its own modules (`fx30_steps_extra.py`, `fx30_cinema.py`, `fx30_fascia.py`, `fx30_espelli.py`,
`fx30_stretti.py`, `fx30_hq1080.py`) and its own folders (`app/`, `windows/tools/fasce/`, `indicatore/`, `og70m/`, `cinema/`, `libs/`, `hd_modes/`).

## Rebuilding the libraries

Every library rebuilds byte for byte from this repository, the base kit's and this kit's:

    python -m pip install ziglang==0.13.0
    python -I -B windows/tools/libs/build_libs.py --verify

`--verify` builds all of them in a temporary folder. It compares each one with `helper_fx30/` and with its pin.

Seven libraries are the exception, kept exactly as their contributors published them, so `--verify` checks them against their pins
only:
- ddxbase's DDX1 to DDX5, built with clang / LLD 22.1.8 (zig 0.13.0 gives other bytes from the same sources);
- 1080 HQ's HQ1080_1 and HQ1080_2, built with zig 0.17.1 (their recipe: `contrib/fx30-6.01-1080p-oversample/build.sh`).

The firmware is not needed. The libraries that call into the camera's `libsencore.so` link against `libsencore_stub.s`, a stand-in
with no code.

Where the designs and headers come from:
- the bands: `windows/tools/fasce/costruisci_fasce.py`;
- U19: `og70m/genera_og70m.py`;
- R19/Q19 and T19: `modding/fx30/build_bitrate57_fx30.py` and `build_chroma57_fx30.py`.

The input for U19, R19/Q19 and T19 is a read of the camera's encoder tables, which is not included here.

## Files of the base kit changed here

As GPL v3 section 5(a) asks, these are the base kit's files that this kit modifies (December 2026):

- **`fx30_run.py`:**
  - registers this kit's steps;
  - reads the bands and the screen mark in a check or dump;
  - reads any "== level N verdict:" line, as the base kit's later version does (for DDX1);
  - adds the read-only `dumphd` (the dump plus the two 1080p drive-mode code pages).
- **`fx30_apply.py`:**
  - adds the 5.7K bit-rate, chroma and band commands, `--con-u19`, and U20 in `putback`;
  - hands the 3.8K band and mark commands over to `fx30_cinema.py`;
  - adds `ddxbase`, `ddxbase-putback` and `ddxbase-check` with this kit's step names;
  - adds `hq1080` and `hq1080-putback`, and the 1080 HQ guard (`fx30_hq1080.py`) before every sensor step.
- **`helper_fx30/build_fx30_write.sh`:** the base kit's later version, with ddxbase's outputs named DDX1 to DDX5.
- **`helper_fx30/build_fx30.sh`:** builds `dumphd` too, from `fx30_expected_hd.h` (written by `helper_fx30/gen_fx30_hd.py` from
  `fx30_expected.h`: two more dump pages and its own label). `fx30read.c` and the dump itself do not change.
- **`helper/readcheck.c`:**
  - the level numbers of this kit's steps;
  - for J5 / J6, the code of levels 105 / 106.
- **`ct1_common.py`:**
  - a guard for the eject's SCSI commands;
  - no console window for the USB listing.
- **`README.md`:** now this file. The base kit's README is `README-BASE-KIT.md`, with the lines its later version adds for ddxbase.
- **`.gitignore`.**

## Parts taken from other contributors

So that anyone can see what came from where and rebuild it, these are the parts of this kit that other people wrote, as they are named
here. "Library level" is the number a library prints in its result; "runner level" is `fx30_run.py`'s own number for the step.

| Who | Repository, PR | Commit | What it does | Their step names | Names in this kit | Library level / runner level | Libraries |
|---|---|---|---|---|---|---|---|
| Maximapple | ArcaneLantern/fx30-open-gate-test, PR #35 | 8ed61b2, 796ed5c (merge 350c380) | ddxbase_fx30_v1: dead and hot pixels corrected in open gate (the camera's full-sensor defect table, shifted for the FX30's slices) | E15, D16, E16, E17, D17 | DDX1 (check), DDX2 (caves), DDX3 (commit), DDX4 (commit back), DDX5 (caves back) | 15, 16, 16, 17, 17 / 8001-8005 | theirs, byte for byte (built with clang / LLD 22.1.8; not rebuilt here) |
| gudelgado1 | ArcaneLantern/fx30-open-gate-test, PR #34 (`contrib/fx30-6.01-1080p-oversample`) | 5a4dd6a (merge f99cc47) | 1080p oversampling: in 1080p 59.94p / 50p LiveGetMode and RecGetMode ask for drive mode 0x0820 (4K 60p, 1:1) instead of 0x0B20 (3x3 skipping); four Thumb-2 sites | L41, L42 | HQ1080_1 (apply), HQ1080_2 (put back) | 41 / 8201, 42 / 8202 | theirs, byte for byte (built with zig 0.17.1; not rebuilt here) |
| jeromykovatana | ArcaneLantern/fx30-open-gate-test, PR #30 (`contrib/fx30_nrt_xml`) | 1f6cf07 (merge 8d30dec) | NRT XML: the clip's XML says the open gate's size (design `nrt_xml_fx30_601_guarded` and its verifier) | none (a design, no steps) | A19 / A20 (design `nrt_xml_misure_fx30_v1`, made from theirs to follow the file's own size) | 149 / 1149, 150 / 1150 | built here (zig 0.13.0) |
| Athiril (ArcaneLantern), base kit | ArcaneLantern/fx30-open-gate-test | 0846105 | card-speed check off | V18, V19, V20 | V18, V19, V20 (the app's "Optional" section) | 18 / 918, 19 / 919, 20 / 920 | theirs; rebuilt identical here |
| Athiril (ArcaneLantern), base kit | ArcaneLantern/fx30-open-gate-test | 8455042 | playback fix (`avdec8k_fx30_v1`) | P29, P30 | P29, P30 (the app's "Optional" section) | 29 / 629, 30 / 630 | theirs; rebuilt identical here |
| Athiril (ArcaneLantern), base kit | ArcaneLantern/fx30-open-gate-test | 69fbfcc | `one_session.py`: every step of a run in one USB session | (all steps) | used as it is by `apply --con-u19` and the 5.7K package | — | — |
| jeromykovatana | ArcaneLantern/fx30-open-gate-test, PR #25 | merge 73d1b8d | the macOS detach check | — | used as it is | — | — |

Also from the base kit's later main (1c70157, December 2026), with PR #35: the reading of any "== level N verdict:" line in
`fx30_run.py`, `helper_fx30/gen_fx30_write.py`, `helper_fx30/build_fx30_write.sh` (outputs renamed DDX1-DDX5), `desktop/kit_options.json`,
ddxbase's designs and headers, `helper_fx30/ddxbase_check.c`, its launchers (step names changed to DDX1-DDX5) and its lines in
`README-BASE-KIT.md`. With PR #34: its folder `contrib/fx30-6.01-1080p-oversample` as it is (sources, recipe, libraries, its
`fx30_run.steps.diff`, which is not applied: the steps are registered in `fx30_steps_extra.py` under the names above), the same two
libraries copied to `helper_fx30/` as `libJit_fx30_HQ1080_1.so` / `_2.so`. Not taken: PR #38 (HDMI 3:2, `contrib/fx30_hdmi_3x2`: to come).

## Credit and license

**Credit**
- The base kit is by ArcaneLantern, with the contributors credited in its README: t2r05, @resaviews, jeromykovatana, Maxim and
  Kwitglasses.
- ddxbase is by Maximapple; 1080 HQ (1080p oversampling) is by gudelgado1; the NRT XML design is by jeromykovatana (see "Parts taken from other contributors").
- It is built on [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) by ma1co.

**License**
- This kit is GPL v3, like the base kit (`LICENSE`).
- Sony-PMCA-RE keeps its MIT license (`windows/tools/third_party/sony-pmca-re/LICENSE.txt`).
- The app's fonts are under the SIL Open Font License 1.1 (`app/font/OFL.txt`).

## Still to do

- **NRT XML, 1:1, ddxbase and 1080 HQ:** a clip from a camera still has to confirm them. For ddxbase: lens cap on, high ISO, one
  clip before and one after. For 1080 HQ: the same scene in 1080p 59.94p before and after, looking for less aliasing and moiré.
- **1080 HQ at 23.98p, 25p and 29.97p:** whether those rates skip lines too is not known yet. `dump_hd_modes` on a stock camera, then
  `hd_modes.py`, will show it.
- **The app:** it has no "About" window with the license and the credits yet.

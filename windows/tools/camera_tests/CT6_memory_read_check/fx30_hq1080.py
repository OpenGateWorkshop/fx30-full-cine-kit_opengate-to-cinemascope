"""FX30 6.01: 1080 HQ (HQ1080_1 / HQ1080_2, the base kit's L41 / L42 by gudelgado1) and the open gate kept apart.

In 1080p at 59.94p and 50p HQ1080_1 makes the camera ask for drive mode 0x0820 (the 4K 60p 1:1 read-out) instead of 0x0B20 (3x3
skipping). With a sensor step of this kit in memory (the open gate's L5 or B5, the 5.7K's K5, a band's sensor step, J5 of the 1:1),
mode 0x0820 reads 3968 rows: about 18.8 ms, more than a 59.94p frame (16.68 ms). So the two never meet:

  hq1080        runs in one session after the read-only check, and only if that check says VERDICT READY: every open-gate site
                stock, so no sensor step is in memory (the check reads the camera itself, in the same session);
  the others    every command that writes a sensor step (apply, switch-to-a / -b, the bands' apply, the 5.7K bands, square2560) is
                refused while the saved sessions say HQ1080_1 may be in memory (pending()): run hq1080-putback first. After a battery
                pull the saved sessions still show it: hq1080-putback then says NOTHING TO DO, which clears it.
"""

A = None                                          # fx30_apply.py, the running module (bind())
APPLY, PUTBACK = "HQ1080_1", "HQ1080_2"


def bind(module):
    global A
    A = module


def pending():
    """(True or False, why): may HQ1080_1 be in the camera's memory? From the saved sessions of this kit, newest first: an HQ1080_2 that said
    DONE or NOTHING TO DO means no; an HQ1080_1 that may have written (anything but NOTHING WRITTEN) means yes. A read-only check does not
    decide: it does not read these four sites. No such session: no."""
    def out(ct6):
        return (((ct6 or {}).get("result") or {}).get("s3") or {}).get("outcome")

    for folder, man in A.sessions():
        res = man.get("results", {})
        run = (res.get("one_session") or {}).get("steps")
        if run:                                        # a one-session run: every step it started, newest last
            steps = [(e.get("step"), out(e.get("ct6"))) for e in reversed(run) if e.get("step") in (APPLY, PUTBACK)]
        elif res.get("which") in (APPLY, PUTBACK):     # a single step's session
            steps = [(res["which"], out(res.get("ct6")))]
        else:
            steps = []
        for step, outcome in steps:
            if step == PUTBACK and outcome in ("DONE", "NOTHING TO DO"):
                return False, "%s: %s %s" % (folder.name, step, outcome)
            if step == APPLY and outcome != "NOTHING WRITTEN":
                return True, "%s: %s %s" % (folder.name, step, outcome or "no result")
    return False, "no saved session of this kit shows %s" % APPLY


def blocks(what):
    """Is `what` a command that writes a sensor step (and so is refused while 1080 HQ may be in memory)?"""
    import fx30_cinema
    if what in ("apply", "switch-to-b", "switch-to-a", "square2560"):
        return True
    if what in fx30_cinema.BAND_MAIN:                # a 3.8K band's sensor step
        return True
    return what.startswith("band57-") and what.count("-") == 1     # a 5.7K band's main command (its screen and put backs do not)


def guard(what):
    """Refuse `what` (SystemExit, nothing sent) while 1080 HQ may be in memory and `what` writes a sensor step."""
    if not blocks(what):
        return
    on, why = pending()
    if on:
        raise SystemExit("1080 HQ (%s) may be in the camera's memory (%s). With a sensor step of this kit its 1080p 59.94p read-out would not fit "
                         "the frame. Run hq1080-putback (hq1080_putback) first: after a battery pull it says NOTHING TO DO, which is fine. "
                         "Nothing was sent." % (APPLY, why))

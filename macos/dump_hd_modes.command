#!/bin/bash
# FX30 (firmware 6.01): read-only dump plus the two coprocessor code pages of the 1080p drive-mode choice (1080 HQ question).
# Use it on a STOCK camera: battery out for 10 seconds first, then Movie, XAVC S HD, any frame rate.
# READ-ONLY: nothing in the camera's memory or settings is changed. Extra options are passed on, e.g.  --dry-run  --selftest
cd "$(dirname "$0")" || exit 1
read -r -p "Firmware version shown in the camera's menu (Setup, Version), e.g. 6.01: " FWV
echo "The results go to windows/camera_private (newest folder). Zip that folder and send it back."
exec "$PWD/run.sh" run dumphd --go --firmware-shown "$FWV" "$@"

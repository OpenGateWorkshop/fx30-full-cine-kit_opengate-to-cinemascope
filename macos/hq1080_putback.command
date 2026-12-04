#!/bin/bash
# FX30 (firmware 6.01): put back 1080 HQ (HQ1080_2, base kit L42): stock 1080p mode selection again.
# WRITES into the camera's RAM only (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hq1080-putback "$@"

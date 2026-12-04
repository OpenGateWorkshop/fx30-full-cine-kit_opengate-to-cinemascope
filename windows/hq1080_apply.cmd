@echo off
rem FX30 (firmware 6.01): 1080 HQ (HQ1080_1, base kit L41, by gudelgado1): in 1080p at 59.94p / 50p the camera reads the sensor 1:1, as for 4K 60p, instead of skipping lines, and scales to 1920x1080. ONLY with the camera at stock: not with the open gate, the bands, the 5.7K or the 1:1.
rem WRITES into the camera's RAM only (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx30_apply.py" hq1080 %*
echo.
pause

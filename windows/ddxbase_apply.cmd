@echo off
rem FX30 (firmware 6.01): OPTIONAL, OFFLINE-EMULATED ONLY (NOT YET RUN ON A PHYSICAL FX30):
rem Open-gate dead/hot-pixel fix (ddxbase_fx30_v1: DDX1 read-only check, DDX2 42-word cave, DDX3 single atomic commit word).
rem WRITES into the camera's RAM only (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx30_apply.py" ddxbase %*
echo.
pause

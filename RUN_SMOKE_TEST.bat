@echo off
setlocal
echo === Running Smoke Test Profile (2 runs x 30 FE) ===
.venv\Scripts\python.exe -m engine.experiments.cli --profile smoke
pause

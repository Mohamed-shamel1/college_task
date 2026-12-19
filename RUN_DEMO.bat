@echo off
setlocal
echo === Running Quick Demo Profile (5 runs x 120 FE) ===
.venv\Scripts\python.exe -m engine.experiments.cli --profile demo
pause

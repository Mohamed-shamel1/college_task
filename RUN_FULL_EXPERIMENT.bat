@echo off
setlocal
echo === Running Full Research Profile (30 runs x 600 FE, Resumable) ===
.venv\Scripts\python.exe -m engine.experiments.cli --profile full --workers 6
pause

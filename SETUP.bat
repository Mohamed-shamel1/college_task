@echo off
setlocal
echo === Metaheuristic Optimization Lab: Environment Setup ===
where uv >nul 2>nul
if %errorlevel%==0 (
  uv venv .venv --python 3.12
  uv pip install --python .venv\Scripts\python.exe -r requirements.txt
) else (
  python -m venv .venv
  .venv\Scripts\pip install -r requirements.txt
)
echo.
echo === Installing Frontend Dependencies ===
pushd frontend
call npm install
popd
echo.
echo Setup complete!
pause

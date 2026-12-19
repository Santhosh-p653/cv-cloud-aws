@echo off
echo ============================================================
echo  CV Studio — dependency setup
echo ============================================================
echo.

where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo uv not found. Install it first:
    echo   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    pause
    exit /b 1
)

echo Running uv sync...
uv sync
if %errorlevel% neq 0 (
    echo uv sync failed. Check the error above.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  Done! Run the app with:
echo    uv run streamlit run app/Home.py
echo ============================================================
pause

@echo off
chcp 65001 >nul
cd /d %~dp0
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo ============================================
echo  OvernightArbitrage - Full Backtest
echo ============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found.
    echo Please run: python -m venv .venv
    echo Then: .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

.venv\Scripts\python.exe -X utf8 overnight_arbitrage.py --full --stocks 400 > backtest.log 2>&1
echo.
echo Backtest complete! Results saved to backtest.log
echo ============================================
pause

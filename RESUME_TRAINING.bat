@echo off
cls
echo ============================================================
echo   Resume Training from Checkpoint 20,000
echo ============================================================
echo.

echo [INFO] Checking for pending training...
python test_resume_detection.py

echo.
echo ============================================================
echo   Ready to Resume Training
echo ============================================================
echo.
echo This will continue training from checkpoint-20000
echo Estimated remaining time: ~2 hours
echo.

set /p confirm="Do you want to continue? (y/n): "
if /i not "%confirm%"=="y" (
    echo Training cancelled.
    pause
    exit /b
)

echo.
echo [INFO] Starting resume training...
echo.

python resume_from_checkpoint.py

echo.
echo ============================================================
echo   Training session ended
echo ============================================================
pause

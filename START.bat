@echo off
cls
echo ============================================================
echo   OCR Fine-tuning with Auto Resume
echo ============================================================
echo.

echo [1/2] Checking for pending training...
python -c "from src.resume_manager import ResumeManager; info = ResumeManager().get_resume_info(); print('  Found pending:', info.get('experiment_name')) if info.get('has_pending') else print('  No pending training')" 2>nul

echo.
echo [2/2] Starting application...
echo.
echo ============================================================
echo   IMPORTANT: Check the URL below
echo   Port 7860 may be busy, app will find available port
echo ============================================================
echo.

python app_stable.py

echo.
echo ============================================================
echo   Application closed
echo ============================================================
pause

@echo off
cls
echo ============================================================
echo   Test Auto Resume System
echo ============================================================
echo.

echo Creating test data...
python create_test_resume.py

echo.
echo Testing resume system...
python -c "from src.resume_manager import ResumeManager; info = ResumeManager().get_resume_info(); print('SUCCESS: Resume system working!') if info.get('has_pending') else print('ERROR: No test data found')"

echo.
echo Starting app to test...
echo You should see a warning about pending training
echo.

python app_stable.py

pause

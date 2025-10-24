@echo off
cls
echo ============================================================
echo   Close Old Python/Gradio Processes
echo ============================================================
echo.

echo Searching for Python processes...
tasklist | findstr python.exe

echo.
echo Closing Python processes on ports 7860-7865...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7860') do taskkill /F /PID %%a 2>nul
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7861') do taskkill /F /PID %%a 2>nul
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7862') do taskkill /F /PID %%a 2>nul

echo.
echo Done! You can now run START.bat
echo.
pause

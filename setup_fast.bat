@echo off
echo Installing required packages...
pip install -r requirements.txt
pip install pyinstaller

echo Building fast executable...
python build_fast.py

echo.
echo Fast build complete! 
echo Your executable is in 'dist\ReminderWidget\ReminderWidget.exe'
echo This version starts much faster than the single-file version.
echo You can copy the entire 'ReminderWidget' folder anywhere you want.
pause
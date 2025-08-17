@echo off
echo Installing required packages...
pip install -r requirements.txt
pip install pyinstaller

echo Building executable...
python build_exe.py

echo.
echo Build complete! Your executable is in the 'dist' folder.
echo You can now run ReminderWidget.exe directly!
pause
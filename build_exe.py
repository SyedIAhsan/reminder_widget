import PyInstaller.__main__
import os
import sys

# Build the executable
PyInstaller.__main__.run([
    'reminder_widget.py',
    '--onefile',
    '--windowed',
    '--name=ReminderWidget',
    '--icon=NONE',
    '--add-data=reminder_settings.json;.',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=pystray._win32',
    '--clean'
])

print("Build complete! Check the 'dist' folder for ReminderWidget.exe")
import PyInstaller.__main__
import os
import sys

# Build faster executable (multiple files, but much quicker startup)
PyInstaller.__main__.run([
    'reminder_widget.py',
    '--windowed',
    '--name=ReminderWidget',
    '--icon=NONE',
    '--clean',
    '--noconfirm'
])

print("Fast build complete! Check the 'dist/ReminderWidget' folder for ReminderWidget.exe")
print("This version starts much faster but has multiple files in a folder.")
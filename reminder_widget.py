import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import json
import os
import sys
from PIL import Image, ImageDraw
import pystray
from io import BytesIO

class ReminderWidget:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Reminder")
        self.root.geometry("600x400")
        self.root.minsize(550, 350)
        self.root.resizable(True, True)
        
        # Modern color scheme
        self.bg_color = "#2b2b2b"
        self.card_color = "#3c3c3c"
        self.accent_color = "#007acc"
        self.text_color = "#ffffff"
        self.success_color = "#4caf50"
        self.error_color = "#f44336"
        self.secondary_text = "#b0b0b0"
        
        self.root.configure(bg=self.bg_color)
        
        self.timer_thread = None
        self.is_running = False
        self.interval_minutes = 0
        self.settings_file = "reminder_settings.json"
        self.tray_icon = None
        
        self.setup_styles()
        self.setup_ui()
        self.load_settings()
        self.setup_tray()
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure modern styles
        style.configure('Modern.TFrame', 
                       background=self.bg_color,
                       relief='flat')
        
        style.configure('Card.TFrame',
                       background=self.card_color,
                       relief='solid',
                       borderwidth=1)
        
        style.configure('Modern.TLabel',
                       background=self.bg_color,
                       foreground=self.text_color,
                       font=('Segoe UI', 10))
        
        style.configure('Header.TLabel',
                       background=self.bg_color,
                       foreground=self.text_color,
                       font=('Segoe UI', 12, 'bold'))
        
        style.configure('Status.TLabel',
                       background=self.bg_color,
                       foreground=self.secondary_text,
                       font=('Segoe UI', 9))
        
        style.configure('Modern.TEntry',
                       fieldbackground=self.card_color,
                       foreground=self.text_color,
                       borderwidth=1,
                       relief='solid',
                       insertcolor=self.text_color,
                       font=('Segoe UI', 10))
        
        style.configure('Accent.TButton',
                       background=self.accent_color,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Accent.TButton',
                 background=[('active', '#005a9e'),
                           ('pressed', '#004785')])
        
        style.configure('Success.TButton',
                       background=self.success_color,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Segoe UI', 10))
        
        style.map('Success.TButton',
                 background=[('active', '#45a049'),
                           ('pressed', '#3d8b40')])
        
        style.configure('Danger.TButton',
                       background=self.error_color,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Segoe UI', 10))
        
        style.map('Danger.TButton',
                 background=[('active', '#da190b'),
                           ('pressed', '#c7160a')])
        
    def setup_ui(self):
        # Configure grid weights for responsive design
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Main container with modern styling
        main_frame = ttk.Frame(self.root, style='Modern.TFrame', padding="25")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🔔 Reminder Widget", style='Header.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)
        
        # Input card frame
        input_card = ttk.Frame(main_frame, style='Card.TFrame', padding="20")
        input_card.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        input_card.columnconfigure(1, weight=1)
        
        # Interval input
        ttk.Label(input_card, text="Interval (minutes):", style='Modern.TLabel').grid(row=0, column=0, pady=(0, 10), sticky=tk.W)
        
        self.interval_var = tk.StringVar()
        self.interval_entry = ttk.Entry(input_card, textvariable=self.interval_var, style='Modern.TEntry', width=15)
        self.interval_entry.grid(row=0, column=1, pady=(0, 10), padx=(15, 0), sticky=(tk.W, tk.E))
        
        # Message input  
        ttk.Label(input_card, text="Reminder Message:", style='Modern.TLabel').grid(row=1, column=0, pady=(0, 10), sticky=tk.W)
        
        self.message_var = tk.StringVar(value="set reminder")
        self.message_entry = ttk.Entry(input_card, textvariable=self.message_var, style='Modern.TEntry')
        self.message_entry.grid(row=1, column=1, pady=(0, 10), padx=(15, 0), sticky=(tk.W, tk.E))
        
        # Button frame
        button_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 15))
        
        self.start_button = ttk.Button(button_frame, text="▶ Start Reminders", 
                                     command=self.start_reminders, style='Accent.TButton')
        self.start_button.pack(side=tk.LEFT, padx=(0, 10), ipadx=10, ipady=5)
        
        self.stop_button = ttk.Button(button_frame, text="⏹ Stop Reminders", 
                                    command=self.stop_reminders, state=tk.DISABLED, style='Danger.TButton')
        self.stop_button.pack(side=tk.LEFT, ipadx=10, ipady=5)
        
        # Status display
        status_frame = ttk.Frame(main_frame, style='Card.TFrame', padding="15")
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        status_frame.columnconfigure(0, weight=1)
        
        ttk.Label(status_frame, text="Status:", style='Modern.TLabel').grid(row=0, column=0, sticky=tk.W)
        
        self.status_label = ttk.Label(status_frame, text="Enter interval and click Start", style='Status.TLabel')
        self.status_label.grid(row=1, column=0, pady=(5, 0), sticky=tk.W)
        
    def start_reminders(self):
        try:
            self.interval_minutes = float(self.interval_var.get())
            if self.interval_minutes <= 0:
                messagebox.showerror("Error", "Please enter a positive number of minutes")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number of minutes")
            return
            
        if not self.message_var.get().strip():
            messagebox.showerror("Error", "Please enter a reminder message")
            return
            
        self.is_running = True
        self.save_settings()  # Save settings when starting reminders
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.interval_entry.config(state=tk.DISABLED)
        self.message_entry.config(state=tk.DISABLED)
        
        self.status_label.config(text=f"✅ Reminders active every {self.interval_minutes} minute(s)")
        
        self.timer_thread = threading.Thread(target=self.reminder_loop, daemon=True)
        self.timer_thread.start()
        
    def stop_reminders(self):
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.interval_entry.config(state=tk.NORMAL)
        self.message_entry.config(state=tk.NORMAL)
        self.status_label.config(text="⏹ Reminders stopped")
        
    def reminder_loop(self):
        while self.is_running:
            time.sleep(self.interval_minutes * 60)
            if self.is_running:
                self.show_reminder()
                
    def show_reminder(self):
        def show_popup():
            popup = tk.Toplevel(self.root)
            popup.title("⏰ Reminder Alert")
            popup.geometry("450x280")
            popup.resizable(False, False)
            popup.grab_set()
            popup.focus_set()
            
            # Modern popup styling
            popup.configure(bg=self.bg_color)
            
            popup.lift()
            popup.attributes('-topmost', True)
            popup.after_idle(lambda: popup.attributes('-topmost', False))
            
            # Center the popup on screen - wait for window to be mapped
            def center_window():
                popup.update_idletasks()
                width = 450
                height = 280
                screen_width = popup.winfo_screenwidth()
                screen_height = popup.winfo_screenheight()
                x = (screen_width - width) // 2
                y = (screen_height - height) // 2
                popup.geometry(f"{width}x{height}+{x}+{y}")
                
                # Flash the taskbar after centering
                try:
                    # Windows taskbar flashing - like Steam notifications
                    import ctypes
                    from ctypes import wintypes
                    
                    hwnd = int(popup.frame(), 16)  # Get the actual window handle
                    
                    # Define FlashWindowEx structure and constants
                    class FLASHWINFO(ctypes.Structure):
                        _fields_ = [
                            ("cbSize", wintypes.UINT),
                            ("hwnd", wintypes.HWND), 
                            ("dwFlags", wintypes.DWORD),
                            ("uCount", wintypes.UINT),
                            ("dwTimeout", wintypes.DWORD)
                        ]
                    
                    # Flash constants
                    FLASHW_STOP = 0
                    FLASHW_CAPTION = 1
                    FLASHW_TRAY = 2
                    FLASHW_ALL = FLASHW_CAPTION | FLASHW_TRAY
                    FLASHW_TIMER = 4
                    FLASHW_TIMERNOFG = 12
                    
                    # Create flash info
                    flash_info = FLASHWINFO()
                    flash_info.cbSize = ctypes.sizeof(FLASHWINFO)
                    flash_info.hwnd = hwnd
                    flash_info.dwFlags = FLASHW_ALL | FLASHW_TIMERNOFG
                    flash_info.uCount = 0  # Flash until user responds (like Steam)
                    flash_info.dwTimeout = 0  # Use default timing
                    
                    # Flash the window continuously until user clicks
                    ctypes.windll.user32.FlashWindowEx(ctypes.byref(flash_info))
                    
                    # Stop flashing when popup gets focus or is clicked
                    def stop_flashing(event=None):
                        try:
                            stop_info = FLASHWINFO()
                            stop_info.cbSize = ctypes.sizeof(FLASHWINFO)
                            stop_info.hwnd = hwnd
                            stop_info.dwFlags = FLASHW_STOP
                            stop_info.uCount = 0
                            stop_info.dwTimeout = 0
                            ctypes.windll.user32.FlashWindowEx(ctypes.byref(stop_info))
                        except:
                            pass
                    
                    # Bind events to stop flashing
                    popup.bind('<FocusIn>', stop_flashing)
                    popup.bind('<Button-1>', stop_flashing)
                    popup.bind('<Key>', stop_flashing)
                    
                except:
                    pass
            
            popup.after(10, center_window)
            
            # Main container
            main_frame = ttk.Frame(popup, style='Modern.TFrame', padding="30")
            main_frame.pack(fill=tk.BOTH, expand=True)
            main_frame.columnconfigure(0, weight=1)
            
            # Icon and title
            header_frame = ttk.Frame(main_frame, style='Modern.TFrame')
            header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
            header_frame.columnconfigure(1, weight=1)
            
            icon_label = ttk.Label(header_frame, text="🔔", font=("Segoe UI", 24), style='Modern.TLabel')
            icon_label.grid(row=0, column=0, padx=(0, 15))
            
            title_label = ttk.Label(header_frame, text="Reminder Time!", 
                                  font=("Segoe UI", 16, "bold"), style='Modern.TLabel')
            title_label.grid(row=0, column=1, sticky=tk.W)
            
            # Message card
            message_card = ttk.Frame(main_frame, style='Card.TFrame', padding="20")
            message_card.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
            message_card.columnconfigure(0, weight=1)
            
            message_label = ttk.Label(message_card, text=self.message_var.get(), 
                                    font=("Segoe UI", 12), 
                                    wraplength=380,
                                    justify=tk.CENTER,
                                    style='Modern.TLabel')
            message_label.grid(row=0, column=0, pady=10)
            
            # Button frame
            button_frame = ttk.Frame(main_frame, style='Modern.TFrame')
            button_frame.grid(row=2, column=0, pady=10)
            
            ok_button = ttk.Button(button_frame, text="✓ Got it!", 
                                 command=popup.destroy, style='Success.TButton')
            ok_button.pack(side=tk.LEFT, padx=(0, 15), ipadx=15, ipady=8)
            
            snooze_button = ttk.Button(button_frame, text="⏱ Snooze 1 min", 
                                     command=lambda: self.snooze_reminder(popup), style='Accent.TButton')
            snooze_button.pack(side=tk.LEFT, ipadx=15, ipady=8)
            
            popup.protocol("WM_DELETE_WINDOW", popup.destroy)
            
            popup.bell()
            
        self.root.after(0, show_popup)
        
    def snooze_reminder(self, popup):
        popup.destroy()
        if self.is_running:
            snooze_thread = threading.Thread(target=self.snooze_loop, daemon=True)
            snooze_thread.start()
            
    def snooze_loop(self):
        time.sleep(60)
        if self.is_running:
            self.show_reminder()
            
    def save_settings(self):
        settings = {
            "interval": self.interval_var.get(),
            "message": self.message_var.get()
        }
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception:
            pass  # Silently fail if unable to save
    
    def load_settings(self):
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    self.interval_var.set(settings.get("interval", ""))
                    self.message_var.set(settings.get("message", "set reminder"))
        except Exception:
            pass  # Silently fail if unable to load, use defaults
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def create_tray_icon(self):
        # Create a simple reminder bell icon
        image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw bell shape
        draw.ellipse([16, 12, 48, 44], fill='#007acc', outline='#005a9e', width=2)
        draw.rectangle([28, 44, 36, 52], fill='#007acc', outline='#005a9e', width=1)
        draw.ellipse([30, 50, 34, 54], fill='#ffd700')
        
        return image
    
    def setup_tray(self):
        icon_image = self.create_tray_icon()
        
        # Create tray menu
        menu = pystray.Menu(
            pystray.MenuItem("Show", self.show_window, default=True),
            pystray.MenuItem("Hide", self.hide_window),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Start Reminders", self.tray_start_reminders),
            pystray.MenuItem("Stop Reminders", self.tray_stop_reminders),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self.quit_app)
        )
        
        self.tray_icon = pystray.Icon("Reminder", icon_image, "Reminder Widget", menu)
    
    def show_window(self, icon=None, item=None):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self, icon=None, item=None):
        self.root.withdraw()
    
    def tray_start_reminders(self, icon=None, item=None):
        if self.interval_var.get() and self.message_var.get().strip():
            try:
                self.interval_minutes = float(self.interval_var.get())
                if self.interval_minutes > 0 and not self.is_running:
                    self.start_reminders()
            except ValueError:
                pass
    
    def tray_stop_reminders(self, icon=None, item=None):
        if self.is_running:
            self.stop_reminders()
    
    def quit_app(self, icon=None, item=None):
        self.save_settings()
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.quit()
        sys.exit()
    
    def on_closing(self):
        # Hide to tray instead of closing
        self.hide_window()
    
    def run(self):
        # Override close button to hide to tray
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start tray icon in separate thread
        tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        tray_thread.start()
        
        # Start minimized to tray
        self.root.withdraw()
        
        self.root.mainloop()

if __name__ == "__main__":
    app = ReminderWidget()
    app.run()
import customtkinter as ctk
import os
import sys

# Ensure proper path loading
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database.init_db import init_database
from gui.login_window import LoginWindow
from gui.dashboard import Dashboard

# Initialize appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class SecureSNMPMonitorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Secure SNMP Monitor")
        self.geometry("1100x700")
        
        # Initialize DB if not exists
        if not os.path.exists("monitor.db"):
            init_database()
            
        self.dashboard = None
        self.show_login()

    def show_login(self):
        # Hide main window during login
        self.withdraw()
        
        if self.dashboard:
            self.dashboard.on_close()
            self.dashboard.destroy()
            self.dashboard = None
            
        # Open Login
        login = LoginWindow(self, self.on_login_success)
        login.protocol("WM_DELETE_WINDOW", self.on_close_app)

    def on_login_success(self, user):
        # Show main window
        self.deiconify()
        self.dashboard = Dashboard(self, user, self)
        self.dashboard.pack(fill="both", expand=True)

    def on_close_app(self):
        self.destroy()
        sys.exit(0)

if __name__ == "__main__":
    app = SecureSNMPMonitorApp()
    app.protocol("WM_DELETE_WINDOW", lambda: sys.exit(0))
    app.mainloop()

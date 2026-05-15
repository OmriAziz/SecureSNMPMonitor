import customtkinter as ctk
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from security.encryption import verify_password
from database.db_manager import DatabaseManager

class LoginWindow(ctk.CTkToplevel):
    def __init__(self, master, on_login_success):
        super().__init__(master)

        self.on_login_success = on_login_success
        self.db = DatabaseManager()

        self.title("Secure SNMP Monitor - Login")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Make the login window behave as a modal to the root window
        self.transient(master)
        self.grab_set()

        # Centering
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main frame
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Title
        self.title_label = ctk.CTkLabel(self.main_frame, text="Admin Login", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(40, 20))

        # Username
        self.username_entry = ctk.CTkEntry(self.main_frame, placeholder_text="Username", width=250, height=40)
        self.username_entry.grid(row=1, column=0, padx=20, pady=10)

        # Password
        self.password_entry = ctk.CTkEntry(self.main_frame, placeholder_text="Password", show="*", width=250, height=40)
        self.password_entry.grid(row=2, column=0, padx=20, pady=10)

        # Error label
        self.error_label = ctk.CTkLabel(self.main_frame, text="", text_color="red")
        self.error_label.grid(row=3, column=0, padx=20, pady=5)

        # Login button
        self.login_button = ctk.CTkButton(self.main_frame, text="Login", command=self.attempt_login, width=250, height=40, font=ctk.CTkFont(weight="bold"))
        self.login_button.grid(row=4, column=0, padx=20, pady=(20, 40))

        self.bind('<Return>', lambda event: self.attempt_login())

    def attempt_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.error_label.configure(text="Please fill all fields.")
            return

        user = self.db.get_user(username)
        if user and verify_password(user['password_hash'], password):
            self.destroy()
            self.on_login_success(user)
        else:
            self.error_label.configure(text="Invalid username or password.")

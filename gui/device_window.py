import customtkinter as ctk

class DeviceWindow(ctk.CTkToplevel):
    def __init__(self, master, db_manager, on_add_callback):
        super().__init__(master)
        
        self.db = db_manager
        self.on_add_callback = on_add_callback
        
        self.title("Add Device")
        self.geometry("400x550")
        self.resizable(False, False)
        self.grab_set() # Modal window
        
        self.grid_columnconfigure(0, weight=1)
        
        # Title
        ctk.CTkLabel(self, text="Add New SNMP Device", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, pady=20)
        
        # Form
        self.ip_entry = ctk.CTkEntry(self, placeholder_text="IP Address (e.g. 192.168.1.1)", width=300)
        self.ip_entry.grid(row=1, column=0, pady=10)
        
        self.hostname_entry = ctk.CTkEntry(self, placeholder_text="Hostname (optional)", width=300)
        self.hostname_entry.grid(row=2, column=0, pady=10)
        
        self.version_var = ctk.StringVar(value="v2c")
        self.version_menu = ctk.CTkOptionMenu(self, variable=self.version_var, values=["v2c", "v3"], command=self.on_version_change, width=300)
        self.version_menu.grid(row=3, column=0, pady=10)
        
        # v2c specific
        self.v2_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.v2_frame.grid(row=4, column=0, pady=10)
        self.community_entry = ctk.CTkEntry(self.v2_frame, placeholder_text="Community String", width=300)
        self.community_entry.pack()
        
        # v3 specific
        self.v3_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.v3_user = ctk.CTkEntry(self.v3_frame, placeholder_text="SNMPv3 Username", width=300)
        self.v3_user.pack(pady=5)
        self.v3_auth = ctk.CTkEntry(self.v3_frame, placeholder_text="Auth Password (SHA)", show="*", width=300)
        self.v3_auth.pack(pady=5)
        self.v3_priv = ctk.CTkEntry(self.v3_frame, placeholder_text="Priv Password (AES)", show="*", width=300)
        self.v3_priv.pack(pady=5)
        
        # Error msg
        self.error_lbl = ctk.CTkLabel(self, text="", text_color="red")
        self.error_lbl.grid(row=5, column=0, pady=5)
        
        # Buttons
        self.add_btn = ctk.CTkButton(self, text="Add Device", command=self.save_device, width=300)
        self.add_btn.grid(row=6, column=0, pady=20)
        
        self.on_version_change("v2c")

    def on_version_change(self, choice):
        if choice == "v2c":
            self.v3_frame.grid_forget()
            self.v2_frame.grid(row=4, column=0, pady=10)
        else:
            self.v2_frame.grid_forget()
            self.v3_frame.grid(row=4, column=0, pady=10)

    def save_device(self):
        ip = self.ip_entry.get().strip()
        hostname = self.hostname_entry.get().strip()
        version = self.version_var.get()
        
        if not ip:
            self.error_lbl.configure(text="IP Address is required")
            return
            
        if version == "v2c":
            comm = self.community_entry.get().strip()
            if not comm:
                self.error_lbl.configure(text="Community string required")
                return
            success = self.db.add_device(ip, hostname, comm, version)
        else:
            user = self.v3_user.get().strip()
            auth = self.v3_auth.get().strip()
            priv = self.v3_priv.get().strip()
            if not user:
                self.error_lbl.configure(text="Username required for v3")
                return
            success = self.db.add_device(ip, hostname, "", version, user, auth, priv)

        if success:
            self.on_add_callback()
            self.destroy()
        else:
            self.error_lbl.configure(text="Failed to add (IP might exist)")

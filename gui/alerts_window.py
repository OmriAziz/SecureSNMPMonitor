import customtkinter as ctk

class AlertsWindow(ctk.CTkToplevel):
    def __init__(self, master, db_manager):
        super().__init__(master)
        
        self.db = db_manager
        
        self.title("System Alerts")
        self.geometry("600x400")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(self, text="Recent Alerts", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, pady=10)
        
        # Scrollable frame for alerts
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.scroll_frame.grid_columnconfigure(1, weight=1)
        
        self.load_alerts()

    def load_alerts(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        alerts = self.db.get_alerts(limit=50)
        
        if not alerts:
            ctk.CTkLabel(self.scroll_frame, text="No alerts found.").grid(row=0, column=0, pady=20)
            return

        for i, alt in enumerate(alerts):
            # Color coding severity
            color = "white"
            if alt['severity'] == "CRITICAL":
                color = "#ff4444"
            elif alt['severity'] == "WARNING":
                color = "#ffbb33"
                
            frame = ctk.CTkFrame(self.scroll_frame, fg_color="#333333")
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            frame.grid_columnconfigure(1, weight=1)
            
            ctk.CTkLabel(frame, text=f"[{alt['timestamp']}]", width=150, anchor="w").grid(row=0, column=0, padx=5, pady=5)
            ctk.CTkLabel(frame, text=f"{alt['ip']} - {alt['message']}", text_color=color, anchor="w").grid(row=0, column=1, padx=5, pady=5)
            ctk.CTkLabel(frame, text=alt['severity'], text_color=color, width=80).grid(row=0, column=2, padx=5, pady=5)

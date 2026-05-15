import customtkinter as ctk
import sys
import os
import threading

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from gui.charts import RealTimeChart
from gui.device_window import DeviceWindow
from gui.alerts_window import AlertsWindow
from monitoring.monitor_engine import MonitorEngine
from monitoring.alerts_manager import AlertsManager
from database.db_manager import DatabaseManager
from reports.pdf_generator import PDFGenerator
from snmp.device_scanner import DeviceScanner

class Dashboard(ctk.CTkFrame):
    def __init__(self, master, user, app_reference):
        super().__init__(master)
        self.user = user
        self.app = app_reference
        self.db = DatabaseManager()
        self.alerts_manager = AlertsManager(self.db)
        self.monitor_engine = MonitorEngine(self.db, self.alerts_manager)
        
        # UI Callback for thread updates
        self.monitor_engine.set_ui_callback(self.on_device_update)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Secure SNMP\nMonitor", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.add_dev_btn = ctk.CTkButton(self.sidebar_frame, text="Add Device", command=self.open_add_device)
        self.add_dev_btn.grid(row=1, column=0, padx=20, pady=10)
        
        self.alerts_btn = ctk.CTkButton(self.sidebar_frame, text="View Alerts", command=self.open_alerts)
        self.alerts_btn.grid(row=2, column=0, padx=20, pady=10)
        
        self.report_btn = ctk.CTkButton(self.sidebar_frame, text="Generate Report", command=self.generate_report)
        self.report_btn.grid(row=3, column=0, padx=20, pady=10)
        
        self.scan_btn = ctk.CTkButton(self.sidebar_frame, text="Network Scan", command=self.open_scanner)
        self.scan_btn.grid(row=4, column=0, padx=20, pady=10)

        self.logout_btn = ctk.CTkButton(self.sidebar_frame, text="Logout", command=self.logout)
        self.logout_btn.grid(row=7, column=0, padx=20, pady=20)

        # --- Main Content ---
        self.main_content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(1, weight=1)
        
        # Top Stats
        self.stats_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self.stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        self.lbl_total = ctk.CTkLabel(self.stats_frame, text="Total Devices: 0", font=ctk.CTkFont(size=16))
        self.lbl_total.grid(row=0, column=0)
        self.lbl_online = ctk.CTkLabel(self.stats_frame, text="Online: 0", font=ctk.CTkFont(size=16), text_color="green")
        self.lbl_online.grid(row=0, column=1)
        self.lbl_offline = ctk.CTkLabel(self.stats_frame, text="Offline: 0", font=ctk.CTkFont(size=16), text_color="red")
        self.lbl_offline.grid(row=0, column=2)
        
        # Middle: Charts
        self.charts_frame = ctk.CTkFrame(self.main_content, height=250)
        self.charts_frame.grid(row=1, column=0, sticky="new", pady=(0, 20))
        self.charts_frame.grid_columnconfigure((0,1), weight=1)
        
        self.cpu_chart = RealTimeChart(self.charts_frame, "Avg CPU Usage (%)", "CPU %", color="#00ffcc")
        self.cpu_chart.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        self.mem_chart = RealTimeChart(self.charts_frame, "Avg Memory Usage (%)", "Mem %", color="#ff00cc")
        self.mem_chart.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        # Bottom: Device Table
        self.table_frame = ctk.CTkScrollableFrame(self.main_content)
        self.table_frame.grid(row=2, column=0, sticky="nsew")
        self.table_frame.grid_columnconfigure((0,1,2,3,4,5), weight=1)
        
        headers = ["IP", "Hostname", "Status", "CPU", "Mem", "Uptime"]
        for i, h in enumerate(headers):
            ctk.CTkLabel(self.table_frame, text=h, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, padx=5, pady=5)
            
        self.device_widgets = {} # device_id -> { 'status': lbl, 'cpu': lbl, 'mem': lbl, 'uptime': lbl }
        
        self.load_devices()
        self.monitor_engine.start_all()

    def load_devices(self):
        devices = self.db.get_all_devices()
        
        # Clear existing
        for widget in self.device_widgets.values():
            for w in widget.values():
                w.destroy()
        self.device_widgets.clear()
        
        online = 0
        offline = 0
        for i, dev in enumerate(devices):
            row = i + 1
            ctk.CTkLabel(self.table_frame, text=dev['ip']).grid(row=row, column=0)
            ctk.CTkLabel(self.table_frame, text=dev['hostname'] or "-").grid(row=row, column=1)
            
            lbl_status = ctk.CTkLabel(self.table_frame, text=dev['status'])
            lbl_status.grid(row=row, column=2)
            
            lbl_cpu = ctk.CTkLabel(self.table_frame, text="0%")
            lbl_cpu.grid(row=row, column=3)
            
            lbl_mem = ctk.CTkLabel(self.table_frame, text="0%")
            lbl_mem.grid(row=row, column=4)
            
            lbl_up = ctk.CTkLabel(self.table_frame, text="-")
            lbl_up.grid(row=row, column=5)
            
            # Add delete button (optional but good for management)
            btn_del = ctk.CTkButton(self.table_frame, text="X", width=30, fg_color="red", hover_color="darkred", command=lambda d=dev['id']: self.delete_device(d))
            btn_del.grid(row=row, column=6, padx=5)

            self.device_widgets[dev['id']] = {
                'status': lbl_status,
                'cpu': lbl_cpu,
                'mem': lbl_mem,
                'uptime': lbl_up,
                'del': btn_del,
                'ip': ctk.CTkLabel(self.table_frame, text=dev['ip']), # keep references if needed to destroy
                'host': ctk.CTkLabel(self.table_frame, text=dev['hostname'] or "-")
            }
            
            if dev['status'] == 'ONLINE':
                online += 1
            else:
                offline += 1

        self.lbl_total.configure(text=f"Total Devices: {len(devices)}")
        self.lbl_online.configure(text=f"Online: {online}")
        self.lbl_offline.configure(text=f"Offline: {offline}")

    def on_device_update(self, device_id, status, cpu, mem, uptime):
        # Called from a background thread, so we use after()
        def update_ui():
            if device_id in self.device_widgets:
                w = self.device_widgets[device_id]
                w['status'].configure(text=status, text_color="green" if status == "ONLINE" else "red")
                w['cpu'].configure(text=f"{cpu}%")
                w['mem'].configure(text=f"{mem}%")
                
                # Format uptime nicely if possible
                w['uptime'].configure(text=f"{uptime}")
                
                # Recalculate stats & charts (simplified average)
                self.update_stats_and_charts()

        self.after(0, update_ui)

    def update_stats_and_charts(self):
        online = 0
        offline = 0
        total_cpu = 0
        total_mem = 0
        count_online = 0
        
        for widgets in self.device_widgets.values():
            stat = widgets['status'].cget("text")
            if stat == "ONLINE":
                online += 1
                try:
                    total_cpu += float(widgets['cpu'].cget("text").replace('%',''))
                    total_mem += float(widgets['mem'].cget("text").replace('%',''))
                    count_online += 1
                except:
                    pass
            else:
                offline += 1
                
        self.lbl_online.configure(text=f"Online: {online}")
        self.lbl_offline.configure(text=f"Offline: {offline}")
        
        if count_online > 0:
            avg_cpu = total_cpu / count_online
            avg_mem = total_mem / count_online
            self.cpu_chart.update_data(avg_cpu)
            self.mem_chart.update_data(avg_mem)

    def delete_device(self, dev_id):
        self.monitor_engine.stop_device_monitor(dev_id)
        self.db.delete_device(dev_id)
        # Delay the UI reload slightly so CustomTkinter's click animation can finish
        self.after(150, self._reload_table)

    def _reload_table(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        
        headers = ["IP", "Hostname", "Status", "CPU", "Mem", "Uptime", "Action"]
        for i, h in enumerate(headers):
            ctk.CTkLabel(self.table_frame, text=h, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, padx=5, pady=5)
            
        self.load_devices()

    def open_add_device(self):
        DeviceWindow(self, self.db, self.on_device_added)

    def on_device_added(self):
        # Re-fetch devices and restart engine
        self.monitor_engine.stop_all()
        for w in self.table_frame.winfo_children():
            w.destroy()
        headers = ["IP", "Hostname", "Status", "CPU", "Mem", "Uptime", "Action"]
        for i, h in enumerate(headers):
            ctk.CTkLabel(self.table_frame, text=h, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, padx=5, pady=5)
        self.load_devices()
        self.monitor_engine.start_all()

    def open_alerts(self):
        AlertsWindow(self, self.db)

    def generate_report(self):
        pdf_gen = PDFGenerator(self.db)
        try:
            filename = pdf_gen.generate_report()
            ctk.CTkMessagebox(title="Report Generated", message=f"Report saved to:\n{filename}", icon="check")
        except Exception as e:
            pass # Or show error message using CTkMessagebox if installed, otherwise basic print

    def open_scanner(self):
        # A simple dialog to input CIDR and scan
        dialog = ctk.CTkInputDialog(text="Enter CIDR (e.g. 192.168.1.0/24):", title="Network Scan")
        cidr = dialog.get_input()
        if cidr:
            scanner = DeviceScanner(cidr, result_callback=self.on_scan_result)
            scanner.start_scan_thread()

    def on_scan_result(self, ip):
        # Auto-add device as v2c public if it responds to ping. 
        # In a real scenario, we might want user confirmation.
        self.db.add_device(ip, "", "public", "v2c")
        self.after(0, self.on_device_added)

    def logout(self):
        self.monitor_engine.stop_all()
        self.app.show_login()

    def on_close(self):
        self.monitor_engine.stop_all()

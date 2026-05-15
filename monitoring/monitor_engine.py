import threading
import time
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from snmp.snmp_manager import SNMPManager
from snmp.oid_library import OIDLibrary
from pythonping import ping

class DeviceMonitor(threading.Thread):
    def __init__(self, device, db_manager, alerts_manager, update_callback=None):
        super().__init__()
        self.device = device
        self.db = db_manager
        self.alerts = alerts_manager
        self.update_callback = update_callback
        self.daemon = True
        self._stop_event = threading.Event()
        
        # Initialize SNMP Manager
        self.snmp = SNMPManager(
            ip=device['ip'],
            version=device['version_snmp'],
            community=device['community'],
            user=device['snmp_user'],
            auth_key=device['snmp_auth_pass'],
            priv_key=device['snmp_priv_pass']
        )

    def stop(self):
        self._stop_event.set()

    def run(self):
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self.snmp.init_engine()

        while not self._stop_event.is_set():
            # 1. Ping test
            try:
                response = ping(self.device['ip'], count=1, timeout=1)
                is_online = response.success()
            except Exception:
                is_online = False

            status = 'ONLINE' if is_online else 'OFFLINE'
            
            # Update DB Status if changed
            if self.device.get('status') != status:
                self.db.update_device_status(self.device['id'], status)
                self.device['status'] = status

            cpu = 0.0
            mem = 0.0
            uptime = "0"
            err = None
            
            if is_online:
                # 2. Get SNMP metrics (using generic host resources for sim/real compatibility)
                # Uptime
                val, err = loop.run_until_complete(self.snmp.get_async(OIDLibrary.SYS_UPTIME))
                if not err and val:
                    uptime = val
                elif err:
                    # If we can't even get uptime, SNMP is failing
                    status = 'SNMP_ERROR'
                    self.db.update_device_status(self.device['id'], status)

                if status != 'SNMP_ERROR':
                    # CPU Approximation (Standard Host Resources)
                    cpu_val, err_cpu = loop.run_until_complete(self.snmp.get_async(OIDLibrary.HR_PROCESSOR_LOAD))
                    if not err_cpu and cpu_val:
                        try:
                            cpu = float(cpu_val)
                        except ValueError:
                            pass
                    # For Cisco devices, try alternative OID if the first one failed
                    elif err_cpu:
                        cpu_val_cisco, err_cisco = loop.run_until_complete(self.snmp.get_async(OIDLibrary.CISCO_CPU_5MIN))
                        if not err_cisco and cpu_val_cisco:
                            try:
                                cpu = float(cpu_val_cisco)
                            except ValueError:
                                pass

            # 3. Store History
            self.db.add_history(self.device['id'], cpu, mem, 0, 0, uptime)

            # 4. Check Alerts
            self.alerts.check_metrics(self.device['id'], cpu, mem, status)

            # 5. Notify UI
            if self.update_callback:
                self.update_callback(self.device['id'], status, cpu, mem, uptime)

            # Sleep interval
            for _ in range(10): # Check stop event frequently during sleep
                if self._stop_event.is_set():
                    break
                time.sleep(1)
        
        loop.close()


class MonitorEngine:
    def __init__(self, db_manager, alerts_manager):
        self.db = db_manager
        self.alerts = alerts_manager
        self.monitors = {}
        self.ui_callback = None

    def set_ui_callback(self, callback):
        self.ui_callback = callback

    def start_all(self):
        devices = self.db.get_all_devices()
        for device in devices:
            self.start_device_monitor(device)

    def start_device_monitor(self, device):
        device_id = device['id']
        if device_id in self.monitors:
            self.monitors[device_id].stop()
        
        monitor = DeviceMonitor(device, self.db, self.alerts, self.ui_callback)
        self.monitors[device_id] = monitor
        monitor.start()

    def stop_device_monitor(self, device_id):
        if device_id in self.monitors:
            self.monitors[device_id].stop()
            del self.monitors[device_id]

    def stop_all(self):
        for monitor in self.monitors.values():
            monitor.stop()
        self.monitors.clear()

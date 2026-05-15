class AlertsManager:
    def __init__(self, db_manager):
        self.db = db_manager
        
        # Thresholds
        self.CPU_THRESHOLD = 80.0
        self.MEM_THRESHOLD = 80.0

    def check_metrics(self, device_id, cpu, memory, status):
        # Check Device Down
        if status == 'OFFLINE':
            self.db.add_alert(device_id, 'DEVICE_DOWN', 'CRITICAL', 'Device is unreachable.')
            return

        # Check CPU
        if cpu is not None and cpu > self.CPU_THRESHOLD:
            self.db.add_alert(device_id, 'HIGH_CPU', 'WARNING', f'CPU usage is high: {cpu}%')

        # Check Memory
        if memory is not None and memory > self.MEM_THRESHOLD:
            self.db.add_alert(device_id, 'HIGH_MEMORY', 'WARNING', f'Memory usage is high: {memory}%')

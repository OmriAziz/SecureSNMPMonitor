# This module can be used to map raw SQLite tuples/rows to Python Objects
# Currently, db_manager handles row_factory internally to return Dicts.

class Device:
    def __init__(self, id, ip, hostname, community, version_snmp, status):
        self.id = id
        self.ip = ip
        self.hostname = hostname
        self.community = community
        self.version_snmp = version_snmp
        self.status = status

class Alert:
    def __init__(self, id, device_id, type, severity, message, timestamp):
        self.id = id
        self.device_id = device_id
        self.type = type
        self.severity = severity
        self.message = message
        self.timestamp = timestamp

class HistoryEntry:
    def __init__(self, id, device_id, cpu, memory, uptime, timestamp):
        self.id = id
        self.device_id = device_id
        self.cpu = cpu
        self.memory = memory
        self.uptime = uptime
        self.timestamp = timestamp

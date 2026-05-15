import sqlite3
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from security.encryption import encrypt_data, decrypt_data
from database.init_db import DB_PATH

class DatabaseManager:
    def __init__(self):
        self.db_path = DB_PATH

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # --- DEVICES ---
    def add_device(self, ip, hostname, community, version_snmp, snmp_user="", snmp_auth="", snmp_priv=""):
        try:
            enc_community = encrypt_data(community) if community else ""
            enc_auth = encrypt_data(snmp_auth) if snmp_auth else ""
            enc_priv = encrypt_data(snmp_priv) if snmp_priv else ""

            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO devices (ip, hostname, community, version_snmp, snmp_user, snmp_auth_pass, snmp_priv_pass, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'UNKNOWN')
            ''', (ip, hostname, enc_community, version_snmp, snmp_user, enc_auth, enc_priv))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False # IP already exists

    def get_all_devices(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM devices")
        rows = cursor.fetchall()
        conn.close()
        
        devices = []
        for r in rows:
            device = dict(r)
            device['community'] = decrypt_data(device['community']) if device['community'] else ""
            device['snmp_auth_pass'] = decrypt_data(device['snmp_auth_pass']) if device['snmp_auth_pass'] else ""
            device['snmp_priv_pass'] = decrypt_data(device['snmp_priv_pass']) if device['snmp_priv_pass'] else ""
            devices.append(device)
        return devices

    def update_device_status(self, device_id, status):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE devices SET status=? WHERE id=?", (status, device_id))
        conn.commit()
        conn.close()
        
    def delete_device(self, device_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM devices WHERE id=?", (device_id,))
        conn.commit()
        conn.close()

    # --- HISTORY ---
    def add_history(self, device_id, cpu, memory, traffic_in=0, traffic_out=0, uptime=""):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (device_id, cpu, memory, traffic_in, traffic_out, uptime)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (device_id, cpu, memory, traffic_in, traffic_out, uptime))
        conn.commit()
        conn.close()

    def get_history(self, device_id, limit=50):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM history WHERE device_id=? ORDER BY timestamp DESC LIMIT ?
        ''', (device_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows[::-1]] # return in chronological order

    # --- ALERTS ---
    def add_alert(self, device_id, alert_type, severity, message):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (device_id, type, severity, message)
            VALUES (?, ?, ?, ?)
        ''', (device_id, alert_type, severity, message))
        conn.commit()
        conn.close()

    def get_alerts(self, limit=100):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, d.ip, d.hostname, a.type, a.severity, a.message, a.timestamp 
            FROM alerts a 
            LEFT JOIN devices d ON a.device_id = d.id 
            ORDER BY a.timestamp DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    # --- USERS ---
    def get_user(self, username):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

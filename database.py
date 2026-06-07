import os
import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="network_logs.db"):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.db_name = os.path.join(BASE_DIR, db_name)
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS security_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                protocol TEXT,
                source_ip TEXT,
                src_port INTEGER,
                dest_ip TEXT,
                dst_port INTEGER,
                alert_type TEXT,
                severity TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS all_traffic (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                protocol TEXT,
                source_ip TEXT,
                src_port INTEGER,
                dest_ip TEXT,
                dst_port INTEGER
            )
        ''')
        
        # --- OPTIMIZATION 1: B-TREE PERFORMANCE INDEXES ---
        # Accelerates 'ORDER BY timestamp DESC' and LIMIT queries drastically
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_traffic_timestamp ON all_traffic(timestamp DESC);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON security_alerts(timestamp DESC);")
        
        # Clear stale data for the new session
        try:
            cursor.execute("DELETE FROM all_traffic;")
            cursor.execute("DELETE FROM security_alerts;")
            cursor.execute("DELETE FROM sqlite_sequence;")
            conn.commit()
            print("[*] Database engine optimized: Indexes verified and tables flushed.")
        except sqlite3.Error as e:
            print(f"[!] Initialization error: {e}")
            
        conn.close()

    def log_alert(self, protocol, src_ip, src_port, dest_ip, dst_port, alert_type, severity):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO security_alerts (timestamp, protocol, source_ip, src_port, dest_ip, dst_port, alert_type, severity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (timestamp, protocol, src_ip, src_port, dest_ip, dst_port, alert_type, severity))
        conn.commit()
        conn.close()

    def log_traffic(self, protocol, src_ip, src_port, dest_ip, dst_port):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO all_traffic (timestamp, protocol, source_ip, src_port, dest_ip, dst_port)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, protocol, src_ip, src_port, dest_ip, dst_port))
        conn.commit()
        conn.close()
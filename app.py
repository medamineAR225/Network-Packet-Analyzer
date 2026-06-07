import os
import sqlite3
import threading
from flask import Flask, render_template, jsonify
import sniffer

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "network_logs.db")

def query_db(query, args=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query, args)
    rows = cursor.fetchall()
    conn.close()
    return (rows[0] if rows else None) if one else rows

@app.route("/")
def dashboard():
    ddos_alerts = query_db("SELECT * FROM security_alerts WHERE alert_type LIKE '%DDoS%' ORDER BY id DESC LIMIT 10")
    standard_alerts = query_db("SELECT * FROM security_alerts WHERE alert_type NOT LIKE '%DDoS%' ORDER BY id DESC LIMIT 10")
    traffic = query_db("SELECT * FROM all_traffic ORDER BY id DESC LIMIT 15")
    total_packets = query_db("SELECT COUNT(*) FROM all_traffic", one=True)[0]
    total_alerts = query_db("SELECT COUNT(*) FROM security_alerts", one=True)[0]
    
    return render_template(
        "index.html", 
        ddos_alerts=ddos_alerts,
        standard_alerts=standard_alerts, 
        traffic=traffic, 
        total_packets=total_packets, 
        total_alerts=total_alerts,
        sniffer_status=sniffer.IS_SNIFFING_ACTIVE
    )

@app.route("/api/toggle", methods=["POST"])
def toggle_sniffer():
    sniffer.IS_SNIFFING_ACTIVE = not sniffer.IS_SNIFFING_ACTIVE
    return jsonify({"status": sniffer.IS_SNIFFING_ACTIVE})

if __name__ == "__main__":
    # Launch packet ingestion on an independent background execution thread
    sniffer_thread = threading.Thread(target=sniffer.start_sniffing, daemon=True)
    sniffer_thread.start()
    print("[*] Background thread launched successfully: Sniffer active.")
    
    # Run Flask Web Application server locally
    app.run(debug=False, host="127.0.0.1", port=5000)
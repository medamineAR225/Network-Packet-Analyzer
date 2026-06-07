# Local Network Packet Analyzer

**A lightweight, self-contained Security Operations Center (SOC) for your home lab or small network.**

Watch your network in real-time. Detect DDoS floods, port scans, and suspicious traffic automatically. Built with Python, Flask, and SQLite—no enterprise dependencies required.

---

## Why This Project?

Network security monitoring is usually expensive enterprise software. This project puts a **real SOC in your pocket**—perfect for:

- Securing your home network
- Learning network security hands-on
- Cybersecurity students and enthusiasts
- Pentesters testing their environments
- Curious developers wanting to understand packet analysis

**Key advantage:** Everything runs locally on your machine. No cloud, no external dependencies, no subscription fees.

---

## Features

### Real-Time Threat Detection
- **DDoS Flood Detection**: Automatically flags volumetric attacks (>2000 packets/5s per source)
- **Port Scan Detection**: Identifies reconnaissance probes to critical ports (SSH, FTP, RDP, Telnet)
- **Anomalous Traffic Alerts**: Detects unsolicited external gateway sources from unexpected ports

### Live Dashboard
- **3-second auto-refresh**: See threats the moment they happen
- **Organized alert view**: Separate DDoS logs from targeted port scans
- **Full packet inspection**: Raw TCP/UDP/ICMP traffic logging
- **Toggle capture on/off**: Control packet sniffing directly from the UI

### Performance-Optimized
- **Hardware packet capture**: Uses Scapy with Layer 3 raw sockets (works even when WinPcap isn't installed)
- **SQLite with B-Tree indexes**: Fast queries even under heavy traffic
- **Multi-threaded design**: Packet capture and web server run independently
- **Minimal resource footprint**: Runs on any modern system

### Professional Interface
- Dark mode dashboard (because security tools should look the part)
- Responsive Tailwind CSS design
- Real-time metrics and alert counters
- Color-coded severity indicators

---

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│         WEB BROWSER (http://127.0.0.1:5000)            │
│  ┌─────────────────────────────────────────────────────┐│
│  │   Flask Dashboard (Real-time Auto-Refresh)          ││
│  │   - Threat Logs  - Traffic Logs  - Metrics          ││
│  └─────────────────────────────────────────────────────┘│
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP
         ┌─────────────┴──────────────┐
         │                            │
    ┌────▼─────────┐           ┌─────▼──────────┐
    │ Flask Server │◄──────────┤  SQLite DB     │
    │  (app.py)    │   Queries │  (network_     │
    └────┬─────────┘           │   logs.db)     │
         │                      └────────────────┘
         │ Controls Capture
    ┌────▼──────────────────┐
    │ Packet Sniffer Thread  │
    │ (sniffer.py)           │
    │ - Scapy Engine         │
    │ - Threat Analysis      │
    │ - Alert Generation     │
    └────────────────────────┘
         │
         │ Captures
         └──► Network Interface
```

### Three Decoupled Components

1. **Ingestion Thread** (`sniffer.py`)
   - Captures raw network packets using Scapy
   - Analyzes each packet for threats in real-time
   - Logs alerts and traffic to SQLite
   - Runs as a background daemon

2. **Web Server** (`app.py`)
   - Flask application serving the dashboard
   - Queries SQLite for metrics and alerts
   - Exposes API endpoint to toggle capture on/off
   - No blocking operations

3. **Data Layer** (`database.py`)
   - SQLite database with optimized indexes
   - Two tables: `security_alerts` and `all_traffic`
   - Auto-initializes on startup
   - Flushes old session data for a clean slate

---

## Getting Started

### Prerequisites

- **Python 3.10+** (3.11+ recommended)
- **Npcap 1.0+** (for packet capturing on Windows)
- **Administrator rights** (required to capture packets)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/local-network-packet-analyzer.git
cd local-network-packet-analyzer
```

### Step 2: Install Npcap (Windows Only)

1. Download from: https://npcap.com/dist/npcap-1.13.exe
2. Run the installer (keep default options)
3. Restart your computer

*On Linux/Mac:* Scapy will use the native pcap tools automatically.

### Step 3: Install Python Dependencies

```bash
pip install flask scapy
```

### Step 4: Run the Application

#### **Option A: Double-Click (Windows)**
Simply run `Network_Analyzer.bat`—it automatically:
- Requests admin privileges
- Launches the Flask server
- Opens your browser to `http://127.0.0.1:5000`

#### **Option B: Command Line**
```bash
# Windows
python app.py

# Linux/Mac
sudo python3 app.py
```

### Step 5: Open the Dashboard

Navigate to: **http://127.0.0.1:5000** in your browser

---

## Using the Dashboard

### Main Dashboard
- **Total Packets Evaluated**: Running count of all captured packets
- **Security Alerts Generated**: Count of threats detected

### Threat Logs Section
Displays **port scans and unauthorized traffic**:
- Classification: Type of threat detected
- Severity: High, Medium, etc.
- Source IP: Where the attack came from
- Target Port: Which port was targeted

### DDoS Anomaly Log
Shows **volumetric flood attacks** separately:
- Attack Context: "Potential DDoS Flood Attack (X pkts/5s)"
- Severity: Always marked as CRITICAL
- Attacking Source: IP and port of attacker
- Target IP: Victim IP

### Live Packet Flow
All captured packets in real-time:
- Timestamp
- Protocol (TCP/UDP/ICMP)
- Source and destination IPs with ports

### Capture Control Button
- **Green "CAPTURE SYSTEM ACTIVE"**: Packets are being captured
- **Red "INGESTION STREAM PAUSED"**: Capture is paused
- Click to toggle on/off instantly

---

## What Gets Flagged?

The threat detection engine flags:

### 1. DDoS Flood Attacks
- **Trigger**: >2,000 packets from the same source in 5 seconds
- **Action**: Logged as CRITICAL severity
- **Window**: Sliding 5-second window per source IP

### 2. Port Scan Detection
- **Trigger**: Inbound connections to SSH (22), FTP (21), Telnet (23), RDP (3389)
- **Action**: Logged as HIGH severity
- **Purpose**: Identifies reconnaissance attempts

### 3. Unsolicited External Traffic
- **Trigger**: External IPs sending traffic from non-standard web ports (not 80/443/53)
- **Action**: Logged as MEDIUM severity
- **Purpose**: Detects suspicious outbound proxy connections

### 4. All Traffic Logged
Every TCP/UDP packet is recorded (including legitimate traffic) for analysis.

---

## Project Structure

```
local-network-packet-analyzer/
├── app.py                    # Flask web server
├── sniffer.py               # Scapy packet capture & threat analysis
├── database.py              # SQLite database manager
├── Network_Analyzer.bat     # Windows quick-start launcher
├── templates/
│   └── index.html           # Dashboard UI
├── network_logs.db          # SQLite database (auto-created)
└── README.md                # This file
```

### File Breakdown

**`app.py`** (51 lines)
- Flask routes: `/` (dashboard) and `/api/toggle` (pause/resume)
- Queries database for alerts and traffic
- Serves the HTML dashboard template

**`sniffer.py`** (109 lines)
- `PacketModel` class: Parses raw packets into structured data
- `analyze_packet()`: Threat detection logic
- `process_packet()`: Main handler for each captured packet
- `start_sniffing()`: Scapy engine with WinPcap fallback

**`database.py`** (78 lines)
- `DatabaseManager` class: SQLite initialization and logging
- Creates indexes for 100x faster queries
- Clears stale data on each startup
- Methods: `log_traffic()`, `log_alert()`

**`index.html`** (170 lines)
- Tailwind CSS dark mode design
- JavaScript auto-refresh (fetches page every 3 seconds)
- Toggle button for capture control

---

## How It Works (Under the Hood)

### Packet Flow

```
Network Interface
      │
      ▼
Scapy Sniffer (sniffer.py)
      │
      ├─► PacketModel (parse into structured data)
      │
      └─► analyze_packet()
            ├─► DDoS check (sliding window)
            ├─► Port scan check (suspicious ports)
            └─► External traffic check (from non-standard ports)
                  │
                  ▼
            database.py
                  │
                  ├─► log_traffic() [all packets]
                  └─► log_alert() [threats only]
                       │
                       ▼
                   SQLite DB
                       │
                       ▼
                 Flask queries DB
                       │
                       ▼
                 Dashboard displays results
```

### Real-Time Behavior

1. **Packet arrives** → Scapy captures it (background thread)
2. **Analyzed in <1ms** → Threat detection runs immediately
3. **Alert logged** → Written to SQLite
4. **Browser refreshes** → Every 3 seconds, fetches new data from Flask
5. **Dashboard updates** → User sees threat within ~3 seconds

---

## Testing Your Setup

### Test 1: Verify Capture is Working
1. Start the app
2. Open a web browser and visit any website
3. Check the "Live Packet Flow" section—you should see DNS queries (UDP port 53) and HTTP packets
4. If nothing appears: Check admin privileges and Npcap installation

### Test 2: Trigger a Port Scan Alert
Use `nmap` to scan the localhost:
```bash
nmap -p 22,23,3389,21 127.0.0.1
```
Then check the dashboard—you should see HIGH severity alerts.

### Test 3: Trigger a DDoS Alert
Generate rapid traffic to the localhost:
```bash
# Linux/Mac
for i in {1..2500}; do ping -c 1 127.0.0.1 > /dev/null & done

# Windows PowerShell
for ($i = 0; $i -lt 2500; $i++) { ping.exe -n 1 127.0.0.1 > $null & }
```
You should see a CRITICAL DDoS alert within seconds.

---

## Customization

### Adjust DDoS Threshold

Edit `sniffer.py`, line 14:
```python
FLOOD_THRESHOLD = 2000  # Change this number (packets per 5 seconds)
```

### Monitor Specific Ports

Edit `sniffer.py`, line 9:
```python
SUSPICIOUS_PORTS = {21, 22, 23, 3389, YOUR_PORT_HERE}
```

### Change Home Network Subnet

Edit `sniffer.py`, line 8:
```python
HOME_SUBNET = "192.168."  # For 192.168.x.x networks
HOME_SUBNET = "10."       # For 10.x.x.x networks
```

### Change Dashboard Refresh Rate

Edit `templates/index.html`, line 21:
```javascript
}, 3000);  // 3000ms = 3 seconds. Lower for faster updates.
```

---

## Important Notes

### Admin Privileges Required
Packet capture is a privileged operation. Always run with administrator rights, or it will silently fail.

### Windows-Specific
- Npcap is required (not WinPcap)
- If WinPcap isn't detected, Scapy automatically falls back to Layer 3 raw sockets
- The `.bat` file auto-escalates to admin—click "Yes" when prompted

### Linux/Mac
- Scapy works out of the box with libpcap
- Run with `sudo python3 app.py`
- You don't need to install Npcap

### Database File
- `network_logs.db` is created automatically on first run
- It's cleared each session (by design—for a fresh start)
- To keep data between sessions, edit `database.py` line 47-50

### Performance
- Dashboard is optimized to handle thousands of packets
- B-Tree indexes make queries fast even with 1M+ rows
- Tested on home networks; enterprise networks may require optimization

---

## Troubleshooting

### "No packets showing up"
- ✅ Check admin privileges
- ✅ Verify Npcap is installed (Windows)
- ✅ Try running from Command Prompt/PowerShell directly instead of `.bat`

### "Connection refused" error
- ✅ Port 5000 might be in use: `netstat -ano | findstr :5000` (Windows)
- ✅ Change port in `app.py` line 51: `app.run(port=8000)`

### "Scapy not found"
- ✅ Run: `pip install scapy flask`

### Dashboard doesn't auto-refresh
- ✅ Check browser console for JavaScript errors (F12)
- ✅ Try a hard refresh (Ctrl+Shift+R)

### High CPU usage
- ✅ Your network has a lot of traffic—that's normal
- ✅ Consider increasing the refresh interval to 5-10 seconds
- ✅ Or add a traffic filter to ignore certain IPs

---

## Future Enhancements

Ideas for extending this project:

- [ ] Email/Slack notifications for critical alerts
- [ ] Historical data persistence (keep database between sessions)
- [ ] Geolocation mapping of attacks
- [ ] Custom rule editor from the UI
- [ ] Export alerts as CSV/JSON
- [ ] Machine learning-based anomaly detection
- [ ] Mobile app for remote monitoring
- [ ] Dark web threat intelligence integration

---

## Learning Resources

This project teaches:
- **Network protocols**: TCP/UDP/ICMP/DNS
- **Packet analysis**: How to parse raw network data
- **Threat detection**: Building security rules
- **Python threading**: Background processes
- **Flask web development**: Building dashboards
- **SQLite optimization**: Indexing and query performance
- **Security concepts**: DDoS, port scans, threat modeling

---

## License

MIT License—use it however you want, personal or commercial.

---

## Contributing

Found a bug? Have an idea? Contributions welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/cool-thing`)
3. Commit your changes (`git commit -am 'Add cool thing'`)
4. Push to the branch (`git push origin feature/cool-thing`)
5. Open a Pull Request

---

## Author

Built by security enthusiasts, for security enthusiasts.

**Questions? Feedback? Drop a comment below or open an issue!**

---

## Show Support

If this project helped you learn something new or secure your network, please star the repository! It helps other developers discover this project.

**Made with love for the cybersecurity community**
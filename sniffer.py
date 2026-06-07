import platform
import time
from scapy.all import sniff, IP, TCP, UDP, conf
from database import DatabaseManager

db = DatabaseManager()

HOME_SUBNET = "192.168."  
SUSPICIOUS_PORTS = {21, 22, 23, 3389}  
SAFE_WEB_PORTS = {80, 443, 53}         

# DDoS State Tracker Constants
traffic_window_tracker = {}
FLOOD_THRESHOLD = 2000       
TIME_WINDOW_SECONDS = 5    

# State engine flag managed by the Web UI
IS_SNIFFING_ACTIVE = True

class PacketModel:
    def __init__(self, scapy_packet):
        self.is_valid = scapy_packet.haslayer(IP)
        if self.is_valid:
            ip_layer = scapy_packet[IP]
            self.src_ip = ip_layer.src
            self.dst_ip = ip_layer.dst
            self.protocol = "Other"
            self.src_port = None
            self.dst_port = None

            if scapy_packet.haslayer(TCP):
                self.protocol = "TCP"
                self.src_port = int(scapy_packet[TCP].sport)
                self.dst_port = int(scapy_packet[TCP].dport)
            elif scapy_packet.haslayer(UDP):
                self.protocol = "UDP"
                self.src_port = int(scapy_packet[UDP].sport)
                self.dst_port = int(scapy_packet[UDP].dport)

def analyze_packet(packet_data):
    current_time = time.time()
    src_ip = packet_data.src_ip

    if src_ip not in traffic_window_tracker:
        traffic_window_tracker[src_ip] = []
    
    traffic_window_tracker[src_ip].append(current_time)
    traffic_window_tracker[src_ip] = [ts for ts in traffic_window_tracker[src_ip] if current_time - ts <= TIME_WINDOW_SECONDS]
    
    if len(traffic_window_tracker[src_ip]) > FLOOD_THRESHOLD:
        db.log_alert(
            protocol=packet_data.protocol,
            src_ip=packet_data.src_ip,
            src_port=packet_data.src_port,
            dest_ip=packet_data.dst_ip,
            dst_port=packet_data.dst_port,
            alert_type=f"Potential DDoS Flood Attack ({len(traffic_window_tracker[src_ip])} pkts/5s)",
            severity="Critical"
        )
        traffic_window_tracker[src_ip] = []
        return

    if packet_data.dst_port in SUSPICIOUS_PORTS:
        db.log_alert(
            protocol=packet_data.protocol,
            src_ip=packet_data.src_ip,
            src_port=packet_data.src_port,
            dest_ip=packet_data.dst_ip,
            dst_port=packet_data.dst_port,
            alert_type=f"Inbound Port Scan Target ({packet_data.dst_port})",
            severity="High"
        )
        return

    if not src_ip.startswith(HOME_SUBNET) and not src_ip.startswith("127."):
        if packet_data.src_port not in SAFE_WEB_PORTS:
            db.log_alert(
                protocol=packet_data.protocol,
                src_ip=packet_data.src_ip,
                src_port=packet_data.src_port,
                dest_ip=packet_data.dst_ip,
                dst_port=packet_data.dst_port,
                alert_type="Unsolicited External Gateway Source",
                severity="Medium"
            )

def process_packet(packet):
    if not IS_SNIFFING_ACTIVE:
        return
        
    parsed = PacketModel(packet)
    if parsed.is_valid:
        db.log_traffic(parsed.protocol, parsed.src_ip, parsed.src_port, parsed.dst_ip, parsed.dst_port)
        analyze_packet(parsed)

def start_sniffing(interface=None):
    print(f"[*] Initializing Security Sniffer on interface: {interface if interface else 'System Default'}...")
    try:
        sniff(iface=interface, prn=process_packet, store=False)
    except RuntimeError as exc:
        err_msg = str(exc).lower()
        if "winpcap" in err_msg or "libpcap" in err_msg or "layer 2" in err_msg:
            print("[!] Driver warning captured. Restructuring engine loop into Layer 3 raw sockets.")
            if platform.system().lower() == "windows":
                sniff(iface=interface, prn=process_packet, store=False, L2socket=conf.L3socket)
            else:
                raise
        else:
            raise
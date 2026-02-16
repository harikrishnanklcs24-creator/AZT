import time
from scapy.all import sniff, IP, TCP, UDP, ICMP
from collections import defaultdict
import threading

class PacketProcessor:
    def __init__(self, interface=None):
        self.interface = interface
        self.flows = defaultdict(lambda: {
            'packet_count': 0,
            'byte_count': 0,
            'start_time': time.time(),
            'end_time': time.time(),
            'src_ports': set(),
            'dst_ports': set(),
            'protocols': set(),
            'failed_connections': 0,
            'packets': []
        })
        self.lock = threading.Lock()
        self.running = False

    def process_packet(self, packet):
        if not packet.haslayer(IP):
            return

        src_ip = packet[IP].src
        dst_ip = packet[IP].dst
        proto = packet[IP].proto
        size = len(packet)
        
        flow_key = (src_ip, dst_ip)
        
        with self.lock:
            flow = self.flows[flow_key]
            flow['packet_count'] += 1
            flow['byte_count'] += size
            flow['end_time'] = time.time()
            flow['protocols'].add(proto)
            
            if packet.haslayer(TCP):
                flow['src_ports'].add(packet[TCP].sport)
                flow['dst_ports'].add(packet[TCP].dport)
                # Simple logic for failed connections tracking
                if packet[TCP].flags == "R" or packet[TCP].flags == "RA":
                    flow['failed_connections'] += 1
            elif packet.haslayer(UDP):
                flow['src_ports'].add(packet[UDP].sport)
                flow['dst_ports'].add(packet[UDP].dport)
            
            # Limited history for feature extraction if needed
            if len(flow['packets']) < 100:
                flow['packets'].append({
                    'size': size,
                    'timestamp': time.time(),
                    'proto': proto
                })

    def start_capture(self, timeout=None):
        self.running = True
        print(f"[*] Starting packet capture on {self.interface or 'default interface'}...")
        sniff(iface=self.interface, prn=self.process_packet, store=0, timeout=timeout)
        self.running = False

    def get_features(self):
        features_list = []
        now = time.time()
        
        with self.lock:
            for (src_ip, dst_ip), data in self.flows.items():
                duration = data['end_time'] - data['start_time']
                if duration == 0: duration = 0.001
                
                pps = data['packet_count'] / duration
                avg_packet_size = data['byte_count'] / data['packet_count']
                
                features = {
                    'src_ip': src_ip,
                    'dst_ip': dst_ip,
                    'pps': pps,
                    'avg_packet_size': avg_packet_size,
                    'failed_connections': data['failed_connections'],
                    'destination_reputation': 1.0, # Default to clean for live
                    'packet_count': data['packet_count'],
                    'duration': duration
                }
                features_list.append(features)
        
        return features_list

    def clear_flows(self):
        with self.lock:
            self.flows.clear()

if __name__ == "__main__":
    # Test capture
    processor = PacketProcessor()
    t = threading.Thread(target=processor.start_capture, kwargs={'timeout': 10})
    t.start()
    t.join()
    print(f"Captured {len(processor.get_features())} flows.")
    for f in processor.get_features()[:5]:
        print(f)

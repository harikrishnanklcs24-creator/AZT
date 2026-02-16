import threading
import time
import logging
import sys
import os

# Allow running from either root or backend folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from backend.packet_processor import PacketProcessor
    from backend.anomaly_detector import AnomalyDetector
    from backend.trust_evaluator import TrustEvaluator
except ImportError:
    from packet_processor import PacketProcessor
    from anomaly_detector import AnomalyDetector
    from trust_evaluator import TrustEvaluator

# Setup logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logging.basicConfig(
    filename=os.path.join(log_dir, 'azt_no.log'),
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)

class ObserverEngine:
    def __init__(self, interface=None):
        self.processor = PacketProcessor(interface)
        self.detector = AnomalyDetector()
        self.evaluator = TrustEvaluator()
        
        self.current_stats = []
        self.alerts = []
        self.running = False
        self.lock = threading.Lock()

    def _automated_response(self, ip, score, status):
        if status == "Untrusted/Blocked":
            msg = f"CRITICAL: IP {ip} BLOCKED due to low trust score ({score:.2f})"
            print(f"\033[91m{msg}\033[0m")
            logging.warning(msg)
            self._add_alert(ip, "Blocking", "Device trust threshold breached.")
        elif status == "Suspicious":
            msg = f"WARNING: IP {ip} flagged as SUSPICIOUS ({score:.2f})"
            print(f"\033[93m{msg}\033[0m")
            logging.info(msg)
            self._add_alert(ip, "Throttling", "Unusual behavior detected.")

    def _add_alert(self, ip, action, reason):
        alert = {
            "timestamp": time.strftime("%H:%M:%S"),
            "ip": ip,
            "action": action,
            "reason": reason
        }
        with self.lock:
            self.alerts.insert(0, alert)
            if len(self.alerts) > 50:
                self.alerts.pop()

    def run_loop(self):
        self.running = True
        # Start packet capture in a separate thread
        capture_thread = threading.Thread(target=self.processor.start_capture)
        capture_thread.daemon = True
        capture_thread.start()
        
        print("[*] Observer Engine running. Collecting baseline...")
        logging.info("Observer Engine started.")
        
        while self.running:
            time.sleep(10) # Process every 10 seconds
            
            features = self.processor.get_features()
            if not features:
                continue
                
            # Train if not trained yet (need some data)
            if not self.detector.is_trained:
                if len(features) > 5:
                    self.detector.train(features)
            
            # Predict anomalies
            anomaly_flags = self.detector.predict(features)
            
            # Update trust scores
            enriched_features = []
            for i, feat in enumerate(features):
                ip = feat['src_ip']
                is_anomalous = anomaly_flags[i] == 1
                
                trust_score = self.evaluator.evaluate(ip, is_anomalous)
                status = self.evaluator.get_status(ip)
                
                feat['trust_score'] = trust_score
                feat['status'] = status
                feat['is_anomalous'] = is_anomalous
                
                # Automated response logic
                if is_anomalous:
                    self._automated_response(ip, trust_score, status)
                
                enriched_features.append(feat)
            
            with self.lock:
                self.current_stats = enriched_features

    def stop(self):
        self.running = False

    def get_dashboard_data(self):
        with self.lock:
            return {
                "stats": self.current_stats,
                "alerts": self.alerts,
                "trust_scores": self.evaluator.get_all_scores()
            }

if __name__ == "__main__":
    engine = ObserverEngine()
    try:
        engine.run_loop()
    except KeyboardInterrupt:
        engine.stop()

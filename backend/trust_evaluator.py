class TrustEvaluator:
    def __init__(self):
        self.device_trust = {} # IP -> Score (0.0 to 1.0)
        self.history = {} # IP -> [Scores]
        self.initial_trust = 0.5 # Zero-Trust: Start with medium trust
        self.penalty = 0.1
        self.recovery = 0.01

    def evaluate(self, ip, is_anomalous):
        if ip not in self.device_trust:
            self.device_trust[ip] = self.initial_trust
            
        current_score = self.device_trust[ip]
        
        if is_anomalous:
            # Decrease trust for anomalies
            new_score = max(0.0, current_score - self.penalty)
        else:
            # Gradually recover trust for normal behavior
            new_score = min(1.0, current_score + self.recovery)
            
        self.device_trust[ip] = new_score
        return new_score

    def get_status(self, ip):
        score = self.device_trust.get(ip, self.initial_trust)
        if score > 0.8:
            return "Trusted"
        elif score > 0.4:
            return "Suspicious"
        else:
            return "Untrusted/Blocked"

    def get_all_scores(self):
        return {ip: {"score": score, "status": self.get_status(ip)} 
                for ip, score in self.device_trust.items()}

if __name__ == "__main__":
    evaluator = TrustEvaluator()
    ip = "192.168.1.100"
    print(f"Initial: {evaluator.evaluate(ip, False)}")
    print(f"Anomaly: {evaluator.evaluate(ip, True)}")
    print(f"Anomaly: {evaluator.evaluate(ip, True)}")
    print(f"Recover: {evaluator.evaluate(ip, False)}")
    print(f"Status: {evaluator.get_status(ip)}")

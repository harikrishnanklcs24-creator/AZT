import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os

class AnomalyDetector:
    def __init__(self, model_path=None):
        if model_path is None:
            # Look for model in root/data
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.model_path = os.path.join(root_dir, 'data', 'model.joblib')
        else:
            self.model_path = model_path
            
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.is_trained = False
        self.feature_cols = ['pps', 'avg_packet_size', 'failed_connections', 'destination_reputation']
        
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                self.is_trained = True
                print(f"[*] Loaded pre-trained model from {self.model_path}")
            except Exception as e:
                print(f"[!] Error loading model: {e}")

    def prepare_data(self, data):
        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            df = data
            
        # Ensure all required features exist, fill with defaults if missing
        for col in self.feature_cols:
            if col not in df.columns:
                df[col] = 0
                
        return df[self.feature_cols]

    def train(self, data):
        prepared_data = self.prepare_data(data)
        if len(prepared_data) > 10:
            self.model.fit(prepared_data)
            self.is_trained = True
            
            # Save the model
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)
            print(f"[*] Anomaly detection model trained and saved to {self.model_path}.")
            return True
        return False

    def predict(self, data):
        if not self.is_trained:
            return [0] * (len(data) if isinstance(data, list) else len(data))
        
        prepared_data = self.prepare_data(data)
        predictions = self.model.predict(prepared_data)
        # Isolation Forest: -1 = anomaly, 1 = normal. Map to: 1 = anomaly, 0 = normal
        return [1 if p == -1 else 0 for p in predictions]

if __name__ == "__main__":
    # Mock data for testing
    detector = AnomalyDetector()
    mock_flows = [
        {'packet_count': 100, 'byte_count': 5000, 'duration': 10, 'pps': 10, 'avg_packet_size': 50, 'port_diversity': 2, 'protocol_count': 1},
        {'packet_count': 100, 'byte_count': 5000, 'duration': 10, 'pps': 10, 'avg_packet_size': 50, 'port_diversity': 2, 'protocol_count': 1},
        {'packet_count': 100, 'byte_count': 5000, 'duration': 10, 'pps': 10, 'avg_packet_size': 50, 'port_diversity': 2, 'protocol_count': 1},
        {'packet_count': 1000, 'byte_count': 500000, 'duration': 1, 'pps': 1000, 'avg_packet_size': 500, 'port_diversity': 100, 'protocol_count': 5}, # Anomaly
    ] * 10
    
    detector.train(mock_flows)
    results = detector.predict(mock_flows)
    print(f"Detected {sum(results)} anomalies in {len(mock_flows)} flows.")

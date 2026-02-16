import pandas as pd
import sys
import os

# Add root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.anomaly_detector import AnomalyDetector
from backend.trust_evaluator import TrustEvaluator

def train_from_csv(csv_path):
    print(f"[*] Reading data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Initialize components
    detector = AnomalyDetector()
    evaluator = TrustEvaluator()
    
    # 1. Train the model
    print("[*] Training Anomaly Detection model...")
    detector.train(df)
    
    # 2. Predict anomalies for the dataset
    print("[*] Evaluating Trust Scores for dataset...")
    anomaly_flags = detector.predict(df)
    
    results = []
    for i, row in df.iterrows():
        ip = row['source_ip']
        is_anomalous = anomaly_flags[i] == 1
        
        # Calculate trust score based on behavior
        # We use the evaluator to simulate the stateful trust
        trust_score = evaluator.evaluate(ip, is_anomalous)
        status = evaluator.get_status(ip)
        
        results.append({
            "source_ip": ip,
            "destination_ip": row['destination_ip'],
            "pps": row['pps'],
            "anomaly": "⚠️ YES" if is_anomalous else "NO",
            "trust_score": f"{trust_score*100:.1f}%",
            "status": status
        })
    
    # Save a report
    report_df = pd.DataFrame(results)
    report_path = "data/csv_processing_report.csv"
    report_df.to_csv(report_path, index=False)
    
    print(f"\n[+] Training Complete!")
    print(f"[+] Processed {len(df)} rows.")
    print(f"[+] Found {sum(anomaly_flags)} anomalous flows.")
    print(f"[+] Report saved to {report_path}")
    
    # Show top suspicious devices
    print("\nTop Blocked/Suspicious Devices:")
    print(report_df[report_df['status'] != 'Trusted'].head(10))

if __name__ == "__main__":
    csv_file = "azt_no_training_data_300_rows.csv"
    if os.path.exists(csv_file):
        train_from_csv(csv_file)
    else:
        print(f"[!] CSV file {csv_file} not found.")

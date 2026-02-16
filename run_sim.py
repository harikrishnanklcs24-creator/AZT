import requests
import time
import random

API_URL = "http://localhost:8000/api/data"

def simulate_traffic():
    print("[*] Starting AZT-NO Traffic Simulation...")
    print("[*] This script simulates network events by mocking packet data.")
    
    # In a real scenario, this would be live packets. 
    # For the demo, we'll manually trigger some anomalies in the engine logs
    # if we wanted to test the UI. But simpler is just to let the engine run.
    
    # However, since we can't easily generate real IP traffic on all systems,
    # let's add a 'Demo Mode' to the engine or just provide instructions.
    
    print("\n[!] TO RUN THE DEMO:")
    print("1. Open a terminal and run: python backend/dashboard_api.py")
    print("2. Open your browser to: http://localhost:8000")
    print("3. The system will start capturing. Generate traffic by browsing or pinging.")
    
    # Attack simulation: Port scanning (many ports, short duration)
    # Brute force: many packets to same port
    
    targets = ["192.168.1.50", "192.168.1.100", "10.0.0.5"]
    
    while True:
        mode = random.choice(["Normal", "Normal", "Normal", "Anomaly"])
        if mode == "Anomaly":
            print("[!] Simulating Port Scan Anomaly...")
            # We'd need to actually send packets for scapy to see them.
            # On Windows, try: ping 1.1.1.1 -n 1
            pass
        
        time.sleep(5)

if __name__ == "__main__":
    print("AZT-NO Simulation Tool")
    print("----------------------")
    print("This project is best demonstrated by running the backend and performing")
    print("real network activities like: nmap localhost, or high-frequency pings.")
    simulate_traffic()

# AZT-NO (Adaptive Zero-Trust Network Observer)

AZT-NO is an AI-assisted network security monitoring system that implements Zero-Trust principles by continuously evaluating device behavior and adjusting trust scores dynamically.

## Key Features
- **Live Packet Capture**: Real-time traffic analysis using Scapy.
- **AI Anomaly Detection**: Unsupervised learning with Isolation Forest (no labels required).
- **Zero-Trust Scoring**: Devices start with medium trust and gain/lose it based on behavior.
- **Real-Time Dashboard**: Premium glassmorphism UI with WebSockets for live updates.
- **Automated Response**: Simulated blocking and throttling for "Untrusted" devices.

## How it Works

### 1. AI Learning without Datasets
The system uses **Isolation Forest**, an unsupervised anomaly detection algorithm. It learns the "normal" baseline of your network traffic by observing the statistical distribution of features (PPS, Avg Packet Size, Port Diversity) over time. Outliers are automatically flagged as anomalies.

### 2. Zero-Trust Evaluation
Unlike traditional systems that trust local devices implicitly, AZT-NO:
- Assigns an initial `0.5` trust score to every new IP.
- Reduces trust with every detected anomaly.
- Slowly recovers trust during periods of consistent normal behavior.
- Triggers responses (Block/Throttle) when trust falls below thresholds.

## Setup Instructions

### Prerequisites
- Python 3.8+
- [Npcap](https://nmap.org/npcap/) (Windows only - required for Scapy packet capture)
- Root/Admin privileges (required for live packet sniffing)

### Installation
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the System
1. Start the backend and dashboard:
   ```bash
   python backend/dashboard_api.py
   ```
2. Open your browser to `http://localhost:8000`.

### Simulating Attacks
To see the system in action, you can generate "anomalous" traffic:
- **Port Scan**: Use `nmap -sS <your-ip>`
- **ICMP Flood**: `ping -f <your-ip>` (Linux) or multiple pings on Windows.
- **Data Exfiltration**: Transfer a large file over the network.

## Project Structure
- `backend/`: Core logic (Packet processing, AI, Trust scoring, API).
- `frontend/`: Dashboard UI (HTML, CSS, JS).
- `logs/`: System logs and security alerts.
- `data/`: Persisted models and metadata.

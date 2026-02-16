import os
import sys
import uvicorn

# Get the absolute path of the directory containing main.py
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

# Change CWD to root directory to ensure relative paths work
os.chdir(ROOT_DIR)

if __name__ == "__main__":
    print("""
    =========================================
    AZT-NO : Adaptive Zero-Trust Network Observer
    =========================================
    """)
    from backend.dashboard_api import app
    uvicorn.run(app, host="0.0.0.0", port=8000)

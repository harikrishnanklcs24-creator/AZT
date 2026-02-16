import sys
import os

# Allow running from either root or backend folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import asyncio
import json

try:
    from backend.observer_engine import ObserverEngine
except ImportError:
    from observer_engine import ObserverEngine

import threading

app = FastAPI()

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the observer engine
engine = ObserverEngine()

# Start the engine in a background thread
@app.on_event("startup")
async def startup_event():
    thread = threading.Thread(target=engine.run_loop)
    thread.daemon = True
    thread.start()

@app.get("/api/data")
async def get_data():
    return engine.get_dashboard_data()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = engine.get_dashboard_data()
            await websocket.send_text(json.dumps(data))
            await asyncio.sleep(2) # Stream updates every 2s
    except WebSocketDisconnect:
        print("[*] Client disconnected from WebSocket")
    except Exception as e:
        print(f"[!] WS Error: {e}")

# Serve frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

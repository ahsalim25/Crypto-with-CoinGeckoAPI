import requests
from datetime import datetime
import time
import socket
import os

def wait_for_dns(host, max_tries=10):
    for i in range(max_tries):
        try:
            ip = socket.gethostbyname(host)
            print(f"[🔍 DNS OK] {host} resolved to {ip}")
            return
        except socket.gaierror:
            print(f"[⏳ Waiting for DNS #{i+1}] Cannot resolve {host}")
            time.sleep(3)
    raise RuntimeError(f"[💥] DNS lookup failed for '{host}' after {max_tries} tries")

API_HOST = os.getenv("API_HOST", "api")
API_URL = f"http://{API_HOST}:8000/predict/live"
API_PORT = 8000
ENDPOINT = f"http://{API_HOST}:{API_PORT}/predict/live"
INTERVAL_SECONDS = 60
MAX_RETRIES = 5

URL = f"http://{API_HOST}:8000/ping"

for attempt in range(5):
    try:
        r = requests.get(URL, timeout=5)
        if r.status_code == 200:
            print("[✅ API Available]")
            break
    except Exception as e:
        print(f"[⏳ Attempt {attempt+1}] API not ready — retrying in 3s...")
        time.sleep(3)
else:
    print("[❌ API Unreachable after 5 attempts]")

def wait_for_dns():
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            ip = socket.gethostbyname(API_HOST)
            print(f"[🌐 DNS OK] {API_HOST} resolved to {ip}")
            return True
        except socket.gaierror as e:
            print(f"[❌ DNS FAIL #{attempt}] {e}")
            time.sleep(2 * attempt)
    print("[💀 DNS dead after retries]")
    return False

def check_endpoint():
    try:
        response = requests.get(ENDPOINT, timeout=10)
        if response.status_code == 200:
            print(f"[✅ {datetime.utcnow()}] /predict/live healthy")
            print("→ Response:", response.json())
        else:
            print(f"[⚠️ {datetime.utcnow()}] Status code:", response.status_code)
            print("→ Detail:", response.json().get("detail"))
    except Exception as e:
        print(f"[💥 {datetime.utcnow()}] Health check failed:", e)

if __name__ == "__main__":
    print("🩺 Starting health check...")
    if wait_for_dns():
        while True:
            check_endpoint()
            time.sleep(INTERVAL_SECONDS)
    else:
        print("🚫 Health check aborted — DNS not available")

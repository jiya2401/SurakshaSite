import requests
import time
import subprocess
import sys
import os

# Start the server
print("Starting FastAPI server...")
server_process = subprocess.Popen([
    sys.executable, "-m", "uvicorn", "api:app"
], cwd=os.path.dirname(__file__))

# Wait for server to start
time.sleep(2)

# Test the API
url = "http://localhost:8000/predict"
test_data = {
    "speed": 60,
    "load": 50,
    "temperature": 75
}

try:
    print("Testing API...")
    response = requests.post(url, json=test_data, timeout=5)
    print("Status Code:", response.status_code)
    print("Response:", response.json())
except requests.exceptions.RequestException as e:
    print("Request failed:", e)
finally:
    # Stop the server
    print("Stopping server...")
    server_process.terminate()
    server_process.wait()
import json
import subprocess
import psutil
from flask import Flask, jsonify

app = Flask(__name__)

def battery():
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=5)
        return json.loads(out)
    except Exception:
        return {"error": "termux-api not available"}

@app.route("/")
def home():
    return "<h1>Phone Server v2 is running</h1><p>Check <a href='/health'>/health</a> and <a href='/metrics'>/metrics</a></p>"

@app.route("/health")
def health():
    return jsonify(status="ok")

@app.route("/metrics")
def metrics():
    try:
        cpu = psutil.cpu_percent(interval=0.5)
    except Exception:
        cpu = None
    try:
        mem = psutil.virtual_memory()
        ram = {"ram_percent": mem.percent, "ram_total_mb": mem.total // 1024 // 1024}
    except Exception:
        ram = {"ram_percent": None, "ram_total_mb": None}
    try:
        disk = psutil.disk_usage("/data/data/com.termux/files/home").percent
    except Exception:
        disk = None
    return jsonify(cpu_percent=cpu, disk_percent=disk, battery=battery(), **ram)

@app.route("/dashboard")
def dashboard():
    import os
    from flask import send_from_directory
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "dashboard.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

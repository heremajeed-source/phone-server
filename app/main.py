import json
import os
import subprocess
from functools import wraps

import cx
import psutil
from flask import Flask, Response, jsonify, request, send_from_directory

app = Flask(__name__)


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        user = os.environ.get("DASH_USER", "admin")
        pw = os.environ.get("DASH_PASS")
        if not pw:
            return Response("Server password not set", 503)
        a = request.authorization
        if not a or a.username != user or a.password != pw:
            return Response(
                "Login required",
                401,
                {"WWW-Authenticate": 'Basic realm="Phone Server"'},
            )
        return f(*args, **kwargs)

    return wrapper


def battery():
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=5)
        return json.loads(out)
    except Exception:
        return {"error": "termux-api not available"}


@app.route("/")
def home():
    return "<h1>Phone Server v2 is running</h1><p>See /health and /dashboard</p>"


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/metrics")
@require_auth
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
@require_auth
def dashboard():
    return send_from_directory(
        os.path.dirname(os.path.abspath(__file__)), "dashboard.html"
    )


@app.route("/api/summary")
@require_auth
def api_summary():
    return jsonify(cx.summary())


@app.route("/api/queues")
@require_auth
def api_queues():
    return jsonify(cx.queues())


@app.route("/api/agents")
@require_auth
def api_agents():
    return jsonify(cx.agents())


@app.route("/api/hourly")
@require_auth
def api_hourly():
    return jsonify(cx.hourly())


@app.route("/cx")
@require_auth
def cx_page():
    return send_from_directory(
        os.path.dirname(os.path.abspath(__file__)), "cx.html"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

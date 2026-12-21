import json
import os
import subprocess
from functools import wraps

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
        return "<h1>Phone Server v2 is running</h1><p>Check <a href='/health'>/health</a> and <a href='/dashboard'>/dashboard</a></p>"

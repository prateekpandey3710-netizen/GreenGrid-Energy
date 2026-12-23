import os
import logging
from flask import Flask, jsonify, render_template, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)
logging.basicConfig(level=logging.INFO)

VERSION = os.getenv("APP_VERSION", "1.0.0")

FACILITIES = [
    {"name": "Coimbatore Solar Park", "generation": 480, "target": 500, "status": "Operational"},
    {"name": "Madurai Solar Park", "generation": 210, "target": 350, "status": "Warning"},
    {"name": "Tirunelveli Solar Park", "generation": 0, "target": 400, "status": "Offline"}
]

@app.before_request
def log_request():
    app.logger.info("Request: %s %s", request.method, request.path)

@app.route("/")
def home():
    total = sum(f["generation"] for f in FACILITIES)
    offline = sum(f["status"] == "Offline" for f in FACILITIES)
    return render_template(
        "index.html",
        facilities=FACILITIES,
        total=total,
        offline=offline,
        version=VERSION
    )

@app.route("/api/facilities")
def facilities():
    return jsonify(FACILITIES)

@app.route("/health")
def health():
    if os.getenv("SIMULATE_FAILURE") == "true":
        app.logger.error("Simulated application failure")
        return jsonify({"status": "unhealthy", "version": VERSION}), 503
    return jsonify({"status": "healthy", "version": VERSION}), 200

@app.route("/api/summary")
def summary():
    return jsonify({
        "total_facilities": len(FACILITIES),
        "total_generation_kw": sum(f["generation"] for f in FACILITIES),
        "offline_facilities": sum(f["status"] == "Offline" for f in FACILITIES)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

import os
from datetime import datetime

from flask import Flask, jsonify

app = Flask(__name__)

ENVIRONMENT = os.getenv("APP_ENV", "local")
VERSION = "1.0.0"


@app.route("/")
def index():
    return jsonify(
        {
            "service": "devops-lab-api",
            "version": VERSION,
            "environment": ENVIRONMENT,
            "status": "running",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    )


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "healthy",
            "service": "devops-lab-api",
            "environment": ENVIRONMENT,
        }
    ), 200


@app.route("/info")
def info():
    return jsonify(
        {
            "service": "devops-lab-api",
            "version": VERSION,
            "environment": ENVIRONMENT,
            "description": "API de exemplo para demonstração de pipeline CI/CD",
            "endpoints": ["/", "/health", "/info"],
        }
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)

"""
Flask application that exposes two endpoints:
- GET /health for uptime checks
- POST /event to validate incoming events and route them through the rule engine
"""

from flask import Flask, jsonify, request

from router import route_event
from schema import validate_and_normalize_event


app = Flask(__name__)


@app.get("/health")
def health() -> dict:
    """Simple healthcheck used by monitoring or uptime tools."""
    return {"service": "workflow_event_orchestrator", "status": "ok"}


@app.post("/event")
def handle_event():
    """Validate, normalize, and route an incoming workflow event."""
    payload = request.get_json(silent=True)
    normalized, errors = validate_and_normalize_event(payload)

    if errors:
        return jsonify({"errors": errors}), 400

    routing_details = route_event(normalized)

    response_body = {
        "normalized_event": normalized,
        **routing_details,
    }

    return jsonify(response_body), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

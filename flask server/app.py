
from flask import Flask, request, jsonify
import logging
import time
from collections import defaultdict

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Rate limiting configuration
RATE_LIMIT = 5
TIME_WINDOW = 60

request_counts = defaultdict(list)


@app.before_request
def limit_requests():
    client_ip = request.remote_addr
    current_time = time.time()

    request_counts[client_ip] = [
        timestamp
        for timestamp in request_counts[client_ip]
        if current_time - timestamp < TIME_WINDOW
    ]

    if len(request_counts[client_ip]) >= RATE_LIMIT:
        return jsonify({"error": "Rate limit exceeded"}), 429

    request_counts[client_ip].append(current_time)


@app.route('/endpoint', methods=['POST'])
def handle_request():
    logging.info(
        "Received request from %s",
        request.remote_addr
    )

    data = request.get_json(silent=True)

    if not data or 'param1' not in data:
        return jsonify({"error": "Invalid input"}), 400

    return jsonify({
        "message": "Data received",
        "received_data": data
    }), 200


if __name__ == '__main__':
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False
    )

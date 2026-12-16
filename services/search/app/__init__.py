from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

@app.route("/<select_type>")
def search(select_type: str):
    """
    Processes the search request provided by the front end, and forwards
    to the responsible microservice.
    """
    like = request.args.get("like")
    assert like is not None

    result = []

    match select_type:
        case "posts":
            response = requests.get(f"http://posts:5000?like={like}")
            result = response.json()

        case "users":
            response = requests.get(f"http://users:5000?like={like}")
            result = response.json()
        case _:
            return jsonify({"error": "Unknown search type selected"}), 400

    return jsonify(result), 200


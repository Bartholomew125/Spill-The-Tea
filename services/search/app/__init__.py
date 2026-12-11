from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

@app.route("/search/<select_type>")
def search(select_type: str):
    query = request.args.get("query")
    assert query is not None

    match select_type:
        case "posts":
            response = requests.get(f"http://posts:5000?query={query}")
        case "users":
            response = requests.get(f"http://users:5000?query={query}")
        case _:
            return {"error": "Unknown search type selected"}, 400

    return jsonify(response.json()), response.status_code


from flask import Flask, request
import requests

app = Flask(__name__)

@app.route("/search/<str:select_type>")
def search(select_type: str):
    query = request.args.get("query")
    assert query is not None
    search_users = False

    match select_type:
        case "posts":
            response = requests.get(f"https://posts?query={query}")
        case "users":
            response = requests.get(f"https://users?query={query}")
        case _:
            return {"error": "Unknown search type selected"}, 400

    if response.ok:
        return {
            "result": response.json()["result"],
            "search_users": search_users
        }
    else:
        return response.json()


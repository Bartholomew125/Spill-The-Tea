from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy

from tests.conftest import EMAIL, PASSWORD


def test_register_post_valid(client: FlaskClient):
    response = client.post("/register", json={
        "email": EMAIL,
        "password": PASSWORD
    })

    assert response.status_code == 201
    assert response.json is not None
    assert response.json["email"] == EMAIL
    assert response.json["display_name"] == "Distinguished Tea Enjoyer"
    assert response.json["biography"] == ""
    

def test_register_post_missing_arguments(client: FlaskClient):
    response = client.post("/register", json={
        "password": PASSWORD
    })

    assert response.status_code == 400
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Missing arguments"


def test_register_post_user_exists(client: FlaskClient):
    test_register_post_valid(client)

    response = client.post("/register", json={
        "email": EMAIL,
        "password": PASSWORD
    })

    assert response.status_code == 409
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "User already exists"

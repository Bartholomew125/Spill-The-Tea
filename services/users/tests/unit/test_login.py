from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

from app import User
from tests.conftest import EMAIL, PASSWORD


def test_login_post_valid(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", json={
        "email": EMAIL,
        "password": PASSWORD
    })

    assert response.status_code == 200
    assert response.json is not None
    assert response.json.get("success") is not None
    assert response.json["success"] == "Login was successful"


def test_login_post_valid_missing_arguments(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", json={
        "password": PASSWORD
    })

    assert response.status_code == 400
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Missing arguments"


def test_login_post_valid_incorrect_credentials(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", json={
        "email": EMAIL,
        "password": "wrong password" 
    })

    assert response.status_code == 401
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Incorrect password or email"


def test_login_post_invalid(client: FlaskClient):
    response = client.post("/login", json={
        "email": EMAIL,
        "password": PASSWORD 
    })

    assert response.status_code == 401
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Incorrect password or email"

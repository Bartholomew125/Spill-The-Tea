
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

from app import User
from tests.conftest import EMAIL, PASSWORD


def test_delete_valid(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.delete("/delete", json={
        "email": EMAIL,
        "password": PASSWORD
    })

    assert response.status_code == 200
    assert response.json is not None
    assert response.json.get("success") is not None
    assert response.json["success"] == "User was successfully deleted"


def test_delete_missing_arguments(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.delete("/delete", json={
        "password": PASSWORD
    })

    assert response.status_code == 400
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Missing arguments"


def test_delete_valid_incorrect_credentials(db: SQLAlchemy, client: FlaskClient):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""
    db.session.add(user)
    db.session.commit()

    response = client.delete("/delete", json={
        "email": EMAIL,
        "password": "wrong password"
    })

    assert response.status_code == 401
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Incorrect password or email"


def test_delete_invalid(client: FlaskClient):
    response = client.delete("/delete", json={
        "email": EMAIL,
        "password": PASSWORD
    })

    assert response.status_code == 401
    assert response.json is not None
    assert response.json.get("error") is not None
    assert response.json["error"] == "Incorrect password or email"

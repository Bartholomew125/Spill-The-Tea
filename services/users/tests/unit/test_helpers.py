from flask import Flask
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

from app import User, get_credentials, _get_user
from tests.conftest import EMAIL, PASSWORD


def test_get_credentials(app: Flask):
    with app.test_request_context("/register", json={
        "email": EMAIL,
        "password": PASSWORD
    }):
        email, password = get_credentials()

    assert email == EMAIL
    assert password == PASSWORD


def test_get_user(db: SQLAlchemy):
    user = User()
    user.email = EMAIL
    user.password_hash = generate_password_hash(PASSWORD)
    user.display_name = "Distinguished Tea Enjoyer"
    user.biography = ""

    db.session.add(user)
    db.session.commit()

    actual_user = _get_user(EMAIL)

    assert actual_user is not None
    assert actual_user.email == user.email
    assert actual_user.password_hash == user.password_hash
    assert actual_user.display_name == user.display_name
    assert actual_user.biography == user.biography



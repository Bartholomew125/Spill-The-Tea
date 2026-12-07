# https://flask.palletsprojects.com/en/stable/testing/
# https://sqlite.org/inmemorydb.html
# Use DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest
import os
import shutil

from flask import Flask, session
from flask.testing import FlaskClient
from werkzeug.security import generate_password_hash

from app import User, app as APP, db
import pytest

EMAIL = "test@gmail.com"
PASSWORD = "123456789010"


@pytest.fixture
def app():
    APP.config.update({
        "TESTING": True
    })

    yield APP
    
    if os.path.exists("data"):
        shutil.rmtree("data")

@pytest.fixture
def client(app: Flask):
    return app.test_client()

@pytest.fixture
def runner(app: Flask):
    return app.test_cli_runner()

@pytest.fixture
def logged_in_client(client: FlaskClient):
    with client.session_transaction() as sess:
        sess["user_email"] = EMAIL 
    return client
        

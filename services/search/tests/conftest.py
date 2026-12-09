# https://flask.palletsprojects.com/en/stable/testing/
# https://sqlite.org/inmemorydb.html
# Use DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest
from flask import Flask
from flask.testing import FlaskClient
import requests_mock

from app import app as APP
import pytest

EMAIL = "test@gmail.com"
PASSWORD = "123456789010"

@pytest.fixture
def app():
    APP.config.update({
        "TESTING": True
    })

    yield APP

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
        
@pytest.fixture
def mock():
    with requests_mock.Mocker() as m:
        yield m

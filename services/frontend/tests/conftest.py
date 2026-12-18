# https://flask.palletsprojects.com/en/stable/testing/
# https://sqlite.org/inmemorydb.html
# Use DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest
from pathlib import Path

from flask import Flask
from flask.testing import FlaskClient
from requests_mock import Mocker

from app import app as APP
import pytest

EMAIL = "test@gmail.com"
PASSWORD = "123456789010"
TEST_IMAGES = Path(__file__).parent / "test_images"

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
def logged_in_client(client: FlaskClient, mock: Mocker):
    mock.get(f"http://users:5000/{EMAIL}", json={
        "email": EMAIL,
        "display_name": "Distinguished Tea Enjoyer",
        "biography": ""
    })
    with client.session_transaction() as sess:
        sess["user_email"] = EMAIL 
    return client
        
@pytest.fixture
def mock():
    with Mocker() as m:
        yield m

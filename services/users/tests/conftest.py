# https://flask.palletsprojects.com/en/stable/testing/
# https://sqlite.org/inmemorydb.html
# Use DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest
from flask import Flask
from requests_mock import Mocker

from app import app as APP, db as DB, limiter as LIMITER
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
def mock():
    with Mocker() as m:
        yield m

# When commiting to databases, it persists across multiple tests, since the
# connection isnt closed. With this fixture it creates the database before each
# test, and drops it again after.
@pytest.fixture(autouse=True)
def db(app: Flask):
    with app.app_context():
        DB.create_all()
        yield DB
        DB.session.remove()
        DB.drop_all()


@pytest.fixture()
def limiter():
    yield LIMITER

@pytest.fixture(autouse=True)
def no_rate_limit():
    LIMITER.enabled = False
    yield 
    LIMITER.enabled = True

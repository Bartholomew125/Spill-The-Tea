# https://flask-limiter.readthedocs.io/en/stable/
from flask.testing import FlaskClient
from werkzeug.test import TestResponse

from tests.conftest import EMAIL, PASSWORD

def _try_login_with_wrong_credentials(client: FlaskClient) -> TestResponse:
    return client.post("/login", json={
        "email": "wrong@email.com",
        "password": "wrong password"
    })


def test_login_rate_limit(client: FlaskClient):
    for _ in range(10):
        response = _try_login_with_wrong_credentials(client)
        assert response.status_code == 401

    response = _try_login_with_wrong_credentials(client)
    assert response.status_code == 429



from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL, PASSWORD


def test_logout_get(logged_in_client: FlaskClient):
    response = logged_in_client.get("/logout")

    assert response.status_code == 200
    assert b"Log out" in response.data


def test_login_post(logged_in_client: FlaskClient):
    response = logged_in_client.post("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert response.request.path == "/"
    assert response.history[0].request.path == "/logout"
    assert response.history[0].request.method == "POST"
    assert response.history[0].status_code == 302
    with logged_in_client.session_transaction() as session:
        assert session.get("user_email") is None

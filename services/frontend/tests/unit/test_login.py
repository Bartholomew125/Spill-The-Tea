from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL, PASSWORD


def test_login_get(client: FlaskClient):
    response = client.get("/login")

    assert response.status_code == 200
    assert b"Login" in response.data
    # 2 for input fields and 1 for remember be button and 1 for submit button
    assert str(response.data).count("input") == 2 + 2 


def test_login_post(client: FlaskClient, mock: Mocker):
    mock.put("http://users:5000", status_code=200)

    response = client.post("/login", data={
        "email": EMAIL,
        "password": PASSWORD,
    }, follow_redirects=True)

    assert response.status_code == 200
    assert response.request.path == "/"
    assert response.history[0].request.path == "/login"
    assert response.history[0].request.method == "POST"
    assert response.history[0].status_code == 302
    with client.session_transaction() as session:
        assert session.get("user_email") is not None
        assert session["user_email"] == EMAIL


def test_login_post_wrong_credentials(client: FlaskClient, mock: Mocker):
    mock.put("http://users:5000", status_code=404, json={
        "error": "Invalid credentials"
    })

    response = client.post("/login", data={
        "email": "wrong@email.com",
        "password": "wrongpassword",
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Invalid credentials' in response.data
    with client.session_transaction() as session:
        assert session.get("user_email") is None

from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL, PASSWORD


def test_delete_account_get(logged_in_client: FlaskClient):
    response = logged_in_client.get("/delete_account")

    assert response.status_code == 200
    assert b"Delete account" in response.data


def test_delete_account_post(logged_in_client: FlaskClient, mock: Mocker):
    mock.delete("http://users:5000", 
        status_code=200,
        json={
            "email": EMAIL,
            "password": PASSWORD
    })

    response = logged_in_client.post("/delete_account", 
        data={
            "password": PASSWORD,
            "confirm_deletion": True
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.request.path == "/login"
    assert response.history[0].request.path == "/delete_account"
    assert response.history[0].request.method == "POST"
    assert response.history[0].status_code == 302
    with logged_in_client.session_transaction() as session:
        assert session.get("user_email") is None

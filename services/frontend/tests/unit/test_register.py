from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL, PASSWORD


def test_register_get(client: FlaskClient):
    response = client.get("/register")

    assert response.status_code == 200
    assert b"Create Account" in response.data

def test_register_post_new_user(client: FlaskClient, mock: Mocker):
    mock.post("https://users/register", status_code=201)

    response = client.post("/register", data={
        "email": EMAIL,
        "password": PASSWORD,
    }, follow_redirects=True)

    assert response.status_code == 200
    assert response.request.path == "/login"
    assert response.history[0].request.path == "/register"
    assert response.history[0].request.method == "POST"
    assert response.history[0].status_code == 302

def test_register_post_existing_user(client: FlaskClient, mock: Mocker):
    mock.post(
        "https://users/register", 
        status_code=409,
        json={
            "error": "User Exists",
        }
    )

    response = client.post("/register", data={
        "email": EMAIL,
        "password": PASSWORD,
    })

    print(response)

    assert response.status_code == 200
    assert response.request.path == "/register"
    assert b"User Exists" in response.data

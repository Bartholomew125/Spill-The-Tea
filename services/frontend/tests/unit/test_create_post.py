from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL, TEST_IMAGES


def test_create_post_user_get(logged_in_client: FlaskClient):
    response = logged_in_client.get("/post")
    assert response.status_code == 200
    assert b'Create post' in response.data


def test_create_post_visitor_get(client: FlaskClient):
    response = client.get("/post", follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/login"
    assert response.history[0].status_code == 302
    assert b'Create post' not in response.data
    assert b'Login' in response.data


def test_create_post_user_post(logged_in_client: FlaskClient, mock: Mocker):
    mock.post("http://posts:5000/create", 
        status_code=201,
        json={
            "id": 1,
            "title": "title",
            "description": "description",
            "user_email": EMAIL
        }
    )

    mock.post("http://images:5000",
        status_code=201
    )

    with open(TEST_IMAGES / "test1.png", "rb") as data:
        response = logged_in_client.post("/post",
            data={
                "title": "title",
                "images": [(data, "test1.png")],
                "description": "description"
            }
        )

    assert response.status_code == 302 # Found (redirect)
    assert response.headers.get("Location") == "/post/1"

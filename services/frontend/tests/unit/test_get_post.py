from flask.testing import FlaskClient
import requests
from requests_mock import Mocker

from tests.conftest import EMAIL


def test_post_get(client: FlaskClient, mock: Mocker):
    mock.post("http://voting:5000",status_code=201)
    mock.get("http://posts:5000/1", status_code=200, json={
        "id": 1,
        "title": "title",
        "user_email": EMAIL,
        "description": "description"
    })
    mock.get(f"http://users:5000/{EMAIL}", status_code=200, json={
        "display_name": "Distinguished Tea Enjoyer",
    })
    mock.get("http://images:5000/post/1", status_code=200, json=[1,2])
    mock.get("http://voting:5000/post/1", status_code=200, json={
        "id": 1,
        "upvotes": 1
    })

    response = client.get("/post/1")
    assert response.status_code == 200

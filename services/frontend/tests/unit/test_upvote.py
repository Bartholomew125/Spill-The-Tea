from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL

def test_upvote_user(logged_in_client: FlaskClient, mock: Mocker):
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

    response = logged_in_client.post("/post/1/upvote",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.request.path == "/post/1"
    assert response.request.args.get("has_voted") == "1"
    assert response.history[0].status_code == 302
    assert response.history[0].request.path == "/post/1/upvote"
    assert b"\"upvote_number\">1<" in response.data

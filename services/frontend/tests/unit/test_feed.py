from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL


def test_feed_get(client: FlaskClient):
    response = client.get("/feed")
    assert response.status_code == 200
    assert b'Load more posts' in response.data


def test_feed_post_visitor(client: FlaskClient, mock: Mocker):
    # Arrange
    mock.get("http://feed:5000/null?page=0",
        status_code=200,
        json=[
            {
                "id": 1,
                "image_path": "unknown",
                "title": "Earl Grey",
                "creator": "Bob",
                "description": "Good and grey",
                "upvotes": 67
            }
        ]
    )
    mock.get("http://images:5000/post/1",
        status_code=200,
        json=[1]
    )
    # Act
    response = client.post("/feed")
    # Assert
    assert response.status_code == 200
    assert b'Earl Grey' in response.data
    assert b'Bob' in response.data
    assert b'Good and grey' in response.data
    assert b'67' in response.data


def test_feed_post_user(logged_in_client: FlaskClient, mock: Mocker):
    # Arrange
    mock.get(f"http://feed:5000/{EMAIL}?page=0",
        status_code=200,
        json=[
            {
                "id": 2,
                "image_path": "unknown",
                "title": "Oolong",
                "creator": "Alice",
                "description": "Tasty and long",
                "upvotes": 69
            }
        ]
    )
    mock.get("http://images:5000/post/2",
        status_code=200,
        json=[1]
    )
    # Act
    response = logged_in_client.post("/feed")
    # Assert
    assert response.status_code == 200
    assert b'Oolong' in response.data
    assert b'Alice' in response.data
    assert b'Tasty and long' in response.data
    assert b'69' in response.data

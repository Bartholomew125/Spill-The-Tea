from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL


def test_search_posts(client: FlaskClient, mock: Mocker):
    # Arrange
    like = "test"
    mock.get(f"http://posts:5000?like={like}", 
        status_code=200,
        json=[
            {
                "id": 1,
                "user_email": EMAIL,
                "title": "Earl Grey",
                "description": "Very good tea",
                "upvotes": 0,
                "downvotes": 1
            }
        ]
    )

    # Act
    response = client.get(f"/posts?like={like}")
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0].get("id") == 1
    assert response.json[0].get("user_email") == EMAIL
    assert response.json[0].get("title") == "Earl Grey"
    assert response.json[0].get("description") == "Very good tea"
    assert response.json[0].get("upvotes") == 0
    assert response.json[0].get("downvotes") == 1


def test_search_users(client: FlaskClient, mock: Mocker):
    # Arrange
    like = "test"
    mock.get(f"http://users:5000?like={like}", 
        status_code=200,
        json=[{"email": "test@test.com"}]
    )
    # Act
    response = client.get(f"/users?like={like}")
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"email": "test@test.com"}

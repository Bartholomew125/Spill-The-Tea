from flask.testing import FlaskClient
from requests_mock import Mocker


def test_search_posts(client: FlaskClient, mock: Mocker):
    # Arrange
    query = "test"
    mock.get(
        f"https://posts?query={query}", 
        status_code=200,
        json=[{"id": 1,}]
    )
    # Act
    response = client.get(f"/search/posts?query={query}")
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"id": 1}


def test_search_users(client: FlaskClient, mock: Mocker):
    # Arrange
    query = "test"
    mock.get(
        f"https://users?query={query}", 
        status_code=200,
        json=[{"email": "test@test.com"}]
    )
    # Act
    response = client.get(f"/search/users?query={query}")
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"email": "test@test.com"}

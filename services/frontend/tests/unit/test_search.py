from flask.testing import FlaskClient
from requests_mock import Mocker


def test_search_get(client: FlaskClient):
    response = client.get("/search")
    assert response.status_code == 200
    assert b"id=\"search_bar\"" in response.data


def test_search_post_users(client: FlaskClient, mock: Mocker):
    # Arrange
    query = "bob"
    mock.get(f"http://search:5000/users?query={query}",
        status_code=200,
        json=[
            {
                "display_name": "Bob",
                "biography": "I like trains"
            }
        ]
    )
    # Act
    response = client.post("/search", data={
        "search_bar": query,
        "type_select": "users"
    })
    # Assert
    assert response.status_code == 200
    assert b'Bob' in response.data
    assert b'I like trains' in response.data


def test_search_post_posts(client: FlaskClient, mock: Mocker):
    # Arrange
    query = "earl grey"
    mock.get(f"http://search:5000/posts?query={query}",
        status_code=200,
        json=[
            {
                "image_path": "unknown",
                "title": "Earl Grey",
                "description": "Good and grey"
            }
        ]
    )
    # Act
    response = client.post("/search", data={
        "search_bar": query,
        "type_select": "posts"
    })
    # Assert
    assert response.status_code == 200
    assert b'Earl Grey' in response.data
    assert b'Good and grey' in response.data

from flask.testing import FlaskClient
from requests_mock import Mocker

from tests.conftest import EMAIL


def test_search_get(client: FlaskClient):
    response = client.get("/search")
    assert response.status_code == 200
    assert b"id=\"search_bar\"" in response.data


def test_search_post_users(client: FlaskClient, mock: Mocker):
    # Arrange
    like = "bob"
    mock.get(f"http://search:5000/users?like={like}",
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
        "search_bar": like,
        "type_select": "users"
    })
    # Assert
    assert response.status_code == 200
    assert b'Bob' in response.data
    assert b'I like trains' in response.data


def test_search_post_posts(client: FlaskClient, mock: Mocker):
    # Arrange
    like = "earl grey"
    mock.get(f"http://search:5000/posts?like={like}",
        status_code=200,
        json=[
            {
                "id": 1,
                "user_email": EMAIL,
                "title": "Earl Grey",
                "description": "Good and grey",
                "upvotes": 0,
                "downvotes": 0
            }
        ]
    )

    mock.get(f"http://images:5000/post/1",
        status_code=200,
        json=[1,2]
    )

    # Act
    response = client.post("/search", data={
        "search_bar": like,
        "type_select": "posts"
    })
    # Assert
    assert response.status_code == 200
    assert b'Earl Grey' in response.data
    assert b'Good and grey' in response.data

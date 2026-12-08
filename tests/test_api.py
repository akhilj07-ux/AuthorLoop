
import pytest

from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    """Create an isolated API and database for each test."""

    database_path = tmp_path / "test_api.db"

    app = create_app(database_path)

    with TestClient(app) as test_client:
        yield test_client


def test_home_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "AuthorLoop"
    assert response.json()["status"] == "running"


def test_create_story(client):

    response = client.post(
        "/stories",
        json={
            "title": "The Hidden Letter",
            "genre": "Mystery",
            "setting": "Victorian London",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Story created successfully"
    assert data["story"]["title"] == "The Hidden Letter"
    assert data["story"]["id"] > 0


def test_create_and_retrieve_story(client):

    client.post(
        "/stories",
        json={
            "title": "The Hidden Letter",
            "genre": "Mystery",
            "setting": "Victorian London",
        },
    )

    response = client.get(
        "/stories/The Hidden Letter"
    )

    assert response.status_code == 200
    assert response.json()["title"] == "The Hidden Letter"
    assert response.json()["genre"] == "Mystery"
    assert response.json()["setting"] == "Victorian London"


def test_list_stories(client):

    client.post(
        "/stories",
        json={
            "title": "The Hidden Letter",
            "genre": "Mystery",
            "setting": "Victorian London",
        },
    )

    client.post(
        "/stories",
        json={
            "title": "Echoes of Tomorrow",
            "genre": "Science Fiction",
            "setting": "Futuristic City",
        },
    )

    response = client.get("/stories")

    assert response.status_code == 200

    stories = response.json()["stories"]

    assert len(stories) == 2
    assert stories[0]["title"] == "Echoes of Tomorrow"


def test_story_not_found(client):

    response = client.get("/stories/Unknown Story")

    assert response.status_code == 404
    assert response.json()["detail"] == "Story not found"


def test_duplicate_story(client):

    story = {
        "title": "The Hidden Letter",
        "genre": "Mystery",
        "setting": "Victorian London",
    }

    first_response = client.post(
        "/stories",
        json=story,
    )

    second_response = client.post(
        "/stories",
        json=story,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_blank_story_title(client):

    response = client.post(
        "/stories",
        json={
            "title": "   ",
            "genre": "Mystery",
            "setting": "Victorian London",
        },
    )

    assert response.status_code == 422


def test_story_survives_application_restart(tmp_path):

    database_path = tmp_path / "persistence_test.db"

    first_app = create_app(database_path)

    with TestClient(first_app) as first_client:

        response = first_client.post(
            "/stories",
            json={
                "title": "The Forgotten City",
                "genre": "Fantasy",
                "setting": "Ancient Underground City",
            },
        )

        assert response.status_code == 200

    # Create a completely new application instance
    second_app = create_app(database_path)

    with TestClient(second_app) as second_client:

        response = second_client.get(
            "/stories/The Forgotten City"
        )

        assert response.status_code == 200
        assert response.json()["title"] == "The Forgotten City"
        assert response.json()["genre"] == "Fantasy"

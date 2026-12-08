
import pytest

from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    """Create an isolated application for each test."""

    database_path = tmp_path / "test_character_api.db"

    app = create_app(database_path)

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_character():

    return {
        "name": "Alex Morgan",
        "occupation": "Private Investigator",
        "personality": "Observant and analytical",
        "background": "A former Scotland Yard detective",
        "motivation": "Uncover the truth",
        "secret": "He personally knew the victim",
    }


def create_sample_story(
    client,
    title="The Hidden Letter",
):
    """Helper function to create a test story."""

    response = client.post(
        "/stories",
        json={
            "title": title,
            "genre": "Mystery",
            "setting": "Victorian London",
        },
    )

    assert response.status_code == 200

    return response.json()["story"]["id"]


def test_create_character(client, sample_character):

    story_id = create_sample_story(client)

    response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Character created successfully"
    assert data["character"]["name"] == "Alex Morgan"
    assert data["character"]["story_id"] == story_id
    assert data["character"]["id"] > 0


def test_get_character(client, sample_character):

    story_id = create_sample_story(client)

    created = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    assert created.status_code == 200

    character_id = created.json()["character"]["id"]

    response = client.get(
        f"/stories/{story_id}/characters/{character_id}"
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Alex Morgan"
    assert response.json()["secret"] == sample_character["secret"]


def test_list_characters(client, sample_character):

    story_id = create_sample_story(client)

    first_response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    second_character = {
        **sample_character,
        "name": "Sarah Collins",
        "occupation": "Journalist",
    }

    second_response = client.post(
        f"/stories/{story_id}/characters",
        json=second_character,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    response = client.get(
        f"/stories/{story_id}/characters"
    )

    assert response.status_code == 200

    characters = response.json()["characters"]

    assert len(characters) == 2
    assert characters[0]["name"] == "Alex Morgan"
    assert characters[1]["name"] == "Sarah Collins"


def test_empty_character_list(client):

    story_id = create_sample_story(client)

    response = client.get(
        f"/stories/{story_id}/characters"
    )

    assert response.status_code == 200
    assert response.json()["characters"] == []


def test_duplicate_character(client, sample_character):

    story_id = create_sample_story(client)

    first_response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    second_response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_create_character_in_nonexistent_story(
    client,
    sample_character,
):

    response = client.post(
        "/stories/9999/characters",
        json=sample_character,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Story not found"


def test_character_not_found(client):

    story_id = create_sample_story(client)

    response = client.get(
        f"/stories/{story_id}/characters/9999"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Character not found"


def test_blank_character_name(client, sample_character):

    story_id = create_sample_story(client)

    sample_character["name"] = "   "

    response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    assert response.status_code == 422


def test_unexpected_character_field(
    client,
    sample_character,
):

    story_id = create_sample_story(client)

    sample_character["unexpected_field"] = "Invalid"

    response = client.post(
        f"/stories/{story_id}/characters",
        json=sample_character,
    )

    assert response.status_code == 422


def test_character_story_isolation(
    client,
    sample_character,
):

    first_story_id = create_sample_story(
        client,
        "The Hidden Letter",
    )

    second_story_id = create_sample_story(
        client,
        "Echoes of Tomorrow",
    )

    created = client.post(
        f"/stories/{first_story_id}/characters",
        json=sample_character,
    )

    assert created.status_code == 200

    character_id = created.json()["character"]["id"]

    response = client.get(
        f"/stories/{second_story_id}/characters"
    )

    assert response.status_code == 200
    assert response.json()["characters"] == []

    response = client.get(
        f"/stories/{second_story_id}/characters/{character_id}"
    )

    assert response.status_code == 404


def test_character_survives_application_restart(
    tmp_path,
    sample_character,
):

    database_path = tmp_path / "character_persistence.db"

    first_app = create_app(database_path)

    with TestClient(first_app) as first_client:

        story_id = create_sample_story(first_client)

        response = first_client.post(
            f"/stories/{story_id}/characters",
            json=sample_character,
        )

        assert response.status_code == 200

        character_id = response.json()["character"]["id"]

    second_app = create_app(database_path)

    with TestClient(second_app) as second_client:

        response = second_client.get(
            f"/stories/{story_id}/characters/{character_id}"
        )

        assert response.status_code == 200
        assert response.json()["name"] == "Alex Morgan"
        assert response.json()["secret"] == sample_character["secret"]

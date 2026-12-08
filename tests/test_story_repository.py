
import sqlite3
import pytest

from app.core.database                  import initialise_database
from app.repositories.story_repository  import StoryRepository


@pytest.fixture
def repository(tmp_path):
    database_path = tmp_path / "test_authorloop.db"

    initialise_database(database_path)

    return StoryRepository(database_path)


def test_create_story(repository):
    story = repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    assert story["id"] > 0
    assert story["title"] == "The Hidden Letter"
    assert story["genre"] == "Mystery"
    assert story["setting"] == "Victorian London"
    assert story["created_at"] is not None


def test_get_story(repository):
    repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    story = repository.get_story(
        "The Hidden Letter"
    )

    assert story is not None
    assert story["title"] == "The Hidden Letter"


def test_get_nonexistent_story(repository):
    story = repository.get_story(
        "Unknown Story"
    )

    assert story is None


def test_list_stories(repository):
    repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    repository.create_story(
        title="Echoes of Tomorrow",
        genre="Science Fiction",
        setting="Futuristic City",
    )

    stories = repository.list_stories()

    assert len(stories) == 2
    assert stories[0]["title"] == "Echoes of Tomorrow"


def test_duplicate_story_title(repository):
    repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.create_story(
            title="The Hidden Letter",
            genre="Fantasy",
            setting="Ancient Kingdom",
        )


def test_story_persistence(repository):
    repository.create_story(
        title="The Forgotten City",
        genre="Fantasy",
        setting="Ancient Underground City",
    )

    new_repository = StoryRepository(
        repository.database_path
    )

    story = new_repository.get_story(
        "The Forgotten City"
    )

    assert story is not None
    assert story["genre"] == "Fantasy"

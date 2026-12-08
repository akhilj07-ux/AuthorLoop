
import sqlite3

import pytest

from app.core.database          import initialise_database
from app.models.character       import Character
from app.repositories.story_repository import StoryRepository
from app.repositories.character_repository import CharacterRepository


@pytest.fixture
def repositories(tmp_path):

    database_path = tmp_path / "test_characters.db"

    initialise_database(database_path)

    return (
        StoryRepository(database_path),
        CharacterRepository(database_path),
    )


@pytest.fixture
def sample_character():

    return Character(
        name="Alex Morgan",
        occupation="Private Investigator",
        personality="Observant and analytical",
        background="A former Scotland Yard detective",
        motivation="Uncover the truth",
        secret="He personally knew the victim",
    )


def test_create_character(repositories, sample_character,):

    story_repository, character_repository = repositories

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    character = character_repository.create_character(
        story_id=story["id"],
        character=sample_character,
    )

    assert character["id"] > 0
    assert character["story_id"] == story["id"]
    assert character["name"] == "Alex Morgan"
    assert character["occupation"] == "Private Investigator"
    assert character["secret"] == "He personally knew the victim"


def test_get_character(repositories, sample_character,):

    story_repository, character_repository = repositories

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    created = character_repository.create_character(
        story["id"],
        sample_character,
    )

    retrieved = character_repository.get_character(
        story["id"],
        created["id"],
    )

    assert retrieved is not None
    assert retrieved["name"] == "Alex Morgan"


def test_list_characters(repositories,sample_character,):

    story_repository, character_repository = repositories

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    character_repository.create_character(
        story["id"],
        sample_character,
    )

    second_character = sample_character.model_copy(
        update={"name": "Sarah Collins"}
    )

    character_repository.create_character(
        story["id"],
        second_character,
    )

    characters = character_repository.list_characters(
        story["id"]
    )

    assert len(characters) == 2
    assert characters[0]["name"] == "Alex Morgan"
    assert characters[1]["name"] == "Sarah Collins"


def test_duplicate_character_name(repositories, sample_character,):

    story_repository, character_repository = repositories

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    character_repository.create_character(
        story["id"],
        sample_character,
    )

    with pytest.raises(sqlite3.IntegrityError):

        character_repository.create_character(
            story["id"],
            sample_character,
        )


def test_character_requires_existing_story(
    repositories,
    sample_character,
):

    _, character_repository = repositories

    with pytest.raises(sqlite3.IntegrityError):

        character_repository.create_character(
            story_id=9999,
            character=sample_character,
        )


def test_character_story_isolation(
    repositories,
    sample_character,
):

    story_repository, character_repository = repositories

    first_story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    second_story = story_repository.create_story(
        title="Echoes of Tomorrow",
        genre="Science Fiction",
        setting="Futuristic City",
    )

    first_character = character_repository.create_character(
        first_story["id"],
        sample_character,
    )

    character_repository.create_character(
        second_story["id"],
        sample_character,
    )

    assert len(
        character_repository.list_characters(
            first_story["id"]
        )
    ) == 1

    assert len(
        character_repository.list_characters(
            second_story["id"]
        )
    ) == 1

    assert character_repository.get_character(
        second_story["id"],
        first_character["id"],
    ) is None


def test_character_persistence(
    repositories,
    sample_character,
):

    story_repository, character_repository = repositories

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    created = character_repository.create_character(
        story["id"],
        sample_character,
    )

    new_repository = CharacterRepository(
        character_repository.database_path
    )

    retrieved = new_repository.get_character(
        story["id"],
        created["id"],
    )

    assert retrieved is not None
    assert retrieved["name"] == "Alex Morgan"
    assert retrieved["secret"] == "He personally knew the victim"

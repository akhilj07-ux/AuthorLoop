
import pytest

from pydantic import ValidationError

from app.models.narrative_context import (
    CharacterContext,
    NarrativeContext,
)


@pytest.fixture
def character_context():
    return CharacterContext(
        name="Alex Morgan",
        occupation="Private Investigator",
        personality="Observant and analytical",
        background="Former Scotland Yard detective",
        motivation="Uncover the truth",
    )


@pytest.fixture
def story_data():
    return {
        "story_id": 1,
        "title": "The Hidden Letter",
        "genre": "Mystery",
        "setting": "Victorian London",
        "author_instructions": (
            "Write a suspenseful mystery scene."
        ),
    }


def test_create_character_context(character_context):
    assert character_context.name == "Alex Morgan"

    assert character_context.occupation == (
        "Private Investigator"
    )


def test_character_context_excludes_secret(
    character_context,
):
    data = character_context.model_dump()

    assert "secret" not in data


def test_character_context_rejects_secret():
    with pytest.raises(ValidationError):
        CharacterContext(
            name="Alex Morgan",
            occupation="Private Investigator",
            personality="Observant",
            background="Former detective",
            motivation="Solve the mystery",
            secret="A hidden secret",
        )


def test_create_narrative_context(
    story_data,
    character_context,
):
    context = NarrativeContext(
        **story_data,
        characters=[character_context],
    )

    assert context.story_id == 1
    assert context.title == "The Hidden Letter"
    assert len(context.characters) == 1
    assert context.target_word_count == 200


def test_narrative_context_without_characters(
    story_data,
):
    context = NarrativeContext(**story_data)

    assert context.characters == []


def test_blank_author_instructions(story_data):
    story_data["author_instructions"] = "   "

    with pytest.raises(ValidationError):
        NarrativeContext(**story_data)


@pytest.mark.parametrize(
    "word_count",
    [0, 49, 1001],
)
def test_invalid_target_word_count(
    story_data,
    word_count,
):
    with pytest.raises(ValidationError):
        NarrativeContext(
            **story_data,
            target_word_count=word_count,
        )


def test_invalid_story_id(story_data):
    story_data["story_id"] = 0

    with pytest.raises(ValidationError):
        NarrativeContext(**story_data)


def test_author_instructions_are_trimmed(
    story_data,
):
    story_data["author_instructions"] = (
        "   Write a mystery scene.   "
    )

    context = NarrativeContext(**story_data)

    assert context.author_instructions == (
        "Write a mystery scene."
    )


def test_author_instructions_length_limit(
    story_data,
):
    story_data["author_instructions"] = "a" * 5001

    with pytest.raises(ValidationError):
        NarrativeContext(**story_data)

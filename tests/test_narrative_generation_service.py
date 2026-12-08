
from unittest.mock import Mock

import pytest

from pydantic import ValidationError

from app.core.database import initialise_database

from app.models.character import Character
from app.models.ai_response import AIResponse

from app.repositories.story_repository import (
    StoryRepository,
)

from app.repositories.character_repository import (
    CharacterRepository,
)

from app.services.gemini_service import GeminiService

from app.services.narrative_context_service import (
    NarrativeContextService,
    StoryNotFoundError,
)

from app.services.narrative_prompt_builder import (
    NarrativePromptBuilder,
)

from app.services.narrative_generation_service import (
    NarrativeGenerationService,
)


@pytest.fixture
def saved_story(tmp_path):

    database_path = tmp_path / "test_narrative.db"

    initialise_database(database_path)

    story_repository = StoryRepository(database_path)

    character_repository = CharacterRepository(
        database_path
    )

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    character_repository.create_character(
        story_id=story["id"],
        character=Character(
            name="Alex Morgan",
            occupation="Private Investigator",
            personality="Observant and analytical",
            background="Former Scotland Yard detective",
            motivation="Uncover the truth",
            secret="CONFIDENTIAL_TEST_SECRET",
        ),
    )

    return database_path, story["id"]


@pytest.fixture
def mock_ai_service():

    service = Mock(spec=GeminiService)

    service.generate.return_value = AIResponse(
        provider="gemini",
        model="gemini-test",
        content="Alex discovered a mysterious letter.",
        input_tokens=100,
        output_tokens=50,
        total_tokens=150,
        duration_seconds=1.0,
    )

    return service


def test_context_retrieves_saved_story(saved_story):

    database_path, story_id = saved_story

    service = NarrativeContextService(database_path)

    context = service.build_context(
        story_id=story_id,
        author_instructions="Write a mystery scene.",
    )

    assert context.title == "The Hidden Letter"
    assert context.genre == "Mystery"
    assert context.setting == "Victorian London"

    assert len(context.characters) == 1
    assert context.characters[0].name == "Alex Morgan"


def test_context_excludes_saved_secret(saved_story):

    database_path, story_id = saved_story

    service = NarrativeContextService(database_path)

    context = service.build_context(
        story_id=story_id,
        author_instructions="Write a scene.",
    )

    assert "secret" not in (
        context.characters[0].model_dump()
    )

    assert "CONFIDENTIAL_TEST_SECRET" not in (
        context.model_dump_json()
    )


def test_context_story_not_found(saved_story):

    database_path, _ = saved_story

    service = NarrativeContextService(database_path)

    with pytest.raises(StoryNotFoundError):
        service.build_context(
            story_id=99999,
            author_instructions="Write a scene.",
        )


def test_context_story_isolation(saved_story):

    database_path, story_id = saved_story

    repository = StoryRepository(database_path)

    other_story = repository.create_story(
        title="Echoes of Tomorrow",
        genre="Science Fiction",
        setting="Future Earth",
    )

    service = NarrativeContextService(database_path)

    context = service.build_context(
        story_id=other_story["id"],
        author_instructions="Write a scene.",
    )

    assert context.story_id != story_id
    assert context.characters == []


def test_prompt_contains_story_context(saved_story):

    database_path, story_id = saved_story

    service = NarrativeContextService(database_path)

    context = service.build_context(
        story_id=story_id,
        author_instructions="Discover a mysterious letter.",
        target_word_count=250,
    )

    builder = NarrativePromptBuilder()

    prompt = builder.build_prompt(context)

    assert "The Hidden Letter" in prompt
    assert "Victorian London" in prompt
    assert "Alex Morgan" in prompt
    assert "Observant and analytical" in prompt
    assert "Discover a mysterious letter." in prompt
    assert "250 words" in prompt


def test_prompt_excludes_secret(saved_story):

    database_path, story_id = saved_story

    service = NarrativeContextService(database_path)

    context = service.build_context(
        story_id=story_id,
        author_instructions="Write a scene.",
    )

    prompt = NarrativePromptBuilder().build_prompt(
        context
    )

    assert "CONFIDENTIAL_TEST_SECRET" not in prompt


def test_generate_scene(
    saved_story,
    mock_ai_service,
):

    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    result = service.generate_scene(
        story_id=story_id,
        author_instructions="Discover a letter.",
    )

    assert result.content == (
        "Alex discovered a mysterious letter."
    )

    mock_ai_service.generate.assert_called_once()

    prompt = (
        mock_ai_service.generate.call_args.args[0]
    )

    assert "Alex Morgan" in prompt
    assert "Discover a letter." in prompt
    assert "CONFIDENTIAL_TEST_SECRET" not in prompt


def test_missing_story_prevents_ai_call(
    saved_story,
    mock_ai_service,
):

    database_path, _ = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(StoryNotFoundError):
        service.generate_scene(
            story_id=99999,
            author_instructions="Write a scene.",
        )

    mock_ai_service.generate.assert_not_called()


def test_blank_instructions_prevent_ai_call(
    saved_story,
    mock_ai_service,
):

    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(ValidationError):
        service.generate_scene(
            story_id=story_id,
            author_instructions="   ",
        )

    mock_ai_service.generate.assert_not_called()


def test_invalid_word_count_prevents_ai_call(
    saved_story,
    mock_ai_service,
):

    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(ValidationError):
        service.generate_scene(
            story_id=story_id,
            author_instructions="Write a scene.",
            target_word_count=2000,
        )

    mock_ai_service.generate.assert_not_called()



def test_revise_scene(
    saved_story,
    mock_ai_service,
):
    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    result = service.revise_scene(
        story_id=story_id,
        original_content="Alex discovered a letter.",
        author_feedback="Increase the suspense.",
        target_word_count=250,
    )

    mock_ai_service.generate.assert_called_once()

    prompt = mock_ai_service.generate.call_args.args[0]

    assert "Alex discovered a letter." in prompt
    assert "Increase the suspense." in prompt
    assert "The Hidden Letter" in prompt
    assert "250 words" in prompt
    assert "CONFIDENTIAL_TEST_SECRET" not in prompt

    assert isinstance(result, AIResponse)


def test_revision_rejects_empty_narrative(
    saved_story,
    mock_ai_service,
):
    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(ValueError):
        service.revise_scene(
            story_id=story_id,
            original_content="   ",
            author_feedback="Improve the dialogue.",
        )

    mock_ai_service.generate.assert_not_called()


def test_revision_rejects_empty_feedback(
    saved_story,
    mock_ai_service,
):
    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(ValueError):
        service.revise_scene(
            story_id=story_id,
            original_content="Alex discovered a letter.",
            author_feedback="   ",
        )

    mock_ai_service.generate.assert_not_called()


def test_revision_requires_existing_story(
    saved_story,
    mock_ai_service,
):
    database_path, _ = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(StoryNotFoundError):
        service.revise_scene(
            story_id=99999,
            original_content="Alex discovered a letter.",
            author_feedback="Improve the ending.",
        )

    mock_ai_service.generate.assert_not_called()


def test_revision_rejects_invalid_word_count(
    saved_story,
    mock_ai_service,
):
    database_path, story_id = saved_story

    service = NarrativeGenerationService(
        database_path=database_path,
        ai_service=mock_ai_service,
    )

    with pytest.raises(ValidationError):
        service.revise_scene(
            story_id=story_id,
            original_content="Alex discovered a letter.",
            author_feedback="Improve the ending.",
            target_word_count=2000,
        )

    mock_ai_service.generate.assert_not_called()


from app.repositories.scene_repository import SceneRepository


def test_approved_history_order(saved_story):
    path, story_id = saved_story
    repo = SceneRepository(path)
    for n in range(1, 4):
        repo.create_scene(story_id, f"Scene {n}", f"Event {n}")
    context = NarrativeContextService(path).build_context(story_id, "Continue")
    assert [s.scene_number for s in context.approved_scenes] == [1, 2, 3]
    assert context.omitted_scene_count == 0


def test_empty_history(saved_story):
    path, story_id = saved_story
    context = NarrativeContextService(path).build_context(story_id, "Begin")
    assert context.approved_scenes == []
    assert context.omitted_scene_count == 0


def test_history_story_isolation(saved_story):
    path, story_id = saved_story
    other = StoryRepository(path).create_story("Other", "Fantasy", "Elsewhere")
    SceneRepository(path).create_scene(other["id"], "Other scene", "OTHER_STORY_MARKER")
    context = NarrativeContextService(path).build_context(story_id, "Continue")
    assert context.approved_scenes == []
    assert "OTHER_STORY_MARKER" not in NarrativePromptBuilder().build_prompt(context)


def test_history_scene_limit(saved_story):
    path, story_id = saved_story
    repo = SceneRepository(path)
    for n in range(1, 13):
        repo.create_scene(story_id, f"Scene {n}", f"Event {n}")
    context = NarrativeContextService(path).build_context(story_id, "Continue")
    assert [s.scene_number for s in context.approved_scenes] == list(range(3, 13))
    assert context.omitted_scene_count == 2


def test_history_character_budget(saved_story):
    path, story_id = saved_story
    repo = SceneRepository(path)
    for n in range(1, 4):
        repo.create_scene(story_id, f"Scene {n}", "x" * 12000)
    context = NarrativeContextService(path).build_context(story_id, "Continue")
    assert [s.scene_number for s in context.approved_scenes] == [2, 3]
    assert sum(len(s.content) for s in context.approved_scenes) <= 30000
    assert context.omitted_scene_count == 1


@pytest.mark.parametrize("revision", [False, True])
def test_ai_receives_approved_history(saved_story, mock_ai_service, revision):
    path, story_id = saved_story
    SceneRepository(path).create_scene(story_id, "Locked chamber", "The iron door was locked from outside.")
    service = NarrativeGenerationService(path, mock_ai_service)
    if revision:
        service.revise_scene(story_id, "Sarah examined the door.", "Increase suspense")
    else:
        service.generate_scene(story_id, "Continue")
    prompt = mock_ai_service.generate.call_args.args[0]
    assert "The iron door was locked from outside." in prompt
    assert "APPROVED NARRATIVE HISTORY" in prompt
    assert "CONFIDENTIAL_TEST_SECRET" not in prompt


from app.repositories.branch_repository import BranchRepository
from app.services.narrative_context_service import BranchNotFoundError


@pytest.fixture
def branched_story(saved_story):
    path, story_id = saved_story
    scenes = SceneRepository(path)
    branches = BranchRepository(path)
    scenes.create_scene(story_id, "Opening", "SHARED_HISTORY_MARKER")
    escape = branches.create_branch(story_id, "Escape", 1)["id"]
    investigation = branches.create_branch(story_id, "Investigation", 1)["id"]
    branches.create_scene(story_id, escape, "Passage", "ESCAPE_HISTORY_MARKER")
    branches.create_scene(story_id, investigation, "Letters", "INVESTIGATION_HISTORY_MARKER")
    scenes.create_scene(story_id, "Main continuation", "MAIN_HISTORY_MARKER")
    return path, story_id, escape, investigation


@pytest.mark.parametrize("revision", [False, True])
@pytest.mark.parametrize("selected", ["main", "escape", "investigation"])
def test_ai_selected_branch_history(branched_story, mock_ai_service, revision, selected):
    path, story_id, escape, investigation = branched_story
    branch_id = {"main": None, "escape": escape, "investigation": investigation}[selected]
    service = NarrativeGenerationService(path, mock_ai_service)
    if revision:
        result = service.revise_scene(story_id, "A draft scene.", "Improve suspense", branch_id=branch_id)
    else:
        result = service.generate_scene(story_id, "Continue", branch_id=branch_id)
    assert isinstance(result, AIResponse)
    mock_ai_service.generate.assert_called_once()
    prompt = mock_ai_service.generate.call_args.args[0]
    assert "SHARED_HISTORY_MARKER" in prompt
    for name in ("main", "escape", "investigation"):
        assert (f"{name.upper()}_HISTORY_MARKER" in prompt) == (name == selected)
    assert "CONFIDENTIAL_TEST_SECRET" not in prompt
    if revision:
        assert "A draft scene." in prompt
        assert "Improve suspense" in prompt


@pytest.mark.parametrize("revision", [False, True])
@pytest.mark.parametrize("invalid_kind", ["missing", "cross_story"])
def test_invalid_branch_prevents_ai_call(branched_story, mock_ai_service, revision, invalid_kind):
    path, story_id, escape, _ = branched_story
    if invalid_kind == "cross_story":
        story_id = StoryRepository(path).create_story("Other", "Fantasy", "Forest")["id"]
        branch_id = escape
    else:
        branch_id = 99999
    service = NarrativeGenerationService(path, mock_ai_service)
    with pytest.raises(BranchNotFoundError):
        if revision:
            service.revise_scene(story_id, "A draft scene.", "Improve suspense", branch_id=branch_id)
        else:
            service.generate_scene(story_id, "Continue", branch_id=branch_id)
    mock_ai_service.generate.assert_not_called()

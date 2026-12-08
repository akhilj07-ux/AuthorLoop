
import pytest

from app.core.database import initialise_database

from app.repositories.story_repository import (
    StoryRepository,
)

from app.repositories.scene_repository import (
    SceneRepository,
)


@pytest.fixture
def repositories(tmp_path):

    database_path = tmp_path / "test_scenes.db"

    initialise_database(database_path)

    story_repository = StoryRepository(database_path)
    scene_repository = SceneRepository(database_path)

    story = story_repository.create_story(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    return story_repository, scene_repository, story


def test_create_scene(repositories):

    _, scene_repository, story = repositories

    scene = scene_repository.create_scene(
        story_id=story["id"],
        title="The Midnight Letter",
        content="Alex discovered a mysterious envelope.",
        version=2,
    )

    assert scene["story_id"] == story["id"]
    assert scene["scene_number"] == 1
    assert scene["title"] == "The Midnight Letter"
    assert scene["version"] == 2
    assert scene["created_at"] is not None


def test_automatic_scene_numbering(repositories):

    _, scene_repository, story = repositories

    for number in range(1, 4):

        scene = scene_repository.create_scene(
            story_id=story["id"],
            title=f"Scene {number}",
            content=f"Narrative for scene {number}.",
        )

        assert scene["scene_number"] == number


def test_list_scenes_in_order(repositories):

    _, scene_repository, story = repositories

    for number in range(1, 4):

        scene_repository.create_scene(
            story_id=story["id"],
            title=f"Scene {number}",
            content=f"Narrative {number}.",
        )

    scenes = scene_repository.list_scenes(
        story["id"]
    )

    assert len(scenes) == 3

    assert [
        scene["scene_number"]
        for scene in scenes
    ] == [1, 2, 3]


def test_get_scene(repositories):

    _, scene_repository, story = repositories

    created_scene = scene_repository.create_scene(
        story_id=story["id"],
        title="The Midnight Letter",
        content="Alex discovered a letter.",
    )

    retrieved_scene = scene_repository.get_scene(
        story_id=story["id"],
        scene_id=created_scene["id"],
    )

    assert retrieved_scene == created_scene


def test_story_isolation(repositories):

    story_repository, scene_repository, story = repositories

    second_story = story_repository.create_story(
        title="Echoes of Tomorrow",
        genre="Science Fiction",
        setting="A futuristic city",
    )

    first_scene = scene_repository.create_scene(
        story_id=story["id"],
        title="The Letter",
        content="Alex discovered a letter.",
    )

    second_scene = scene_repository.create_scene(
        story_id=second_story["id"],
        title="The Awakening",
        content="The city awakened.",
    )

    assert first_scene["scene_number"] == 1
    assert second_scene["scene_number"] == 1

    assert len(
        scene_repository.list_scenes(story["id"])
    ) == 1

    assert scene_repository.get_scene(
        story_id=second_story["id"],
        scene_id=first_scene["id"],
    ) is None


def test_invalid_story_rejected(repositories):

    _, scene_repository, _ = repositories

    with pytest.raises(ValueError):

        scene_repository.create_scene(
            story_id=99999,
            title="Invalid scene",
            content="This should not be saved.",
        )


def test_empty_title_rejected(repositories):

    _, scene_repository, story = repositories

    with pytest.raises(ValueError):

        scene_repository.create_scene(
            story_id=story["id"],
            title="   ",
            content="A valid narrative.",
        )


def test_empty_content_rejected(repositories):

    _, scene_repository, story = repositories

    with pytest.raises(ValueError):

        scene_repository.create_scene(
            story_id=story["id"],
            title="A valid title",
            content="   ",
        )


def test_invalid_version_rejected(repositories):

    _, scene_repository, story = repositories

    with pytest.raises(ValueError):

        scene_repository.create_scene(
            story_id=story["id"],
            title="The Letter",
            content="A valid narrative.",
            version=0,
        )


def test_scene_persistence(repositories):

    _, scene_repository, story = repositories

    created_scene = scene_repository.create_scene(
        story_id=story["id"],
        title="The Midnight Letter",
        content="Alex discovered a letter.",
    )

    new_repository = SceneRepository(
        scene_repository.database_path
    )

    retrieved_scene = new_repository.get_scene(
        story_id=story["id"],
        scene_id=created_scene["id"],
    )

    assert retrieved_scene == created_scene

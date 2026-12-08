
from pathlib import Path

from app.core.database import DATABASE_PATH

from app.repositories.story_repository import (
    StoryRepository,
)

from app.repositories.character_repository import (
    CharacterRepository,
)

from app.repositories.scene_repository import SceneRepository
from app.repositories.branch_repository import BranchRepository

from app.models.narrative_context import (
    SceneContext,
    CharacterContext,
    NarrativeContext,
)


MAX_HISTORY_SCENES = 10
MAX_HISTORY_CHARACTERS = 30000


class StoryNotFoundError(Exception):
    """Raised when a requested story does not exist."""

    pass


class BranchNotFoundError(ValueError):
    """Raised when a branch is not part of the requested story."""


class NarrativeContextService:
    """Build narrative context from saved story data."""

    def __init__(
        self,
        database_path: Path = DATABASE_PATH,
    ):
        self.story_repository = StoryRepository(
            database_path
        )

        self.character_repository = CharacterRepository(
            database_path
        )

        self.scene_repository = SceneRepository(database_path)
        self.branch_repository = BranchRepository(database_path)

    def build_context(
        self,
        story_id: int,
        author_instructions: str,
        target_word_count: int = 200,
        branch_id: int | None = None,
    ) -> NarrativeContext:
        """Retrieve and prepare story context."""

        if story_id <= 0:
            raise ValueError(
                "Story ID must be greater than zero."
            )

        story = self.story_repository.get_story_by_id(
            story_id
        )

        if story is None:
            raise StoryNotFoundError(
                f"Story with ID {story_id} was not found."
            )

        saved_characters = (
            self.character_repository.list_characters(
                story_id
            )
        )

        characters = [
            CharacterContext(
                name=character["name"],
                occupation=character["occupation"],
                personality=character["personality"],
                background=character["background"],
                motivation=character["motivation"],
            )
            for character in saved_characters
        ]

        if branch_id is None:
            saved_scenes = self.scene_repository.list_scenes(story_id)
        else:
            if branch_id <= 0 or self.branch_repository.get_branch(story_id, branch_id) is None:
                raise BranchNotFoundError(f"Branch {branch_id} was not found in story {story_id}.")
            saved_scenes = self.branch_repository.list_scenes(story_id, branch_id)
        approved_scenes = []
        remaining = MAX_HISTORY_CHARACTERS

        # Select a contiguous suffix of complete scenes, newest first.
        for scene in reversed(saved_scenes[-MAX_HISTORY_SCENES:]):
            if len(scene["content"]) > remaining:
                break
            approved_scenes.append(SceneContext(
                scene_number=scene["scene_number"],
                title=scene["title"],
                content=scene["content"],
            ))
            remaining -= len(scene["content"])

        approved_scenes.reverse()

        return NarrativeContext(
            story_id=story["id"],
            branch_id=branch_id,
            title=story["title"],
            genre=story["genre"],
            setting=story["setting"],
            characters=characters,
            approved_scenes=approved_scenes,
            omitted_scene_count=len(saved_scenes) - len(approved_scenes),
            author_instructions=author_instructions,
            target_word_count=target_word_count,
        )

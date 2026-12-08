
import sqlite3

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict

from app.core.database import (
    DATABASE_PATH,
    initialise_database,
)

from app.models.story_world import StoryWorld
from app.models.character import Character

from app.repositories.story_repository import StoryRepository
from app.repositories.character_repository import CharacterRepository


from app.models.ai_response import AIResponse
from app.models.consistency_report import ConsistencyReport
from app.services.ai_consistency_service import (
    AIConsistencyService,
    ConsistencyAssessmentError,
)

from app.services.narrative_generation_service import (
    NarrativeGenerationService,
)

from app.services.narrative_context_service import (
    StoryNotFoundError,
    BranchNotFoundError,
    NarrativeContextService,
    MAX_HISTORY_SCENES,
    MAX_HISTORY_CHARACTERS,
)

from app.core.ai_exceptions import (
    AIServiceError,
    AIUnavailableError,
    AIRateLimitError,
    AITimeoutError,
)

from app.repositories.scene_repository import SceneRepository
from app.repositories.branch_repository import BranchRepository

# Story request model
class StoryCreateRequest(BaseModel):
    title: str
    genre: str
    setting: str


# Character request model
class CharacterCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(min_length=1)
    occupation: str = Field(min_length=1)
    personality: str = Field(min_length=1)
    background: str = Field(min_length=1)
    motivation: str = Field(min_length=1)
    secret: str = Field(min_length=1)

class SceneGenerationRequest(BaseModel):
    branch_id: int | None = Field(default=None, gt=0)


    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    author_instructions: str = Field(
        min_length=1,
        max_length=5000,
    )

    target_word_count: int = Field(
        default=200,
        ge=50,
        le=1000,
    )



class SceneRevisionRequest(BaseModel):
    branch_id: int | None = Field(default=None, gt=0)


    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    original_content: str = Field(
        min_length=1,
        max_length=20000,
    )

    author_feedback: str = Field(
        min_length=1,
        max_length=5000,
    )

    target_word_count: int = Field(
        default=200,
        ge=50,
        le=1000,
    )



class SceneCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    title: str = Field(
        min_length=1,
        max_length=300,
    )

    content: str = Field(
        min_length=1,
        max_length=20000,
    )

    version: int = Field(
        default=1,
        ge=1,
    )








class SceneAssessmentRequest(BaseModel):
    branch_id: int | None = Field(default=None, gt=0)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    narrative: str = Field(min_length=1, max_length=20000)
    author_instructions: str = Field(
        default="Assess consistency with established story context.",
        min_length=1,
        max_length=5000,
    )


class BranchCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=1, max_length=200)
    fork_scene_number: int = Field(ge=0)
    parent_branch_id: int | None = Field(default=None, gt=0)


def create_app(
    database_path: Path = DATABASE_PATH,
) -> FastAPI:
    """Create and configure the AuthorLoop API."""

    repository = StoryRepository(database_path)

    character_repository = CharacterRepository(
        database_path
    )
    scene_repository = SceneRepository(database_path)
    branch_repository = BranchRepository(database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialise_database(database_path)
        yield

    app = FastAPI(
        title="AuthorLoop API",
        description="Human-guided AI storytelling platform",
        version="0.4.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    # Home endpoint
    @app.get("/")
    def home():

        return {
            "application": "AuthorLoop",
            "message": "Welcome to AuthorLoop!",
            "status": "running",
        }

    # Create a story
    @app.post("/stories")
    def create_story(request: StoryCreateRequest):

        title = request.title.strip()
        genre = request.genre.strip()
        setting = request.setting.strip()

        if not title or not genre or not setting:

            raise HTTPException(
                status_code=422,
                detail="All story fields are required.",
            )

        world = StoryWorld(
            title=title,
            genre=genre,
            setting=setting,
        )

        try:

            story = repository.create_story(
                title=world.title,
                genre=world.genre,
                setting=world.setting,
            )

        except sqlite3.IntegrityError as error:

            if (
                error.sqlite_errorcode
                == sqlite3.SQLITE_CONSTRAINT_UNIQUE
            ):

                raise HTTPException(
                    status_code=409,
                    detail="A story with this title already exists.",
                ) from error

            raise

        return {
            "message": "Story created successfully",
            "story": story,
        }

    # Retrieve a story
    @app.get("/stories/{story_title}")
    def get_story(story_title: str):

        story = repository.get_story(story_title)

        if story is None:

            raise HTTPException(
                status_code=404,
                detail="Story not found",
            )

        return story

    # List stories
    @app.get("/stories")
    def list_stories():

        return {
            "stories": repository.list_stories()
        }

    # Verify that a story exists
    def require_story(story_id: int):

        story = repository.get_story_by_id(story_id)

        if story is None:

            raise HTTPException(
                status_code=404,
                detail="Story not found",
            )

        return story

    # Create a character
    @app.post("/stories/{story_id}/characters")
    def create_character(
        story_id: int,
        request: CharacterCreateRequest,
    ):

        require_story(story_id)

        character = Character(
            **request.model_dump()
        )

        try:

            created_character = (
                character_repository.create_character(
                    story_id=story_id,
                    character=character,
                )
            )

        except sqlite3.IntegrityError as error:

            if (
                error.sqlite_errorcode
                == sqlite3.SQLITE_CONSTRAINT_UNIQUE
            ):

                raise HTTPException(
                    status_code=409,
                    detail=(
                        "A character with this name "
                        "already exists in this story."
                    ),
                ) from error

            if (
                error.sqlite_errorcode
                == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY
            ):

                raise HTTPException(
                    status_code=404,
                    detail="Story not found",
                ) from error

            raise

        return {
            "message": "Character created successfully",
            "character": created_character,
        }

    # List characters within a story
    @app.get("/stories/{story_id}/characters")
    def list_characters(story_id: int):

        require_story(story_id)

        return {
            "characters": (
                character_repository.list_characters(
                    story_id
                )
            )
        }

    # Retrieve a specific character
    @app.get(
        "/stories/{story_id}/characters/{character_id}"
    )
    def get_character(
        story_id: int,
        character_id: int,
    ):

        require_story(story_id)

        character = (
            character_repository.get_character(
                story_id=story_id,
                character_id=character_id,
            )
        )

        if character is None:

            raise HTTPException(
                status_code=404,
                detail="Character not found",
            )

        return character


    @app.post(
        "/stories/{story_id}/generate",
        response_model=AIResponse,
    )
    def generate_scene(
        story_id: int,
        request: SceneGenerationRequest,
    ):

        require_story(story_id)
        if request.branch_id is not None:
            require_branch(story_id, request.branch_id)

        try:

            service = NarrativeGenerationService(
                database_path=database_path
            )

            return service.generate_scene(
                story_id=story_id,
                branch_id=request.branch_id,
                author_instructions=(
                    request.author_instructions
                ),
                target_word_count=(
                    request.target_word_count
                ),
            )

        except (StoryNotFoundError, BranchNotFoundError) as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

        except AIRateLimitError as error:
            raise HTTPException(
                status_code=429,
                detail=str(error),
            ) from error

        except AIUnavailableError as error:
            raise HTTPException(
                status_code=503,
                detail=str(error),
            ) from error

        except AITimeoutError as error:
            raise HTTPException(
                status_code=504,
                detail=str(error),
            ) from error

        except AIServiceError as error:
            raise HTTPException(
                status_code=502,
                detail=str(error),
            ) from error

        except ValueError as error:
            raise HTTPException(
                status_code=500,
                detail="AI configuration or story data is invalid.",
            ) from error


    @app.post(
        "/stories/{story_id}/revise",
        response_model=AIResponse,
    )
    def revise_scene(
        story_id: int,
        request: SceneRevisionRequest,
    ):

        require_story(story_id)
        if request.branch_id is not None:
            require_branch(story_id, request.branch_id)

        try:
            service = NarrativeGenerationService(
                database_path=database_path
            )

            return service.revise_scene(
                story_id=story_id,
                branch_id=request.branch_id,
                original_content=request.original_content,
                author_feedback=request.author_feedback,
                target_word_count=request.target_word_count,
            )

        except (StoryNotFoundError, BranchNotFoundError) as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

        except AIRateLimitError as error:
            raise HTTPException(
                status_code=429,
                detail=str(error),
            ) from error

        except AIUnavailableError as error:
            raise HTTPException(
                status_code=503,
                detail=str(error),
            ) from error

        except AITimeoutError as error:
            raise HTTPException(
                status_code=504,
                detail=str(error),
            ) from error

        except AIServiceError as error:
            raise HTTPException(
                status_code=502,
                detail=str(error),
            ) from error

        except ValueError as error:
            raise HTTPException(
                status_code=500,
                detail="AI configuration or story data is invalid.",
            ) from error



    @app.post(
        "/stories/{story_id}/assess",
        response_model=ConsistencyReport,
    )
    def assess_scene(story_id: int, request: SceneAssessmentRequest):
        require_story(story_id)
        if request.branch_id is not None:
            require_branch(story_id, request.branch_id)

        try:
            context = NarrativeContextService(database_path).build_context(
                story_id=story_id,
                branch_id=request.branch_id,
                author_instructions=request.author_instructions,
            )
            return AIConsistencyService().assess_narrative(
                context=context,
                narrative=request.narrative,
            )

        except (StoryNotFoundError, BranchNotFoundError) as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

        except AIRateLimitError as error:
            raise HTTPException(
                status_code=429,
                detail=str(error),
            ) from error

        except AIUnavailableError as error:
            raise HTTPException(
                status_code=503,
                detail=str(error),
            ) from error

        except AITimeoutError as error:
            raise HTTPException(
                status_code=504,
                detail=str(error),
            ) from error

        except ConsistencyAssessmentError as error:
            raise HTTPException(
                status_code=502,
                detail="The AI returned an invalid consistency assessment. Please retry.",
            ) from error

        except AIServiceError as error:
            raise HTTPException(
                status_code=502,
                detail=str(error),
            ) from error

        except ValueError as error:
            raise HTTPException(
                status_code=500,
                detail="AI configuration or story data is invalid.",
            ) from error


    # ==========================================
    # NARRATIVE SCENE ENDPOINTS
    # ==========================================

    @app.post(
        "/stories/{story_id}/scenes",
        status_code=201,
    )
    def create_scene(
        story_id: int,
        request: SceneCreateRequest,
    ):

        require_story(story_id)

        try:

            return scene_repository.create_scene(
                story_id=story_id,
                title=request.title,
                content=request.content,
                version=request.version,
            )

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error),
            ) from error


    @app.get("/stories/{story_id}/scenes")
    def list_scenes(story_id: int):

        require_story(story_id)

        return scene_repository.list_scenes(
            story_id=story_id,
        )


    @app.get(
        "/stories/{story_id}/scenes/{scene_id}"
    )
    def get_scene(
        story_id: int,
        scene_id: int,
    ):

        require_story(story_id)

        scene = scene_repository.get_scene(
            story_id=story_id,
            scene_id=scene_id,
        )

        if scene is None:

            raise HTTPException(
                status_code=404,
                detail="Scene not found.",
            )

        return scene



    @app.get("/stories/{story_id}/memory")
    def get_narrative_memory(
        story_id: int, branch_id: int | None = Query(default=None, gt=0)
    ):
        require_story(story_id)
        try:
            context = NarrativeContextService(database_path).build_context(
                story_id=story_id,
                author_instructions="Preview narrative memory.",
                branch_id=branch_id,
            )
        except (StoryNotFoundError, BranchNotFoundError) as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

        scenes = context.approved_scenes
        return {
            "story_id": story_id,
            "branch_id": context.branch_id,
            "character_count": len(context.characters),
            "total_scenes": len(scenes) + context.omitted_scene_count,
            "included_scenes": [
                {"scene_number": scene.scene_number, "title": scene.title}
                for scene in scenes
            ],
            "omitted_scene_count": context.omitted_scene_count,
            "content_characters": sum(len(scene.content) for scene in scenes),
            "max_scenes": MAX_HISTORY_SCENES,
            "max_content_characters": MAX_HISTORY_CHARACTERS,
        }

    # Alternative narrative paths
    def require_branch(story_id: int, branch_id: int):
        require_story(story_id)
        branch = branch_repository.get_branch(story_id, branch_id)
        if branch is None:
            raise HTTPException(status_code=404, detail="Branch not found.")
        return branch

    @app.post("/stories/{story_id}/branches", status_code=201)
    def create_branch(story_id: int, request: BranchCreateRequest):
        require_story(story_id)
        if request.parent_branch_id is not None:
            require_branch(story_id, request.parent_branch_id)
        try:
            return branch_repository.create_branch(
                story_id=story_id, **request.model_dump()
            )
        except ValueError as error:
            status = 409 if str(error) == "Branch name already exists." else 400
            raise HTTPException(status_code=status, detail=str(error)) from error
        except sqlite3.IntegrityError as error:
            raise HTTPException(status_code=409, detail="Branch conflicts with stored data.") from error

    @app.get("/stories/{story_id}/branches")
    def list_branches(story_id: int):
        require_story(story_id)
        return {"branches": branch_repository.list_branches(story_id)}

    @app.get("/stories/{story_id}/branches/{branch_id}")
    def get_branch(story_id: int, branch_id: int):
        return require_branch(story_id, branch_id)

    @app.get("/stories/{story_id}/branches/{branch_id}/scenes")
    def list_branch_scenes(story_id: int, branch_id: int):
        require_branch(story_id, branch_id)
        try:
            return branch_repository.list_scenes(story_id, branch_id)
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error

    @app.post("/stories/{story_id}/branches/{branch_id}/scenes", status_code=201)
    def create_branch_scene(story_id: int, branch_id: int, request: SceneCreateRequest):
        require_branch(story_id, branch_id)
        try:
            return branch_repository.create_scene(
                story_id=story_id, branch_id=branch_id, **request.model_dump()
            )
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        except sqlite3.IntegrityError as error:
            raise HTTPException(status_code=409, detail="Scene conflicts with stored data.") from error

    return app



# Create the main application
app = create_app()

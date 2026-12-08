
from pydantic import BaseModel, Field, ConfigDict


class CharacterContext(BaseModel):
    """Character information used for AI generation."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(min_length=1)
    occupation: str = Field(min_length=1)
    personality: str = Field(min_length=1)
    background: str = Field(min_length=1)
    motivation: str = Field(min_length=1)


class SceneContext(BaseModel):
    """Previously approved narrative used as reference data."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    scene_number: int = Field(gt=0)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class NarrativeContext(BaseModel):
    """Story information and creative instructions."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    story_id: int = Field(gt=0)
    branch_id: int | None = Field(default=None, gt=0)

    title: str = Field(min_length=1)
    genre: str = Field(min_length=1)
    setting: str = Field(min_length=1)

    characters: list[CharacterContext] = Field(
        default_factory=list
    )

    approved_scenes: list[SceneContext] = Field(default_factory=list)
    omitted_scene_count: int = Field(default=0, ge=0)

    author_instructions: str = Field(
        min_length=1,
        max_length=5000,
    )

    target_word_count: int = Field(
        default=200,
        ge=50,
        le=1000,
    )

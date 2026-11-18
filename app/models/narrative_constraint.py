from pydantic import BaseModel, Field

class NarrativeConstraint(BaseModel):
    character_name : str = Field(min_length=1)
    fact : str = Field(min_length=1)
    earliest_chapter : int = Field(ge=1)
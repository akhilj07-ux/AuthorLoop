from pydantic import BaseModel, Field
from app.models.knowledge_transfer import KnowledgeTransfer

class NarrativeEvent(BaseModel):
    event_id : int
    chapter : int = Field(ge=1)
    description : str = Field(min_length=1)
    participants : list[str] = Field(default_factory=list)
    revealed_facts : list[str] = Field(default_factory=list)
    knowledge_transfers: list[KnowledgeTransfer] = Field(default_factory=list)
    
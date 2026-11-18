from pydantic import BaseModel, Field

class KnowledgeTransfer(BaseModel):
    source : str = Field(min_length=1)
    recipient : str = Field(min_length=1)
    fact : str = Field(min_length=1)
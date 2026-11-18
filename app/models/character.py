from pydantic import BaseModel, Field


class Character(BaseModel):
    name:str = Field(min_length=1)
    occupation:str = Field(min_length=1)
    personality:str = Field(min_length=1)
    background:str = Field(min_length=1)
    motivation:str = Field(min_length=1)
    secret:str = Field(min_length=1)
    knowledge: list[str] = Field(default_factory=list)
 
        
    def describe(self, reveal_secret: bool = False) -> str:
        description = (
             f" {self.name} is a {self.occupation} "
              f" who is {self.personality}."
        )

        if reveal_secret:
            description += f" Secret: {self.secret}"

        return description

    def learn_fact(self, fact : str) -> None:
        if fact not in self.knowledge:
            self.knowledge.append(fact)

    def knows_fact(self, fact : str) -> bool:
        return fact in self.knowledge




    

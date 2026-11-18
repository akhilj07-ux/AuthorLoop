from pydantic                           import BaseModel, Field
from app.models.character               import Character
from app.models.narrative_event         import NarrativeEvent
from app.models.knowledge_transfer      import KnowledgeTransfer
from app.models.narrative_constraint    import NarrativeConstraint


class StoryWorld(BaseModel):
    title : str = Field(min_length=1)
    genre : str = Field(min_length=1)
    setting : str = Field(min_length=1)

    characters : list[Character] = Field(default_factory=list)
    events : list[NarrativeEvent] = Field(default_factory=list)
    processed_event_ids : list[int] = Field(default_factory=list)

    constraints: list[NarrativeConstraint] = Field(default_factory=list)
    latest_processed_chapter : int = Field(default=0, ge=0)



    def add_character(self, character : Character) -> None:
        for existing_character in self.characters:
            if existing_character.name == character.name:
                raise ValueError (
                        f"Character '{character.name}' already exists in the story."
                    )
        self.characters.append(character)

    def add_event(self, event : NarrativeEvent) -> None:
        for existing_event in self.events:
            if existing_event.event_id == event.event_id:
                raise ValueError(
                    f"Event {event.event_id} already exists in the story."
                )
        self.events.append(event)

    def add_constraint(self, constraint: NarrativeConstraint) -> None:
        self.constraints.append(constraint)


    def get_character(self, name : str) -> Character | None:
        for character in self.characters:
            if character.name == name:
                return character

        return None


    def process_knowledge_transfer(self, transfer : KnowledgeTransfer) -> None:
        source= self.get_character(transfer.source)
        recipient=self.get_character(transfer.recipient)

        if source is None:
            raise ValueError(
                f"Source character '{transfer.source}' is not found."
            )

        if recipient is None:
            raise ValueError(
                f"Recipient character '{transfer.recipient}' is not found."
            )

        if not source.knows_fact(transfer.fact):
            raise ValueError(
                f"{source.name} does not know this fact."
            )

        recipient.learn_fact(transfer.fact)


    def validate_event_participants(self, event: NarrativeEvent) -> None:

        # Check that every participant exists in the story
        for participant_name in event.participants:

            if self.get_character(participant_name) is None:
                raise ValueError(f"Participant '{participant_name}' does not exist in the story.")

        # Check that knowledge transfers involve event participants
        for transfer in event.knowledge_transfers:

            if transfer.source not in event.participants:
                raise ValueError(f"Source '{transfer.source}' is not a participant in this event.")

            if transfer.recipient not in event.participants:
                raise ValueError(f"Recipient '{transfer.recipient}' is not a participant in this event.")


    def process_event(self, event: NarrativeEvent) -> None:

        # Prevent duplicate processing
        if event.event_id in self.processed_event_ids:
            raise ValueError(
                f"Event {event.event_id} has already been processed."
        )

        if event.chapter < self.latest_processed_chapter:
             raise ValueError(
                f"Cannot process Chapter {event.chapter} "
                f"after Chapter {self.latest_processed_chapter}."
        )

        # Create a trial copy of the story
        trial_story = self.model_copy(deep=True)

        # Validate that all event participants exist
        trial_story.validate_event_participants(event)

        # Validate and process each knowledge transfer
        for transfer in event.knowledge_transfers:

            trial_story.validate_knowledge_constraint(
                recipient_name=transfer.recipient,
                fact=transfer.fact,
                chapter=event.chapter
        )

            trial_story.process_knowledge_transfer(transfer)

        # Commit changes only after all transfers succeed
        self.characters = trial_story.characters

        # Record successful processing
        self.processed_event_ids.append(event.event_id)

        self.latest_processed_chapter = event.chapter


    def validate_knowledge_constraint(
            self,
            recipient_name : str,
            fact : str,
            chapter : int            
    ) -> None:

        for constraint in self.constraints:

            if (
                constraint.character_name == recipient_name
                and constraint.fact == fact
                and chapter < constraint.earliest_chapter
            ):

                raise ValueError(
                    f"{recipient_name} cannot learn '{fact}' "
                    f"before Chapter {constraint.earliest_chapter}."
                )



from app.models.narrative_event import NarrativeEvent
from app.models.knowledge_transfer import KnowledgeTransfer

event_1 = NarrativeEvent(
    event_id=1,
    chapter=2,
    description="Sarah Collins meets with Alex Morgan at a coffee shop",
    participants=["Sarah Collins","Alex Morgan"],
    revealed_facts=["Daniel Reed met with the victim before the murder"],
    
    knowledge_transfers = [
        KnowledgeTransfer(
            source = "Sarah Collins",
            recipient = "Alex Morgan",
            fact = "Daniel Reed met the victim before the murder"
    )
]
)

print("Event ID:", event_1.event_id)
print("Chapter:", event_1.chapter)
print("Description:", event_1.description)

print("\n Participants:")
for participant in event_1.participants:
    print("-", participant)

print("\n Revealed Facts:")
for fact in event_1.revealed_facts:
    print("-", fact)

print("\n Knowledge Transfers :")
for transfer in event_1.knowledge_transfers:
    print(f"{transfer.source} tells {transfer.recipient}:")
    print(f"-{transfer.fact}")
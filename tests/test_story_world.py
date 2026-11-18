from app.models.character import Character
from app.models.story_world import StoryWorld
from app.models.narrative_event import NarrativeEvent


alex = Character(
    name = "Alex Morgan",
        occupation = "Detective",
        personality= "Analytical and Reserved",
        background= "Former forensic scientist who became a detective",
        motivation= "Find the truth behind a mysterious murder",
        secret = "Made a mistake in an old investigation",
        knowledge=[
                    "The victim was found near Belfast City Hall",
                    "The victim died between 10 PM and midnight"
                ]
    )


sarah = Character(
    name="Sarah Collins",
    occupation="Journalist",
    personality="Curious and ambitious",
    background="Comes from a media family",
    motivation="Uncover a political scandal",
    secret="Was romantically involved with the victim",
    knowledge=[ 
                "The victim was investigating a political scandal",
                "Daniel Reed met the victim before the murder"
                ]
)

story = StoryWorld(
    title= "Belfast Mystery",
    genre= "Detective Thriller",
    setting= "Belfast, Northern Ireland, 2026",
    characters=[alex]
) 

story.add_character(sarah)

try:
    story.add_character(alex)
except ValueError as error:
    print("Duplicate character:", error)

print("Story:", story.title)
print("Genre:", story.genre)
print("Setting:", story.setting)

print("\n Characters")
for character in story.characters:
    print(character.describe())

print("\n Character Knowledge:")

for character in story.characters:
    print(f"\n{character.name} knows:")

    for fact in character.knowledge:
        print(f"- {fact}")


print("\nSarah shares information with Alex:")

alex.learn_fact("Daniel Reed met the victim before the murder")

print("\nAlex's updated knowledge:")

for fact in alex.knowledge:
    print(f"- {fact}")

print("\nChecking Alex's knowledge:")

fact_1 = "Daniel Reed met the victim before the murder"
fact_2 = "Daniel Reed committed the murder"

print("Does Alex know Daniel met the victim?", alex.knows_fact(fact_1))
print("Does Alex know Daniel committed the murder?", alex.knows_fact(fact_2))

event_1 = NarrativeEvent(
    event_id=1,
    chapter=2,
    description="Sarah Collins meets Alex Morgan at a coffee shop",
    participants= ["Sarah Collins", "Alex Morgan"],
    revealed_facts=[
        "Daniel Reed met the victim before the murder"
    ]
)

story.add_event(event_1)

print("Number of events:", len(story.events))
print("\n Story Events :")

for event in story.events:
    print(f"Event {event.event_id} - {event.description}")


print("\nFinding Characters:")
found_character = story.get_character("Alex Morgan")

if found_character is not None:
    print("Found:", found_character.name)
else:
    print("Charcater not found")

unknown_character = story.get_character("John Smith")
print("Unknown Character:", unknown_character)
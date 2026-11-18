from app.models.character import Character
from pydantic import ValidationError


alex = Character(
    name = "Alex Morgan",
    occupation = "Detective",
    personality= "Analytical and Reserved",
    background= "Former forensic scientist who became a detective",
    motivation= "Find the truth behind a mysterious murder",
    secret = "Alex made a serious mistake during an old forensic investigation"
)

sarah = Character(
    name = "Sarah Collins",
    occupation = "Journalist",
    personality = "Curious and Ambitious",
    background = "She comes from a media family i.e., both her parents worked for a media or news company",
    motivation = "Uncover a political scandal",
    secret = "She was romantically involved with the victim in the past"
)


daniel = Character(
    name = "Daniel Reed",
    occupation = "Businessman",
    personality= "Charming and manipulative",
    background= "Comes form a wealthy business family, one of his father's businesses was a media company",
    motivation= "Protect his business empire",
    secret = "His father was fired for taking a bribe to publish partisan fake news during the election "
)

characters = [alex, sarah, daniel]

victoria = Character(
    name= "Victoria Hayes",
    occupation= "Police Chief",
    personality= "Strict and pragmatic",
    background= "She grew up orphan",
    motivation= "Protect the reputation of the police department",
    secret= "both her parents were murdered when she was a child"
)

characters.append(victoria)

for character in characters:
    print(character.describe())

print("\n ---AUTHOR VIEW---")

for character in characters:
    print(character.describe(reveal_secret=True))


try:
    bad_character = Character(
        name=12345,
        occupation=True,
        personality=999,
        background=False,
        motivation=123,
        secret=["secret1", "secret2"]
    )

except ValidationError as error:
    print("\n--- Validation Failed ---")
    print(error)


print("\n ---EMPTY NAME TEST")

try:
    empty_name_character = Character(
        name= "",
        occupation="xyz",
        personality="snob",
        background="asian",
        motivation="Money",
        secret="boringlife"
    )

except ValidationError as error:
    print(error)



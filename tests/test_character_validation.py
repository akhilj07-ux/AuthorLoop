import pytest
from pydantic import ValidationError
from app.models.character import Character

def test_valid_character():
    alex = Character(
    name = "Alex Morgan",
    occupation = "Detective",
    personality= "Analytical and Reserved",
    background= "Former forensic scientist who became a detective",
    motivation= "Find the truth behind a mysterious murder",
    secret = "Alex made a serious mistake during an old forensic investigation"
    )

    assert alex.name == "Alex Morgan"
    assert alex.occupation == "Detective"
    assert alex.personality== "Analytical and Reserved"


def test_nameless_character():
    with pytest.raises(ValidationError):
        Character(
            name="",
            occupation="Detective",
            personality= "Analytical and Reserved",
            background= "Former forensic scientist who became a detective",
            motivation= "Find the truth behind a mysterious murder",
            secret = "Alex made a serious mistake during an old forensic investigation"
        )

        
    
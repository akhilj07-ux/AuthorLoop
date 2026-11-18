from app.models.character import Character

def test_character_learns_fact():
    alex = Character(
        name="Alex Morgan",
        occupation="Detective",
        personality="Analytical and Reserved",
        background="Former forensic scientist",
        motivation="Solve a mysterious murder",
        secret="Made a mistake in an old investigation"
    )

    fact = "Daniel Reed met the victim before the murder"

    assert alex.knows_fact(fact) is False

    alex.learn_fact(fact)

    assert alex.knows_fact(fact) is True

    alex.learn_fact(fact)

    assert len(alex.knowledge) == 1

from app.services.narrative_context_service import (
    NarrativeContextService,
)


def main():

    service = NarrativeContextService()

    context = service.build_context(
        story_id=1,
        author_instructions=(
            "Write a suspenseful scene where Alex "
            "and Sarah discover a mysterious letter "
            "outside an abandoned bookshop."
        ),
        target_word_count=200,
    )

    print("\n" + "=" * 60)
    print("AUTHORLOOP - DYNAMIC NARRATIVE CONTEXT")
    print("=" * 60)

    print(f"\nStory ID: {context.story_id}")
    print(f"Title: {context.title}")
    print(f"Genre: {context.genre}")
    print(f"Setting: {context.setting}")

    print(f"\nCharacters: {len(context.characters)}")

    for character in context.characters:

        print("\n" + "-" * 40)

        print(f"Name: {character.name}")
        print(f"Occupation: {character.occupation}")
        print(f"Personality: {character.personality}")
        print(f"Background: {character.background}")
        print(f"Motivation: {character.motivation}")

    print("\n" + "=" * 60)
    print("CREATIVE INSTRUCTIONS")
    print("=" * 60)

    print(context.author_instructions)

    print(
        f"\nTarget word count: "
        f"{context.target_word_count}"
    )

    print("\n" + "=" * 60)
    print("SERIALISED CONTEXT")
    print("=" * 60)

    print(context.model_dump_json(indent=2))

    print("\nContext prepared successfully.")


if __name__ == "__main__":
    main()

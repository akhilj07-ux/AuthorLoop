
from pydantic import ValidationError

from app.core.ai_exceptions import AIServiceError

from app.repositories.story_repository import (
    StoryRepository,
)

from app.services.narrative_context_service import (
    StoryNotFoundError,
)

from app.services.narrative_generation_service import (
    NarrativeGenerationService,
)


def main():

    print("\n" + "=" * 60)
    print("AUTHORLOOP - INTERACTIVE AI STUDIO")
    print("=" * 60)

    repository = StoryRepository()

    stories = repository.list_stories()

    if not stories:
        print("No stories found. Create a story first.")
        return

    print("\nYOUR SAVED STORIES\n")

    for story in stories:
        print(
            f"[{story['id']}] "
            f"{story['title']} "
            f"({story['genre']})"
        )

    try:

        story_id = int(
            input("\nEnter story ID: ").strip()
        )

        selected_story = repository.get_story_by_id(
            story_id
        )

        if selected_story is None:
            raise StoryNotFoundError(
                "The selected story does not exist."
            )

        print(
            f"\nSelected story: "
            f"{selected_story['title']}"
        )

        instructions = input(
            "\nWhat would you like to happen "
            "in the next scene?\n> "
        ).strip()

        word_count_input = input(
            "\nTarget word count [200]: "
        ).strip()

        target_word_count = (
            int(word_count_input)
            if word_count_input
            else 200
        )

        service = NarrativeGenerationService()

        print(
            "\nRetrieving story and character context..."
        )

        print(
            "Generating narrative with AI...\n",
            flush=True,
        )

        result = service.generate_scene(
            story_id=story_id,
            author_instructions=instructions,
            target_word_count=target_word_count,
        )

        print("=" * 60)
        print("GENERATED NARRATIVE - AUTHOR REVIEW")
        print("=" * 60)

        print("\n" + result.content)

        print("\n" + "=" * 60)
        print("GENERATION METRICS")
        print("=" * 60)

        print(f"Provider: {result.provider}")
        print(f"Model: {result.model}")
        print(f"Input tokens: {result.input_tokens}")
        print(f"Output tokens: {result.output_tokens}")
        print(f"Reasoning tokens: {result.reasoning_tokens}")
        print(f"Total tokens: {result.total_tokens}")
        print(f"Duration: {result.duration_seconds} seconds")
        print(f"Fallback used: {result.fallback_used}")

        print(
            f"Actual word count: "
            f"{len(result.content.split())}"
        )

        print("\nNarrative generated successfully.")

        print(
            "Status: Draft - awaiting author review."
        )

    except StoryNotFoundError as error:
        print(f"\nStory error: {error}")

    except ValidationError as error:
        print(f"\nValidation error: {error}")

    except ValueError as error:
        print(f"\nInvalid input: {error}")

    except AIServiceError as error:
        print(f"\nAI generation failed: {error}")

    except KeyboardInterrupt:
        print("\nGeneration cancelled.")


if __name__ == "__main__":
    main()

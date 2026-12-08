
import json

from app.services.narrative_context_service import (
    NarrativeContextService,
)

from app.services.ai_consistency_service import (
    AIConsistencyService,
)


def main():

    print("=" * 60)
    print("AUTHORLOOP - AI CONSISTENCY DEMO")
    print("=" * 60)

    context_service = NarrativeContextService()

    context = context_service.build_context(
        story_id=1,
        author_instructions=(
            "Continue the story while preserving "
            "established characters and narrative facts."
        ),
        target_word_count=200,
    )

    service = AIConsistencyService()

    print(f"\nStory: {context.title}")
    print(f"Setting: {context.setting}")
    print(f"Characters: {len(context.characters)}")
    print(f"Approved scenes: {len(context.approved_scenes)}")

    narrative = """
    The Unexpected Escape

    Alex Morgan and Sarah Collins remained inside
    the underground chamber.

    Sarah took out her smartphone and searched
    Google Maps for the nearest exit.

    Alex explained that he had spent his entire
    career as a professional astronaut.

    Sarah sent a WhatsApp message to the police.

    They then discovered a small silver key
    beneath the wooden desk.
    """.strip()

    print("\n" + "=" * 60)
    print("PROPOSED NARRATIVE")
    print("=" * 60)

    print(narrative)

    print("\nAssessing narrative consistency...")

    report = service.assess_narrative(
        context=context,
        narrative=narrative,
    )

    print("\n" + "=" * 60)
    print("CONSISTENCY REPORT")
    print("=" * 60)

    print(f"\nTotal issues: {report.issue_count}")
    print(f"Warnings: {report.warning_count}")
    print(f"Errors: {report.error_count}")

    for index, issue in enumerate(report.issues, 1):

        print(f"\nIssue {index}")
        print("-" * 40)

        print(f"Category: {issue.category.value}")
        print(f"Severity: {issue.severity.value}")
        print(f"Source: {issue.source.value}")
        print(f"Description: {issue.description}")
        print(f"Evidence: {issue.evidence}")
        print(f"Suggested fix: {issue.suggested_fix}")

    print("\n" + "=" * 60)
    print("STRUCTURED JSON REPORT")
    print("=" * 60)

    print(
        json.dumps(
            report.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False,
        )
    )

    print("\nAssessment completed successfully.")


if __name__ == "__main__":
    main()

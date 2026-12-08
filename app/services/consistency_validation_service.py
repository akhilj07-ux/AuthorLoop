
from app.models.story_world import StoryWorld
from app.models.narrative_event import NarrativeEvent

from app.models.consistency_report import (
    ConsistencyCategory,
    ConsistencySeverity,
    ValidationSource,
    ConsistencyIssue,
    ConsistencyReport,
)


class ConsistencyValidationService:
    """Validate proposed events without modifying story state."""

    def validate_event(
        self,
        world: StoryWorld,
        event: NarrativeEvent,
    ) -> ConsistencyReport:

        trial_world = world.model_copy(deep=True)
        trial_event = event.model_copy(deep=True)

        issues = []

        try:
            trial_world.process_event(trial_event)

        except ValueError as error:
            description = str(error)

            category = self._classify_error(
                description
            )

            issues.append(
                ConsistencyIssue(
                    category=category,
                    severity=ConsistencySeverity.ERROR,
                    source=ValidationSource.RULE_BASED,
                    description=description,
                    evidence=event.description,
                    suggested_fix=self._suggest_fix(
                        category
                    ),
                )
            )

        return ConsistencyReport(
            issues=issues,
            completed_checks=[
                ValidationSource.RULE_BASED
            ],
        )

    @staticmethod
    def _classify_error(
        description: str,
    ) -> ConsistencyCategory:

        message = description.lower()

        if (
            "already been processed" in message
            or "cannot process chapter" in message
        ):
            return ConsistencyCategory.TIMELINE

        if (
            "does not know this fact" in message
            or "cannot learn" in message
        ):
            return ConsistencyCategory.KNOWLEDGE

        if (
            "participant" in message
            or "character" in message
        ):
            return ConsistencyCategory.CHARACTER

        return ConsistencyCategory.PLOT

    @staticmethod
    def _suggest_fix(
        category: ConsistencyCategory,
    ) -> str:

        suggestions = {
            ConsistencyCategory.TIMELINE: (
                "Review the event identifier and chapter "
                "against the established story timeline."
            ),
            ConsistencyCategory.KNOWLEDGE: (
                "Review what each character knows and "
                "when the fact may be revealed."
            ),
            ConsistencyCategory.CHARACTER: (
                "Verify that all participants exist "
                "and are involved in the event."
            ),
            ConsistencyCategory.PLOT: (
                "Review the proposed event against "
                "the established narrative."
            ),
        }

        return suggestions.get(
            category,
            "Review the established story constraints.",
        )

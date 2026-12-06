"""Evaluate a saved Giky API media task for a human release review."""
import json
from uuid import UUID

import dagger
from dagger import field, function, object_type


@object_type
class ReviewResult:
    """A review outcome with no media URLs or prompt contents."""

    task_id: str = field()
    state: str = field()
    decision: str = field()


@object_type
class GikyMediaReview:
    """Evaluate an existing Giky API task snapshot inside a release pipeline."""

    @function
    async def review_task(
        self,
        snapshot: dagger.File,
        expected_task_id: str,
        human_approved: bool = False,
    ) -> ReviewResult:
        """Check that the snapshot matches the expected task and assess its review state."""
        try:
            expected = UUID(expected_task_id)
        except ValueError:
            raise ValueError("Expected task ID must be a UUID") from None

        if await snapshot.size() > 262144:
            raise ValueError("Task snapshot exceeds 256 KiB")
        try:
            task = json.loads(await snapshot.contents())
            if not isinstance(task, dict):
                raise ValueError
            actual = UUID(task["id"])
            state = task["status"]
            if not isinstance(state, str):
                raise ValueError
        except (AttributeError, KeyError, TypeError, ValueError):
            raise ValueError("Task snapshot requires a valid id and status") from None

        if expected != actual:
            raise ValueError("Snapshot task ID does not match the expected task")

        if state in {"queued", "submitting", "running"}:
            decision = "wait"
        elif state == "succeeded":
            decision = "approved" if human_approved else "ready_for_review"
        elif state == "needs_review":
            decision = "manual_check"
        elif state == "failed":
            decision = "blocked"
        else:
            raise ValueError("Task snapshot contains an unknown status")
        return ReviewResult(task_id=str(actual), state=state, decision=decision)

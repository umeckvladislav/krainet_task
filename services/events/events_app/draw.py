import random
from uuid import UUID


class DrawError(Exception):
    pass


def compute_secret_santa_assignments(participant_ids: list[UUID], max_attempts: int = 1000) -> dict[UUID, UUID]:
    """Return mapping santa_id -> recipient_id (derangement)."""
    if len(participant_ids) < 2:
        raise DrawError("At least 2 participants required for draw.")

    ids = list(participant_ids)
    for _ in range(max_attempts):
        recipients = ids.copy()
        random.shuffle(recipients)
        if all(santa != recipient for santa, recipient in zip(ids, recipients)):
            return dict(zip(ids, recipients))

    raise DrawError("Failed to compute assignments. Try again.")

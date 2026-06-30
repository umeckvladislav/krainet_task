import uuid

import pytest

from events_app.draw import DrawError, compute_secret_santa_assignments


def test_draw_produces_derangement():
    ids = [uuid.uuid4() for _ in range(5)]
    mapping = compute_secret_santa_assignments(ids)
    assert len(mapping) == 5
    for santa, recipient in mapping.items():
        assert santa != recipient
    assert set(mapping.keys()) == set(ids)
    assert set(mapping.values()) == set(ids)


def test_draw_requires_minimum_participants():
    with pytest.raises(DrawError):
        compute_secret_santa_assignments([uuid.uuid4()])

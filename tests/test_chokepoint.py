
from src.chokepoint import (
    articulation_points,
    region_sizes_after_block,
    chokepoint_impact,
)


def test_empty_board():

    points = articulation_points(set())

    assert points == set()


def test_single_chokepoint():

    blocked = {
        (r, 4)
        for r in range(9)
        if r != 4
    }

    points = articulation_points(blocked)

    assert (4, 4) in points


def test_two_passages():

    blocked = {
        (r, 4)
        for r in range(9)
        if r not in (2, 6)
    }

    points = articulation_points(blocked)

    assert (2, 4) not in points
    assert (6, 4) not in points


def test_region_sizes():

    blocked = {
        (r, 4)
        for r in range(9)
        if r != 4
    }

    sizes = region_sizes_after_block(
        (4, 4),
        blocked,
    )

    assert sizes == [36, 36]


def test_positive_impact():

    blocked = {
        (r, 6)
        for r in range(9)
        if r != 4
    }

    score = chokepoint_impact(
        (4, 6),
        (4, 2),
        (4, 8),
        blocked,
    )

    assert score > 0


def test_negative_impact():

    blocked = {
        (r, 2)
        for r in range(9)
        if r != 4
    }

    score = chokepoint_impact(
        (4, 2),
        (4, 0),
        (4, 6),
        blocked,
    )

    assert score < 0


def test_neutral_impact():

    blocked = {
        (r, 4)
        for r in range(9)
        if r != 4
    }

    score = chokepoint_impact(
        (4, 4),
        (4, 2),
        (4, 6),
        blocked,
    )

    assert score == 0


def test_fully_blocked_board():

    blocked = {
        (r, c)
        for r in range(9)
        for c in range(9)
    }

    assert articulation_points(blocked) == set()


def test_already_blocked_point():

    assert region_sizes_after_block(
        (4, 4),
        {(4, 4)},
    ) == []

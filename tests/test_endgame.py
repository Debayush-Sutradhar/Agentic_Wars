
from src.config import BOARD_SIZE

from src.endgame import (
    onward_degree,
    greedy_path_length,
    estimate_longest_path,
    endgame_score,
)

from src.territory import distance_map
from src.timing import TimeBudget


def make_blocked(free_cells):

    return {
        (r, c)
        for r in range(BOARD_SIZE)
        for c in range(BOARD_SIZE)
        if (r, c) not in free_cells
    }


def test_onward_degree():

    assert onward_degree(
        (4, 4),
        set(),
    ) == 8


def test_corner_degree():

    assert onward_degree(
        (0, 0),
        set(),
    ) == 3


def test_blocked_start():

    assert estimate_longest_path(
        (4, 4),
        {(4, 4)},
    ) == 0


def test_single_free_cell():

    blocked = make_blocked({
        (4, 4),
    })

    assert estimate_longest_path(
        (4, 4),
        blocked,
    ) == 1


def test_straight_corridor():

    free_cells = {
        (4, c)
        for c in range(9)
    }

    blocked = make_blocked(free_cells)

    assert estimate_longest_path(
        (4, 0),
        blocked,
    ) == 9


def test_small_open_region():

    free_cells = {
        (r, c)
        for r in range(3)
        for c in range(3)
    }

    blocked = make_blocked(free_cells)

    assert estimate_longest_path(
        (0, 0),
        blocked,
    ) == 9


def test_path_upper_bound():

    blocked = {
        (4, 3),
        (4, 5),
        (5, 4),
    }

    reachable = len(
        distance_map(
            (4, 4),
            blocked,
        )
    )

    estimated = estimate_longest_path(
        (4, 4),
        blocked,
    )

    assert 1 <= estimated <= reachable


def test_original_board_unchanged():

    blocked = {(4, 3), (4, 5)}

    original = blocked.copy()

    greedy_path_length(
        (4, 4),
        blocked,
    )

    assert blocked == original


def test_positive_endgame_score():

    free_cells = {
        (0, 0),
        (0, 1),
        (0, 2),
        (0, 3),
        (8, 8),
        (8, 7),
    }

    blocked = make_blocked(free_cells)

    score = endgame_score(
        (0, 0),
        (8, 8),
        blocked,
    )

    assert score == 2.0


def test_equal_endgame_score():

    free_cells = {
        (0, 0),
        (0, 1),
        (8, 8),
        (8, 7),
    }

    blocked = make_blocked(free_cells)

    assert endgame_score(
        (0, 0),
        (8, 8),
        blocked,
    ) == 0.0


def test_expired_budget():

    budget = TimeBudget(latency=10.0)

    result = estimate_longest_path(
        (4, 4),
        set(),
        budget=budget,
    )

    assert result == 1

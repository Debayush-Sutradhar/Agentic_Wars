
import pytest

from src.iterative_search import (
    iterative_deepening,
)

from src.search import (
    search_best_move,
    SearchResult,
)

from src.search_state import SearchState
from src.timing import TimeBudget

from src.bitboard import (
    pos_to_index,
    positions_to_mask,
)


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )


def make_small_state():

    free = {
        (0, 0),
        (0, 1),
        (0, 2),
        (1, 0),
        (1, 1),
        (8, 8),
        (8, 7),
        (8, 6),
        (7, 8),
        (7, 7),
    }

    blocked = {
        (r, c)
        for r in range(9)
        for c in range(9)
        if (r, c) not in free
    }

    return SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask(blocked),
        trails=0,
    )


def test_legal_movement():

    state = make_state()

    result = iterative_deepening(
        state,
        TimeBudget(),
        max_depth=1,
    )

    assert result.move in state.my_moves()


def test_depth_one_completed():

    result = iterative_deepening(
        make_state(),
        TimeBudget(),
        max_depth=1,
    )

    assert result.depth == 1

    assert not result.timed_out


def test_matches_fixed_depth():

    state = make_state()

    fixed = search_best_move(
        state,
        1,
        TimeBudget(),
    )

    iterative = iterative_deepening(
        state,
        TimeBudget(),
        max_depth=1,
    )

    assert fixed.completed

    assert iterative.depth == 1

    assert fixed.score == iterative.score


def test_depth_two_completed():

    result = iterative_deepening(
        make_small_state(),
        TimeBudget(),
        max_depth=2,
    )

    assert result.depth == 2

    assert not result.timed_out


def test_expired_budget():

    state = make_state()

    result = iterative_deepening(
        state,
        TimeBudget(latency=10.0),
        max_depth=6,
    )

    assert result.depth == 0

    assert result.timed_out

    assert result.move in state.my_moves()


def test_preferred_fallback():

    state = make_state()

    fallback = state.my_moves()[-1]

    result = iterative_deepening(
        state,
        TimeBudget(latency=10.0),
        max_depth=6,
        fallback=fallback,
    )

    assert result.move == fallback


def test_invalid_fallback():

    state = make_state()

    result = iterative_deepening(
        state,
        TimeBudget(latency=10.0),
        max_depth=6,
        fallback=pos_to_index((0, 0)),
    )

    assert result.move in state.my_moves()


def test_invalid_depth():

    with pytest.raises(ValueError):

        iterative_deepening(
            make_state(),
            TimeBudget(),
            max_depth=0,
        )


def test_terminal_state():

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask({
            (7, 7),
            (7, 8),
            (8, 7),
        }),
        trails=0,
    )

    result = iterative_deepening(
        state,
        TimeBudget(),
    )

    assert result.move is None

    assert result.score == 100000.0

    assert result.depth == 0


def test_statistics():

    result = iterative_deepening(
        make_state(),
        TimeBudget(),
        max_depth=1,
    )

    assert result.nodes > 0

    assert result.elapsed >= 0

    assert result.cutoffs >= 0

    assert result.pruned >= 0


def test_incomplete_search_discarded(monkeypatch):

    state = make_state()

    first_move = state.my_moves()[0]
    second_move = state.my_moves()[1]

    def fake_search(
        state,
        depth,
        budget,
        use_pruning=True,
        preferred=None,
        table=None,
        use_cache=True,
    ):

        if depth == 1:

            return SearchResult(
                move=first_move,
                score=25.0,
                depth=1,
                nodes=10,
                completed=True,
            )

        return SearchResult(
            move=second_move,
            score=100.0,
            depth=0,
            nodes=5,
            completed=False,
        )

    monkeypatch.setattr(
        "src.iterative_search.search_best_move",
        fake_search,
    )

    result = iterative_deepening(
        state,
        TimeBudget(),
        max_depth=3,
    )

    assert result.move == first_move

    assert result.score == 25.0

    assert result.depth == 1

    assert result.nodes == 15

    assert result.timed_out


import pytest

from src.search import (
    maximin,
    search_best_move,
    SearchStats,
    SearchTimeout,
)

from src.search_eval import evaluate_state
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


def test_depth_zero():

    state = make_state()

    score = maximin(
        state,
        0,
        TimeBudget(),
        SearchStats(),
    )

    assert score == evaluate_state(state)


def test_legal_search_move():

    state = make_state()

    result = search_best_move(
        state,
        1,
        TimeBudget(),
    )

    assert result.completed

    assert result.move in state.my_moves()


def test_search_nodes():

    state = make_state()

    result = search_best_move(
        state,
        1,
        TimeBudget(),
        use_pruning=False,
    )

    expected = (
        len(state.my_moves())
        * len(state.opp_moves())
    )

    assert result.completed

    assert result.nodes == expected


def test_maximin_correctness():

    state = make_state()

    expected = max(
        min(
            evaluate_state(
                state.advance(my_move, opp_move)
            )
            for opp_move in state.opp_moves()
        )
        for my_move in state.my_moves()
    )

    result = search_best_move(
        state,
        1,
        TimeBudget(),
    )

    assert result.completed

    assert result.score == expected


def test_timeout():

    state = make_state()

    result = search_best_move(
        state,
        3,
        TimeBudget(latency=10.0),
    )

    assert not result.completed

    assert result.move in state.my_moves()


def test_recursive_timeout():

    with pytest.raises(SearchTimeout):

        maximin(
            make_state(),
            2,
            TimeBudget(latency=10.0),
            SearchStats(),
        )


def test_terminal_search():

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

    result = search_best_move(
        state,
        1,
        TimeBudget(),
    )

    assert result.completed
    assert result.move is None
    assert result.score == 100000.0


def test_invalid_depth():

    with pytest.raises(ValueError):

        search_best_move(
            make_state(),
            0,
            TimeBudget(),
        )


def test_depth_two_small_board():

    free = {
        (0, 0),
        (0, 1),
        (0, 2),
        (8, 8),
        (8, 7),
        (8, 6),
    }

    blocked = {
        (r, c)
        for r in range(9)
        for c in range(9)
        if (r, c) not in free
    }

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask(blocked),
        trails=0,
    )

    result = search_best_move(
        state,
        2,
        TimeBudget(),
    )

    assert result.completed
    assert result.depth == 2
    assert result.score == 0.0

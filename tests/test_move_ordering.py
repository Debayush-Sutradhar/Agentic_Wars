
from src.search_state import SearchState

from src.bitboard import pos_to_index

from src.move_ordering import (
    order_my_moves,
    order_opp_moves,
    move_priority,
)


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )


def test_my_moves_preserved():

    state = make_state()

    assert set(order_my_moves(state)) == set(
        state.my_moves()
    )


def test_opponent_moves_preserved():

    state = make_state()

    assert set(order_opp_moves(state)) == set(
        state.opp_moves()
    )


def test_no_duplicate_moves():

    state = make_state()

    moves = order_my_moves(state)

    assert len(moves) == len(set(moves))


def test_preferred_move():

    state = make_state()

    preferred = state.my_moves()[-1]

    moves = order_my_moves(
        state,
        preferred,
    )

    assert moves[0] == preferred


def test_invalid_preferred_move():

    state = make_state()

    moves = order_my_moves(
        state,
        pos_to_index((0, 0)),
    )

    assert set(moves) == set(
        state.my_moves()
    )


def test_priority_is_numeric():

    state = make_state()

    for target in state.my_moves():

        score = move_priority(
            state,
            target,
            True,
        )

        assert isinstance(
            score,
            (int, float),
        )


import pytest

from src.search_state import (
    SearchState,
    from_observation,
)

from src.bitboard import (
    pos_to_index,
    positions_to_mask,
)

from src.rules import make_observation
from sim.simulator import generate_game


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )


def test_initial_moves():

    state = make_state()

    assert len(state.my_moves()) == 8
    assert len(state.opp_moves()) == 8


def test_normal_movement():

    state = make_state()

    new_state = state.advance(
        pos_to_index((3, 3)),
        pos_to_index((5, 5)),
    )

    assert new_state.my_coordinates() == (3, 3)
    assert new_state.opp_coordinates() == (5, 5)

    assert new_state.trails.bit_count() == 2

    assert new_state.turn == 2


def test_collision():

    state = make_state()

    target = pos_to_index((4, 4))

    new_state = state.advance(
        target,
        target,
    )

    assert new_state.my_pos == state.my_pos
    assert new_state.opp_pos == state.opp_pos

    assert new_state.trails == (1 << target)

    assert new_state.turn == 2


def test_illegal_movement():

    state = make_state()

    with pytest.raises(ValueError):

        state.advance(
            pos_to_index((0, 0)),
            pos_to_index((5, 5)),
        )


def test_original_state_unchanged():

    state = make_state()

    state.advance(
        pos_to_index((3, 3)),
        pos_to_index((5, 5)),
    )

    assert state.trails == 0
    assert state.turn == 1


def test_trapped_player():

    blocked = positions_to_mask({
        (0, 1),
        (1, 0),
        (1, 1),
    })

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=blocked,
        trails=0,
    )

    assert state.result() == "loss"


def test_trapped_opponent():

    blocked = positions_to_mask({
        (7, 7),
        (7, 8),
        (8, 7),
    })

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=blocked,
        trails=0,
    )

    assert state.result() == "win"


def test_both_trapped():

    blocked = positions_to_mask({
        (0, 1),
        (1, 0),
        (1, 1),
        (7, 7),
        (7, 8),
        (8, 7),
    })

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=blocked,
        trails=0,
    )

    assert state.result() == "draw"


def test_observation_conversion():

    game = generate_game(42)

    obs = make_observation(game, "A")

    state = from_observation(
        obs,
        game.players["B"].pos,
        set(),
    )

    assert state.my_coordinates() == obs.my_pos

    assert state.opp_coordinates() == (
        game.players["B"].pos
    )

    assert state.obstacles.bit_count() == (
        len(obs.obstacles)
    )


def test_hashable_state():

    state = make_state()

    cache = {state: 10}

    assert cache[state] == 10


def test_bomb_square_blocked():

    state = SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
        bomb_block=1 << pos_to_index((4, 4)),
    )

    target = pos_to_index((4, 4))

    assert target not in state.my_moves()
    assert target not in state.opp_moves()


import pytest

from src.models import GameState, Player, Action

from src.rules import (
    in_bounds,
    neighbours,
    legal_moves,
    resolve_turn,
    check_result,
    make_observation,
)


def make_state():

    return GameState(
        players={
            "A": Player((4, 3)),
            "B": Player((4, 5)),
        }
    )


def test_board_boundaries():

    assert in_bounds((0, 0))
    assert in_bounds((8, 8))

    assert not in_bounds((-1, 0))
    assert not in_bounds((9, 9))


def test_neighbours():

    assert len(neighbours((4, 4))) == 8
    assert len(neighbours((0, 0))) == 3
    assert len(neighbours((0, 4))) == 5


def test_obstacle_blocks_movement():

    state = make_state()
    state.obstacles.add((3, 3))

    assert (3, 3) not in legal_moves(state, "A")


def test_trail_blocks_movement():

    state = make_state()
    state.trails.add((4, 4))

    assert (4, 4) not in legal_moves(state, "A")


def test_opponent_blocks_movement():

    state = make_state()
    state.players["B"].pos = (4, 4)

    assert (4, 4) not in legal_moves(state, "A")


def test_normal_movement():

    state = make_state()

    result = resolve_turn(
        state,
        Action.move((3, 3)),
        Action.move((5, 5)),
    )

    assert result.players["A"].pos == (3, 3)
    assert result.players["B"].pos == (5, 5)

    assert (4, 3) in result.trails
    assert (4, 5) in result.trails


def test_collision():

    state = make_state()

    result = resolve_turn(
        state,
        Action.move((4, 4)),
        Action.move((4, 4)),
    )

    assert result.players["A"].pos == (4, 3)
    assert result.players["B"].pos == (4, 5)

    assert (4, 4) in result.trails


def test_illegal_move():

    state = make_state()

    with pytest.raises(ValueError):

        resolve_turn(
            state,
            Action.move((0, 0)),
            Action.move((5, 5)),
        )


def test_player_loses_when_trapped():

    state = make_state()

    state.trails.update(
        neighbours(state.players["A"].pos)
    )

    check_result(state)

    assert state.finished
    assert state.winner == "B"


def test_both_trapped_draw():

    state = make_state()

    for player in state.players.values():

        state.trails.update(
            neighbours(player.pos)
        )

    check_result(state)

    assert state.finished
    assert state.winner == "draw"


def test_visibility():

    state = make_state()

    state.players["B"].pos = (8, 8)
    state.trails.add((8, 7))

    obs = make_observation(state, "A")

    assert len(obs.visible_cells) == 25
    assert obs.opponent_pos is None
    assert (8, 7) not in obs.visible_trails


def test_corner_visibility():

    state = make_state()
    state.players["A"].pos = (0, 0)

    obs = make_observation(state, "A")

    assert len(obs.visible_cells) == 9

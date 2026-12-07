
from src.models import (
    GameState,
    Player,
    Bomb,
    Action,
)

from src.rules import (
    spawn_bomb,
    explode_bomb,
    legal_moves,
    resolve_turn,
)


def make_state():

    return GameState(
        players={
            "A": Player((4, 3)),
            "B": Player((4, 5)),
        },
        turn=3,
        bomb_spawn_turn=3,
    )


def test_bomb_spawn():

    state = make_state()

    spawn_bomb(state)

    assert state.bomb_pickup
    assert state.bomb_spawned


def test_bomb_clears_center_trail():

    state = make_state()
    state.trails.add((4, 4))

    spawn_bomb(state)

    assert state.bomb_pickup
    assert (4, 4) not in state.trails


def test_bomb_waits_if_center_occupied():

    state = make_state()
    state.players["A"].pos = (4, 4)

    spawn_bomb(state)

    assert not state.bomb_pickup

    state.players["A"].pos = (4, 3)
    state.turn = 4

    spawn_bomb(state)

    assert state.bomb_pickup


def test_bomb_spawn_expires():

    state = make_state()
    state.players["A"].pos = (4, 4)

    for turn in range(3, 13):

        state.turn = turn
        spawn_bomb(state)

    state.turn = 13
    state.players["A"].pos = (4, 3)

    spawn_bomb(state)

    assert not state.bomb_pickup


def test_bomb_collection():

    state = make_state()

    result = resolve_turn(
        state,
        Action.move((4, 4)),
        Action.move((5, 5)),
    )

    assert result.players["A"].has_bomb
    assert not result.bomb_pickup


def test_collision_destroys_pickup():

    state = make_state()

    result = resolve_turn(
        state,
        Action.move((4, 4)),
        Action.move((4, 4)),
    )

    assert not result.bomb_pickup
    assert not result.players["A"].has_bomb
    assert not result.players["B"].has_bomb


def test_bomb_placement():

    state = make_state()
    state.players["A"].has_bomb = True
    state.bomb_spawned = True

    result = resolve_turn(
        state,
        Action.place_bomb(3),
        Action.move((5, 5)),
    )

    assert result.players["A"].pos == (4, 3)
    assert not result.players["A"].has_bomb

    assert result.bomb is not None
    assert result.bomb.pos == (4, 3)
    assert result.bomb.explosion_turn == 6


def test_placed_bomb_blocks_movement():

    state = make_state()

    state.bomb = Bomb(
        pos=(4, 4),
        owner="B",
        placed_turn=3,
        countdown=3,
    )

    assert (4, 4) not in legal_moves(state, "A")


def test_blast_removes_only_trails():

    state = make_state()

    state.turn = 11

    state.trails = {
        (3, 3),
        (3, 4),
        (8, 8),
    }

    state.obstacles = {(3, 5)}

    state.bomb = Bomb(
        pos=(4, 4),
        owner="A",
        placed_turn=8,
        countdown=3,
    )

    explode_bomb(state, blast_kills=False)

    assert state.trails == {(8, 8)}
    assert state.obstacles == {(3, 5)}

    assert state.players["A"].alive
    assert state.players["B"].alive
    assert state.bomb is None


def test_countdown_timing():

    state = make_state()

    state.bomb = Bomb(
        pos=(4, 4),
        owner="A",
        placed_turn=8,
        countdown=3,
    )

    state.turn = 10

    explode_bomb(state)

    assert state.bomb is not None

    state.turn = 11

    explode_bomb(state)

    assert state.bomb is None


def test_lethal_blast():

    state = make_state()

    state.turn = 11
    state.players["B"].pos = (8, 8)

    state.bomb = Bomb(
        pos=(4, 4),
        owner="A",
        placed_turn=8,
        countdown=3,
    )

    explode_bomb(state, blast_kills=True)

    assert not state.players["A"].alive
    assert state.players["B"].alive
    assert state.winner == "B"


def test_lethal_blast_draw():

    state = make_state()

    state.turn = 11

    state.bomb = Bomb(
        pos=(4, 4),
        owner="A",
        placed_turn=8,
        countdown=3,
    )

    explode_bomb(state, blast_kills=True)

    assert not state.players["A"].alive
    assert not state.players["B"].alive
    assert state.winner == "draw"

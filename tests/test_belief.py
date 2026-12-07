
from src.belief import BeliefTracker
from src.models import GameState, Player, Bomb
from src.rules import make_observation


def make_state():

    return GameState(
        players={
            "A": Player((4, 3)),
            "B": Player((4, 5)),
        }
    )


def test_visible_opponent():

    state = make_state()
    belief = BeliefTracker()

    belief.update(
        make_observation(state, "A")
    )

    assert belief.possible_opponents == {(4, 5)}


def test_remember_hidden_trails():

    state = make_state()
    belief = BeliefTracker()

    state.trails.add((3, 3))

    belief.update(
        make_observation(state, "A")
    )

    state.turn = 2
    state.players["A"].pos = (8, 8)

    belief.update(
        make_observation(state, "A")
    )

    assert (3, 3) in belief.known_trails


def test_blast_clears_memory():

    state = make_state()
    belief = BeliefTracker()

    state.trails.add((3, 3))

    state.bomb = Bomb(
        pos=(3, 4),
        owner="B",
        placed_turn=1,
        countdown=2,
    )

    belief.update(
        make_observation(state, "A")
    )

    state.turn = 4
    state.players["A"].pos = (8, 8)
    state.trails.clear()
    state.bomb = None

    belief.update(
        make_observation(state, "A")
    )

    assert (3, 3) not in belief.known_trails
    assert (3, 3) in belief.possibly_cleared


def test_hidden_opponent_positions():

    state = make_state()
    belief = BeliefTracker()

    belief.update(
        make_observation(state, "A")
    )

    state.turn = 2
    state.players["B"].pos = (4, 6)

    obs = make_observation(state, "A")

    belief.update(obs)

    assert obs.opponent_pos is None

    assert (4, 6) in belief.possible_opponents

    assert not (
        belief.possible_opponents
        & obs.visible_cells
    )


def test_reset():

    belief = BeliefTracker()

    belief.update(
        make_observation(make_state(), "A")
    )

    belief.reset()

    assert belief.last_turn == 0
    assert not belief.known_trails
    assert not belief.possible_opponents

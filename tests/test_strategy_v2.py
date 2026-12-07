
import time

from src.models import Observation
from src.strategy_v2 import (
    SmartAgent,
    legal_observed_moves,
)

from sim.simulator import generate_game
from src.rules import make_observation


def test_legal_actions():

    for seed in range(30):

        state = generate_game(seed)

        obs = make_observation(
            state,
            "A",
        )

        agent = SmartAgent()

        action = agent.decide(obs)

        assert action.kind == "move"

        assert action.target in (
            legal_observed_moves(obs)
        )


def test_decision_time():

    for seed in range(30):

        state = generate_game(seed)

        obs = make_observation(
            state,
            "A",
        )

        agent = SmartAgent()

        start = time.perf_counter()

        agent.decide(obs)

        elapsed = time.perf_counter() - start

        assert elapsed < 2.3


def test_single_available_move():

    obs = Observation(
        turn=1,
        you="A",
        my_pos=(0, 0),
        opponent_pos=None,
        obstacles={(1, 0), (1, 1)},
        visible_cells={
            (r, c)
            for r in range(3)
            for c in range(3)
        },
        visible_trails=set(),
        has_bomb=False,
        bomb_pickup=False,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target == (0, 1)


def test_avoid_placed_bomb():

    obs = Observation(
        turn=5,
        you="A",
        my_pos=(4, 4),
        opponent_pos=(4, 6),
        obstacles=set(),
        visible_cells={
            (r, c)
            for r in range(2, 7)
            for c in range(2, 7)
        },
        visible_trails=set(),
        has_bomb=False,
        bomb_pickup=False,
        bomb_pos=(4, 5),
        bomb_placed_turn=4,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target != (4, 5)

    assert action.target in (
        legal_observed_moves(obs)
    )


def test_evaluation_runs():

    state = generate_game(42)

    obs = make_observation(
        state,
        "A",
    )

    agent = SmartAgent()

    agent.belief.update(obs)

    blocked = agent.belief.blocked_cells(obs)

    from src.timing import TimeBudget

    for move in legal_observed_moves(obs):

        score = agent.evaluate(
            move,
            obs,
            blocked,
            TimeBudget(),
        )

        assert isinstance(score, (int, float))

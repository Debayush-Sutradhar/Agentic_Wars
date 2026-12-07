
from dataclasses import replace

from src import config
from src.strategy import SmartAgent
from src.strategy_v2 import legal_observed_moves
from src.rules import make_observation
from sim.simulator import generate_game


def make_obs():

    return make_observation(
        generate_game(42),
        "A",
    )


def test_bomb_pickup_legal():

    obs = replace(
        make_obs(),
        bomb_pickup=True,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.kind == "move"

    assert action.target in legal_observed_moves(obs)

    assert agent.stats.search_errors == 0


def test_bomb_placement_disabled(monkeypatch):

    monkeypatch.setattr(
        config,
        "BOMB_PLACEMENT_ENABLED",
        False,
    )

    obs = replace(
        make_obs(),
        has_bomb=True,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.kind == "move"

    assert action.target in legal_observed_moves(obs)

    assert agent.stats.search_errors == 0


def test_active_bomb_avoided():

    obs = replace(
        make_obs(),
        bomb_pos=(4, 4),
        bomb_placed_turn=1,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target != (4, 4)

    assert action.target in legal_observed_moves(obs)

    assert agent.stats.search_errors == 0


def test_bomb_strategy_disabled(monkeypatch):

    monkeypatch.setattr(
        config,
        "BOMB_STRATEGY_ENABLED",
        False,
    )

    obs = replace(
        make_obs(),
        bomb_pickup=True,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target in legal_observed_moves(obs)

    assert agent.stats.search_errors == 0

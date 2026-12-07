
from dataclasses import replace

from src import config

from src.strategy import (
    SmartAgent,
    legal_observed_moves,
)

from src.rules import make_observation

from sim.simulator import generate_game


def make_obs(seed=42):

    state = generate_game(seed)

    return make_observation(
        state,
        "A",
    )


def test_legal_action(monkeypatch):

    monkeypatch.setattr(
        config,
        "SEARCH_MAX_DEPTH",
        1,
    )

    obs = make_obs()

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.kind == "move"

    assert action.target in (
        legal_observed_moves(obs)
    )


def test_search_used(monkeypatch):

    monkeypatch.setattr(
        config,
        "SEARCH_MAX_DEPTH",
        1,
    )

    obs = make_obs()

    agent = SmartAgent()

    agent.decide(obs)

    stats = agent.get_stats()

    assert stats["search_errors"] == 0

    assert stats["search_turns"] == 1

    assert stats["max_depth"] >= 1


def test_hidden_opponent_fallback():

    obs = replace(
        make_obs(),
        opponent_pos=None,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target in (
        legal_observed_moves(obs)
    )

    assert agent.stats.search_turns == 0

    assert agent.stats.fallback_turns == 1


def test_active_bomb_fallback():

    obs = replace(
        make_obs(),
        bomb_pos=(4, 4),
        bomb_placed_turn=1,
    )

    agent = SmartAgent()

    action = agent.decide(obs)

    assert action.target != (4, 4)

    assert agent.stats.search_turns == 0


def test_high_latency_fallback():

    obs = make_obs()

    agent = SmartAgent()

    action = agent.decide(
        obs,
        latency=10.0,
    )

    assert action.target in (
        legal_observed_moves(obs)
    )

    assert agent.stats.search_turns == 0


def test_search_disabled(monkeypatch):

    monkeypatch.setattr(
        config,
        "SEARCH_ENABLED",
        False,
    )

    agent = SmartAgent()

    obs = make_obs()

    action = agent.decide(obs)

    assert action.target in (
        legal_observed_moves(obs)
    )

    assert agent.stats.search_turns == 0


def test_search_exception(monkeypatch):

    def broken_search(*args, **kwargs):

        raise RuntimeError(
            "Simulated search failure"
        )

    monkeypatch.setattr(
        "src.strategy.iterative_deepening",
        broken_search,
    )

    agent = SmartAgent()

    obs = make_obs()

    action = agent.decide(obs)

    assert action.target in (
        legal_observed_moves(obs)
    )

    assert agent.stats.search_errors == 1

    assert agent.last_error is not None


def test_reset():

    agent = SmartAgent()

    agent.stats.turns = 10

    agent.stats.search_turns = 5

    agent.reset()

    assert agent.stats.turns == 0

    assert agent.stats.search_turns == 0


def test_multiple_boards(monkeypatch):

    monkeypatch.setattr(
        config,
        "SEARCH_MAX_DEPTH",
        1,
    )

    for seed in range(20):

        agent = SmartAgent()

        obs = make_obs(seed)

        action = agent.decide(obs)

        assert action.target in (
            legal_observed_moves(obs)
        )

        assert agent.stats.search_errors == 0


def test_decision_deadline():

    agent = SmartAgent()

    obs = make_obs()

    agent.decide(obs)

    assert (
        agent.stats.max_decision_time
        < config.HARD_DEADLINE
    )


def test_statistics(monkeypatch):

    monkeypatch.setattr(
        config,
        "SEARCH_MAX_DEPTH",
        1,
    )

    agent = SmartAgent()

    agent.decide(make_obs())

    stats = agent.get_stats()

    assert stats["turns"] == 1

    assert (
        stats["search_turns"]
        + stats["fallback_turns"]
        == stats["turns"]
    )

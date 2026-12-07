from src import config
from dataclasses import replace

from src.models import Action
from src.belief import BeliefTracker

from src.survival import (
    bomb_danger,
    survival_override,
)

from src.strategy_v2 import (
    legal_observed_moves,
)

from src.rules import make_observation
from sim.simulator import generate_game


def make_obs():

    return make_observation(
        generate_game(42),
        "A",
    )


def test_no_bomb():

    obs = make_obs()

    assert bomb_danger(obs) == set()


def test_bomb_danger(monkeypatch):

    monkeypatch.setattr(config, "BLAST_KILLS", True)
    obs = replace(
        make_obs(),
        turn=5,
        bomb_pos=(4, 4),
        bomb_placed_turn=3,
    )

    danger = bomb_danger(obs)

    assert len(danger) == 9

    assert (4, 4) in danger


def test_new_bomb():

    obs = replace(
        make_obs(),
        turn=4,
        bomb_pos=(4, 4),
        bomb_placed_turn=3,
    )

    assert bomb_danger(obs) == set()


def test_legal_survival_action():

    obs = make_obs()

    belief = BeliefTracker()

    belief.update(obs)

    moves = legal_observed_moves(obs)

    action = Action.move(moves[0])

    result = survival_override(
        obs,
        belief,
        action,
    )

    assert result.target in moves


def test_escape_bomb(monkeypatch):

    monkeypatch.setattr(config, "BLAST_KILLS", True)
    obs = replace(
        make_obs(),
        turn=5,
        bomb_pos=(4, 4),
        bomb_placed_turn=3,
    )

    belief = BeliefTracker()

    belief.update(obs)

    moves = legal_observed_moves(obs)

    danger = bomb_danger(obs)

    unsafe = [
        target
        for target in moves
        if target in danger
    ]

    safe = [
        target
        for target in moves
        if target not in danger
    ]

    assert unsafe
    assert safe

    action = Action.move(unsafe[0])

    result = survival_override(
        obs,
        belief,
        action,
    )

    assert result.target not in danger

    assert result.target in moves

def test_non_lethal_bomb(monkeypatch):

    monkeypatch.setattr(config, "BLAST_KILLS", False)

    obs = replace(
        make_obs(),
        turn=5,
        bomb_pos=(4, 4),
        bomb_placed_turn=3,
    )

    assert bomb_danger(obs) == set()
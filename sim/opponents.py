
import random

from src.models import Action, Observation, Pos
from src.rules import neighbours


def observed_blocked(obs: Observation) -> set[Pos]:

    blocked = obs.obstacles | obs.visible_trails

    if obs.opponent_pos is not None:
        blocked.add(obs.opponent_pos)

    if obs.bomb_pos is not None:
        blocked.add(obs.bomb_pos)

    return blocked


def available_moves(obs: Observation) -> list[Pos]:

    blocked = observed_blocked(obs)

    return [
        pos
        for pos in neighbours(obs.my_pos)
        if pos not in blocked
    ]


def random_bot(obs: Observation) -> Action:

    moves = available_moves(obs)

    if not moves:
        raise ValueError("No legal moves available")

    return Action.move(random.choice(moves))


def greedy_bot(obs: Observation) -> Action:

    moves = available_moves(obs)

    if not moves:
        raise ValueError("No legal moves available")

    blocked = observed_blocked(obs)
    blocked.add(obs.my_pos)

    best_move = moves[0]
    best_score = -1

    for move in moves:

        score = sum(
            1
            for pos in neighbours(move)
            if pos not in blocked
        )

        if score > best_score:
            best_score = score
            best_move = move

    return Action.move(best_move)

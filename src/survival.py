from src import config
from src.models import Action
from src.rules import neighbours, blast_area

from src.strategy_v2 import (
    reachable_area,
    mobility,
    legal_observed_moves,
)


def bomb_danger(obs):

    if not config.BLAST_KILLS:
        return set()

    if obs.bomb_pos is None:
        return set()

    if obs.bomb_placed_turn is None:
        return blast_area(obs.bomb_pos)

    age = obs.turn - obs.bomb_placed_turn

    if age >= 2:
        return blast_area(obs.bomb_pos)

    return set()


def survival_override(
    obs,
    belief,
    action,
):

    if action.kind != "move":

        return action

    moves = legal_observed_moves(obs)

    if not moves:

        return action

    danger = bomb_danger(obs)

    blocked = (
        obs.obstacles
        | obs.visible_trails
        | belief.known_trails
        | belief.my_trails
        | {obs.my_pos}
    )

    if obs.opponent_pos is not None:

        blocked.add(obs.opponent_pos)

    if obs.bomb_pos is not None:

        blocked.add(obs.bomb_pos)

    def score(target):

        future = blocked - {target}

        exits = mobility(
            target,
            future,
        )

        area = reachable_area(
            target,
            future,
        )

        value = area * 3.0 + exits * 5.0

        if target in danger:

            value -= 100000.0

        if exits == 0:

            value -= 50000.0

        elif exits == 1:

            value -= 25.0

        if obs.opponent_pos is not None:

            if target in neighbours(
                obs.opponent_pos
            ):

                value -= 35.0

        if target == action.target:

            value += 15.0

        return value

    if action.target not in moves:

        return Action.move(
            max(moves, key=score)
        )

    if action.target in danger:

        safe_moves = [
            target
            for target in moves
            if target not in danger
        ]

        if safe_moves:

            return Action.move(
                max(safe_moves, key=score)
            )

    future = blocked - {action.target}

    if mobility(action.target, future) == 0:

        alternatives = [
            target
            for target in moves
            if target not in danger
            and mobility(
                target,
                blocked - {target},
            ) > 0
        ]

        if alternatives:

            return Action.move(
                max(alternatives, key=score)
            )

    return action


from collections import deque

from src import config
from src.models import Action, Observation, Pos
from src.rules import neighbours
from src.belief import BeliefTracker
from src.timing import TimeBudget

from src.territory import (
    voronoi_territory,
    is_separated,
)

from src.chokepoint import articulation_points
from src.endgame import estimate_longest_path


def flood_fill(
    start: Pos,
    blocked: set[Pos],
) -> set[Pos]:

    if start in blocked:
        return set()

    visited = {start}
    queue = deque([start])

    while queue:

        current = queue.popleft()

        for pos in neighbours(current):

            if pos in visited:
                continue

            if pos in blocked:
                continue

            visited.add(pos)
            queue.append(pos)

    return visited


def reachable_area(
    start: Pos,
    blocked: set[Pos],
) -> int:

    return len(flood_fill(start, blocked))


def mobility(
    pos: Pos,
    blocked: set[Pos],
) -> int:

    return sum(
        1
        for target in neighbours(pos)
        if target not in blocked
    )


def legal_observed_moves(
    obs: Observation,
) -> list[Pos]:

    blocked = obs.obstacles | obs.visible_trails

    if obs.opponent_pos is not None:
        blocked.add(obs.opponent_pos)

    if obs.bomb_pos is not None:
        blocked.add(obs.bomb_pos)

    return [
        pos
        for pos in neighbours(obs.my_pos)
        if pos not in blocked
    ]


def safe_fallback(
    obs: Observation,
    blocked: set[Pos],
) -> Action:

    moves = legal_observed_moves(obs)

    if not moves:
        raise ValueError("No legal moves available")

    future_blocked = blocked | {obs.my_pos}

    best_move = max(
        moves,
        key=lambda move: (
            reachable_area(
                move,
                future_blocked,
            ),
            mobility(
                move,
                future_blocked,
            ),
        ),
    )

    return Action.move(best_move)


class SmartAgent:

    def __init__(self):

        self.belief = BeliefTracker()

    def reset(self):

        self.belief.reset()

    def evaluate(
        self,
        move: Pos,
        obs: Observation,
        blocked: set[Pos],
        budget: TimeBudget,
    ) -> float:

        future_blocked = (
            blocked | {obs.my_pos}
        ) - {move}

        exits = mobility(
            move,
            future_blocked,
        )

        if exits == 0:
            return -config.DEAD_END_PENALTY

        region = flood_fill(
            move,
            future_blocked,
        )

        area = len(region)

        uncertainty = sum(
            self.belief.uncertainty(pos)
            for pos in region
        )

        score = (
            area * config.AREA_WEIGHT
            + exits * config.MOBILITY_WEIGHT
            - uncertainty * config.UNCERTAINTY_WEIGHT
        )

        if exits == 1:

            score -= config.SINGLE_EXIT_PENALTY

        opponent = obs.opponent_pos

        if opponent is not None:

            my_area, opp_area, contested = (
                voronoi_territory(
                    move,
                    opponent,
                    future_blocked,
                )
            )

            score += (
                my_area - opp_area
            ) * config.TERRITORY_WEIGHT

            score += contested * 0.25

            opponent_blocked = (
                future_blocked - {opponent}
            ) | {move}

            opponent_exits = mobility(
                opponent,
                opponent_blocked,
            )

            score -= opponent_exits * 2.0

            if move in neighbours(opponent):

                score -= config.COLLISION_PENALTY

            separated = is_separated(
                move,
                opponent,
                future_blocked,
            )

            if separated and obs.bomb_pos is None:

                if not budget.soft_expired():

                    length = estimate_longest_path(
                        move,
                        future_blocked,
                        attempts=config.ENDGAME_ATTEMPTS,
                        budget=budget,
                    )

                    score += (
                        length * config.ENDGAME_WEIGHT
                    )

        else:

            possible_opponents = (
                self.belief.possible_opponents
            )

            if possible_opponents:

                collision_risk = sum(
                    1
                    for pos in possible_opponents
                    if move in neighbours(pos)
                ) / len(possible_opponents)

                score -= (
                    collision_risk
                    * config.COLLISION_PENALTY
                )

        if not budget.soft_expired():

            points = articulation_points(
                future_blocked,
            )

            if move in points:

                remaining = future_blocked | {move}

                branch_sizes = [
                    reachable_area(target, remaining)
                    for target in neighbours(move)
                    if target not in remaining
                ]

                if branch_sizes:

                    lost_area = max(
                        0,
                        area - 1 - max(branch_sizes),
                    )

                    score -= (
                        lost_area
                        * config.CHOKEPOINT_WEIGHT
                    )

        return score

    def decide(
        self,
        obs: Observation,
        latency: float = 0.0,
    ) -> Action:

        budget = TimeBudget(latency)

        if obs.turn == 1:
            self.reset()

        visible_blocked = (
            obs.obstacles | obs.visible_trails
        )

        if obs.opponent_pos is not None:
            visible_blocked.add(obs.opponent_pos)

        if obs.bomb_pos is not None:
            visible_blocked.add(obs.bomb_pos)

        fallback = safe_fallback(
            obs,
            visible_blocked,
        )

        try:

            self.belief.update(obs)

            blocked = self.belief.blocked_cells(obs)

            moves = legal_observed_moves(obs)

            best_action = fallback
            best_score = float("-inf")

            for move in moves:

                if budget.soft_expired():
                    break

                score = self.evaluate(
                    move,
                    obs,
                    blocked,
                    budget,
                )

                if budget.soft_expired():
                    break

                if score > best_score:

                    best_score = score
                    best_action = Action.move(move)

            return best_action

        except Exception:

            return fallback

    def __call__(
        self,
        obs: Observation,
    ) -> Action:

        return self.decide(obs)

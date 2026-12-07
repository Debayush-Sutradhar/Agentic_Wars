
from collections import deque

from src.models import Action, Observation, Pos
from src.rules import neighbours
from src.belief import BeliefTracker
from src.timing import TimeBudget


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
            reachable_area(move, future_blocked),
            mobility(move, future_blocked),
        ),
    )

    return Action.move(best_move)


class SmartAgent:

    def __init__(self):

        self.belief = BeliefTracker()

    def reset(self) -> None:

        self.belief.reset()

    def evaluate(
        self,
        move: Pos,
        obs: Observation,
        blocked: set[Pos],
    ) -> float:

        future_blocked = blocked | {obs.my_pos}

        exits = mobility(
            move,
            future_blocked,
        )

        if exits == 0:
            return -100000.0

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
            area * 10.0
            + exits * 2.0
            - uncertainty * 2.0
        )

        if exits == 1:
            score -= 12.0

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

            best_action = fallback
            best_score = float("-inf")

            moves = legal_observed_moves(obs)

            for move in moves:

                if budget.soft_expired():
                    break

                score = self.evaluate(
                    move,
                    obs,
                    blocked,
                )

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

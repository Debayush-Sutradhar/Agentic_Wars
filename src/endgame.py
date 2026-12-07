
from src.models import Pos
from src.rules import neighbours
from src.territory import distance_map
from src.timing import TimeBudget


def onward_degree(
    pos: Pos,
    blocked: set[Pos],
) -> int:

    return sum(
        1
        for target in neighbours(pos)
        if target not in blocked
    )


def greedy_path_length(
    start: Pos,
    blocked: set[Pos],
    variant: int = 0,
    budget: TimeBudget | None = None,
) -> int:

    if start in blocked:
        return 0

    occupied = set(blocked)

    current = start
    length = 1

    while True:

        if budget is not None:
            if budget.soft_expired():
                break

        occupied.add(current)

        moves = [
            target
            for target in neighbours(current)
            if target not in occupied
        ]

        if not moves:
            break

        def move_score(target):

            degree = onward_degree(
                target,
                occupied,
            )

            area = len(
                distance_map(
                    target,
                    occupied,
                )
            )

            r, c = target

            if variant % 4 == 0:
                tie = (r, c)

            elif variant % 4 == 1:
                tie = (-r, -c)

            elif variant % 4 == 2:
                tie = (c, -r)

            else:
                tie = (-c, r)

            dead_end = int(degree == 0)

            if variant < 4:

                return (
                    dead_end,
                    degree,
                    -area,
                    tie,
                )

            return (
                dead_end,
                -area,
                degree,
                tie,
            )

        current = min(
            moves,
            key=move_score,
        )

        length += 1

    return length


def estimate_longest_path(
    start: Pos,
    blocked: set[Pos],
    attempts: int = 8,
    budget: TimeBudget | None = None,
) -> int:

    if start in blocked:
        return 0

    if budget is not None:
        if budget.soft_expired():
            return 1

    upper_bound = len(
        distance_map(
            start,
            blocked,
        )
    )

    best = 1

    for variant in range(attempts):

        if budget is not None:
            if budget.soft_expired():
                break

        length = greedy_path_length(
            start,
            blocked,
            variant,
            budget,
        )

        if length > best:
            best = length

        if best == upper_bound:
            break

    return best


def endgame_score(
    my_pos: Pos,
    opp_pos: Pos,
    blocked: set[Pos],
    budget: TimeBudget | None = None,
) -> float:

    base = blocked - {my_pos, opp_pos}

    my_length = estimate_longest_path(
        my_pos,
        base | {opp_pos},
        budget=budget,
    )

    opp_length = estimate_longest_path(
        opp_pos,
        base | {my_pos},
        budget=budget,
    )

    return float(my_length - opp_length)

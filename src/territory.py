
from collections import deque

from src.models import Pos
from src.rules import neighbours


def distance_map(
    start: Pos,
    blocked: set[Pos],
) -> dict[Pos, int]:

    if start in blocked:
        return {}

    distances = {start: 0}
    queue = deque([start])

    while queue:

        current = queue.popleft()

        for target in neighbours(current):

            if target in blocked:
                continue

            if target in distances:
                continue

            distances[target] = distances[current] + 1

            queue.append(target)

    return distances


def voronoi_territory(
    my_pos: Pos,
    opp_pos: Pos,
    blocked: set[Pos],
) -> tuple[int, int, int]:

    my_distances = distance_map(
        my_pos,
        (blocked - {my_pos}) | {opp_pos},
    )

    opp_distances = distance_map(
        opp_pos,
        (blocked - {opp_pos}) | {my_pos},
    )

    my_area = 0
    opp_area = 0
    contested = 0

    all_cells = (
        set(my_distances)
        | set(opp_distances)
    )

    for pos in all_cells:

        my_distance = my_distances.get(
            pos,
            float("inf"),
        )

        opp_distance = opp_distances.get(
            pos,
            float("inf"),
        )

        if my_distance < opp_distance:
            my_area += 1

        elif opp_distance < my_distance:
            opp_area += 1

        else:
            contested += 1

    return my_area, opp_area, contested


def territory_score(
    my_pos: Pos,
    opp_pos: Pos,
    blocked: set[Pos],
) -> float:

    my_area, opp_area, contested = voronoi_territory(
        my_pos,
        opp_pos,
        blocked,
    )

    return (
        my_area * 2.0
        - opp_area * 2.0
        + contested * 0.25
    )


def is_separated(
    my_pos: Pos,
    opp_pos: Pos,
    blocked: set[Pos],
) -> bool:

    distances = distance_map(
        my_pos,
        blocked - {my_pos, opp_pos},
    )

    return opp_pos not in distances

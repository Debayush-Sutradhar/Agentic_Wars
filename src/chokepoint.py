
from src.config import BOARD_SIZE
from src.models import Pos
from src.rules import neighbours
from src.territory import distance_map


def articulation_points(
    blocked: set[Pos],
) -> set[Pos]:

    discovery = {}
    low = {}
    parent = {}
    points = set()
    timer = 0

    def dfs(current):

        nonlocal timer

        discovery[current] = timer
        low[current] = timer

        timer += 1
        children = 0

        for target in neighbours(current):

            if target in blocked:
                continue

            if target not in discovery:

                parent[target] = current
                children += 1

                dfs(target)

                low[current] = min(
                    low[current],
                    low[target],
                )

                if current not in parent:

                    if children > 1:
                        points.add(current)

                elif low[target] >= discovery[current]:

                    points.add(current)

            elif parent.get(current) != target:

                low[current] = min(
                    low[current],
                    discovery[target],
                )

    for r in range(BOARD_SIZE):

        for c in range(BOARD_SIZE):

            pos = (r, c)

            if pos in blocked:
                continue

            if pos not in discovery:
                dfs(pos)

    return points


def region_sizes_after_block(
    point: Pos,
    blocked: set[Pos],
) -> list[int]:

    if point in blocked:
        return []

    new_blocked = blocked | {point}

    visited = set()
    sizes = []

    for r in range(BOARD_SIZE):

        for c in range(BOARD_SIZE):

            pos = (r, c)

            if pos in new_blocked:
                continue

            if pos in visited:
                continue

            region = distance_map(
                pos,
                new_blocked,
            )

            visited.update(region)

            sizes.append(len(region))

    return sorted(sizes, reverse=True)


def chokepoint_impact(
    point: Pos,
    my_pos: Pos,
    opp_pos: Pos,
    blocked: set[Pos],
) -> float:

    if point in blocked:
        return 0.0

    if point == my_pos or point == opp_pos:
        return 0.0

    blocked = blocked - {my_pos, opp_pos}

    my_before = len(
        distance_map(
            my_pos,
            blocked | {opp_pos},
        )
    )

    opp_before = len(
        distance_map(
            opp_pos,
            blocked | {my_pos},
        )
    )

    new_blocked = blocked | {point}

    my_after = len(
        distance_map(
            my_pos,
            new_blocked | {opp_pos},
        )
    )

    opp_after = len(
        distance_map(
            opp_pos,
            new_blocked | {my_pos},
        )
    )

    my_loss = my_before - my_after
    opp_loss = opp_before - opp_after

    return float(opp_loss - my_loss)

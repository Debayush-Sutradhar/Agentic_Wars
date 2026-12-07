
from src.iterative_search import (
    iterative_deepening,
)

from src.search_state import SearchState
from src.timing import TimeBudget

from src.bitboard import (
    pos_to_index,
    index_to_pos,
    positions_to_mask,
)


def benchmark(name, state, latency=0.0):

    result = iterative_deepening(
        state,
        TimeBudget(latency=latency),
        max_depth=6,
    )

    print("=" * 50)

    print("Scenario:", name)
    print("Network latency:", latency)

    print("Completed depth:", result.depth)
    print("Nodes:", result.nodes)
    print("Cutoffs:", result.cutoffs)
    print("Pruned branches:", result.pruned)

    print("Score:", result.score)
    print("Timed out:", result.timed_out)

    if result.move is not None:

        print(
            "Selected move:",
            index_to_pos(result.move),
        )

    print(
        "Elapsed:",
        round(result.elapsed, 6),
        "seconds",
    )

    if result.elapsed > 0:

        print(
            "Nodes per second:",
            int(
                result.nodes
                / result.elapsed
            ),
        )


def main():

    opening = SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )

    midgame = SearchState(
        my_pos=pos_to_index((3, 3)),
        opp_pos=pos_to_index((5, 5)),
        obstacles=positions_to_mask({
            (2, 2),
            (6, 6),
        }),
        trails=positions_to_mask({
            (4, 3),
            (4, 4),
            (4, 5),
            (3, 4),
            (5, 4),
            (2, 3),
            (6, 5),
        }),
        turn=8,
    )

    free = {
        (0, 0),
        (0, 1),
        (0, 2),
        (1, 0),
        (1, 1),
        (8, 8),
        (8, 7),
        (8, 6),
        (7, 8),
        (7, 7),
    }

    blocked = {
        (r, c)
        for r in range(9)
        for c in range(9)
        if (r, c) not in free
    }

    endgame = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask(blocked),
        trails=0,
        turn=30,
    )

    benchmark("Opening", opening)

    benchmark("Midgame", midgame)

    benchmark("Endgame", endgame)

    benchmark(
        "High latency opening",
        opening,
        latency=1.5,
    )

    benchmark(
        "Expired budget",
        opening,
        latency=10.0,
    )


if __name__ == "__main__":

    main()

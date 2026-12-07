
import time

from src.search import search_best_move

from src.search_basic import (
    search_best_move as basic_search,
)

from src.search_state import SearchState
from src.bitboard import pos_to_index
from src.timing import TimeBudget


def run_search(function, state, depth):

    start = time.perf_counter()

    result = function(
        state,
        depth,
        TimeBudget(),
    )

    elapsed = time.perf_counter() - start

    return result, elapsed


def main():

    state = SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )

    for depth in range(1, 4):

        basic, basic_time = run_search(
            basic_search,
            state,
            depth,
        )

        optimized, optimized_time = run_search(
            search_best_move,
            state,
            depth,
        )

        print("=" * 50)

        print("Search depth:", depth)

        print("\nBasic search")

        print("Completed:", basic.completed)
        print("Nodes:", basic.nodes)
        print("Score:", basic.score)
        print("Time:", round(basic_time, 6))

        print("\nOptimized search")

        print("Completed:", optimized.completed)
        print("Nodes:", optimized.nodes)
        print("Score:", optimized.score)
        print("Time:", round(optimized_time, 6))
        print("Cutoffs:", optimized.cutoffs)
        print("Branches pruned:", optimized.pruned)

        if basic.completed and optimized.completed:

            reduction = (
                1 - optimized.nodes / basic.nodes
            ) * 100

            speedup = basic_time / optimized_time

            print(
                "\nNode reduction:",
                round(reduction, 2),
                "%",
            )

            print(
                "Speedup:",
                round(speedup, 2),
                "x",
            )

            print(
                "Scores match:",
                basic.score == optimized.score,
            )

        else:

            print(
                "\nIncomplete search."
            )

            print(
                "Direct speedup comparison skipped."
            )


if __name__ == "__main__":

    main()

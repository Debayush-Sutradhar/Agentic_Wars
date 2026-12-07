
import time

from src.search import search_best_move
from src.search_state import SearchState
from src.timing import TimeBudget

from src.bitboard import (
    pos_to_index,
    index_to_pos,
)


def main():

    state = SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )

    for depth in range(1, 4):

        start = time.perf_counter()

        result = search_best_move(
            state,
            depth,
            TimeBudget(),
        )

        elapsed = time.perf_counter() - start

        print("=" * 45)

        print("Requested depth:", depth)
        print("Completed depth:", result.depth)
        print("Completed:", result.completed)
        print("Nodes:", result.nodes)
        print("Score:", result.score)

        if result.move is not None:

            print(
                "Move:",
                index_to_pos(result.move),
            )

        print(
            "Time:",
            round(elapsed, 6),
            "seconds",
        )

        if elapsed > 0:

            print(
                "Nodes per second:",
                int(result.nodes / elapsed),
            )


if __name__ == "__main__":

    main()

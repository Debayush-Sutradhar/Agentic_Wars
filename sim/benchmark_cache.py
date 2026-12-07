
import time

from src.search import search_best_move
from src.search_state import SearchState
from src.transposition import TranspositionTable

from src.bitboard import pos_to_index
from src.timing import TimeBudget


def benchmark(state, depth, enabled, table=None):

    start = time.perf_counter()

    result = search_best_move(
        state,
        depth,
        TimeBudget(),
        table=table,
        use_cache=enabled,
    )

    elapsed = time.perf_counter() - start

    print("Cache enabled:", enabled)
    print("Completed:", result.completed)
    print("Depth:", result.depth)
    print("Score:", result.score)
    print("Nodes:", result.nodes)
    print("Cache hits:", result.cache_hits)
    print("Time:", round(elapsed, 6))

    return result, elapsed


def main():

    state = SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )

    for depth in range(1, 4):

        print("=" * 50)

        print("Requested depth:", depth)

        table = TranspositionTable()

        print("\nUncached search")

        uncached, t1 = benchmark(
            state,
            depth,
            False,
        )

        print("\nCold cache search")

        cached, t2 = benchmark(
            state,
            depth,
            True,
            table,
        )

        print("\nWarm cache search")

        repeated, t3 = benchmark(
            state,
            depth,
            True,
            table,
        )

        print("\nCache statistics")

        print("Entries:", table.size())
        print("Hits:", table.hits)
        print("Misses:", table.misses)
        print("Evictions:", table.evictions)

        print(
            "Hit rate:",
            round(table.hit_rate() * 100, 2),
            "%",
        )

        if uncached.completed and cached.completed:

            print(
                "Scores match:",
                uncached.score == cached.score,
            )

            print(
                "Cold cache speedup:",
                round(t1 / t2, 2),
                "x",
            )

        if uncached.completed and repeated.completed:

            print(
                "Warm cache speedup:",
                round(t1 / t3, 2),
                "x",
            )


if __name__ == "__main__":

    main()

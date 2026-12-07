
import argparse
import random
import time

from src import config

from src.strategy import SmartAgent as AgentV3
from src.strategy_v2 import SmartAgent as AgentV2
from src.strategy_v1 import SmartAgent as AgentV1

from sim.simulator import run_game

from sim.opponents import (
    random_bot,
    greedy_bot,
    flood_fill_bot,
    bomb_rusher_bot,
)


def benchmark(
    name,
    opponent_factory,
    games,
    seed,
):

    wins = 0
    losses = 0
    draws = 0

    total_turns = 0

    search_turns = 0
    fallback_turns = 0
    search_errors = 0
    search_timeouts = 0

    total_nodes = 0
    total_depth = 0
    total_cache_hits = 0
    total_cutoffs = 0

    max_depth = 0
    max_time = 0.0

    slow_matches = 0

    reasons = {}

    start = time.perf_counter()

    print("\n" + "=" * 55)

    print("Opponent:", name)
    print("Games:", games)
    print("Budget:", config.SEARCH_TIME_LIMIT)

    print("=" * 55)

    for i in range(games):

        game_seed = seed + i // 2

        random.seed(game_seed)

        agent = AgentV3()

        opponent = opponent_factory()

        if i % 2 == 0:

            result = run_game(
                agent,
                opponent,
                seed=game_seed,
            )

            my_side = "A"

        else:

            result = run_game(
                opponent,
                agent,
                seed=game_seed,
            )

            my_side = "B"

        if result.winner == my_side:

            wins += 1

        elif result.winner == "draw":

            draws += 1

        else:

            losses += 1

        reasons[result.reason] = (
            reasons.get(result.reason, 0) + 1
        )

        total_turns += result.turns

        stats = agent.get_stats()

        search_turns += stats["search_turns"]

        fallback_turns += stats["fallback_turns"]

        search_errors += stats["search_errors"]

        search_timeouts += stats["search_timeouts"]

        total_nodes += stats["total_nodes"]

        total_cache_hits += stats["total_cache_hits"]

        total_cutoffs += stats["total_cutoffs"]

        total_depth += agent.stats.total_depth

        max_depth = max(
            max_depth,
            stats["max_depth"],
        )

        max_time = max(
            max_time,
            stats["max_decision_time"],
        )

        if (
            stats["max_decision_time"]
            >= config.HARD_DEADLINE
        ):

            slow_matches += 1

        if stats["last_error"] is not None:

            print(
                "Search error:",
                stats["last_error"],
            )

        if (i + 1) % 10 == 0 or i + 1 == games:

            rate = wins / (i + 1) * 100

            print(
                f"Progress: {i + 1}/{games}"
                f" | Win rate: {rate:.2f}%"
            )

    elapsed = time.perf_counter() - start

    total_decisions = (
        search_turns + fallback_turns
    )

    average_depth = 0.0

    if search_turns > 0:

        average_depth = (
            total_depth / search_turns
        )

    search_usage = 0.0

    if total_decisions > 0:

        search_usage = (
            search_turns
            / total_decisions
            * 100
        )

    print("\nFINAL RESULTS")

    print("-" * 55)

    print("Opponent:", name)
    print("Wins:", wins)
    print("Losses:", losses)
    print("Draws:", draws)

    print(
        "Win rate:",
        round(wins / games * 100, 2),
        "%",
    )

    print(
        "Average turns:",
        round(total_turns / games, 2),
    )

    print("\nSEARCH STATISTICS")

    print("Search turns:", search_turns)
    print("Fallback turns:", fallback_turns)

    print(
        "Search usage:",
        round(search_usage, 2),
        "%",
    )

    print("Search errors:", search_errors)
    print("Search timeouts:", search_timeouts)

    print("Total nodes:", total_nodes)
    print("Total cutoffs:", total_cutoffs)
    print("Total cache hits:", total_cache_hits)

    print(
        "Average search depth:",
        round(average_depth, 2),
    )

    print("Maximum depth:", max_depth)

    print("\nTIMING STATISTICS")

    print(
        "Maximum decision time:",
        round(max_time, 6),
        "seconds",
    )

    print("Slow matches:", slow_matches)

    print(
        "Total runtime:",
        round(elapsed, 2),
        "seconds",
    )

    print("Match end reasons:", reasons)

    return {
        "opponent": name,
        "wins": wins,
        "losses": losses,
        "draws": draws,
        "win_rate": wins / games * 100,
        "search_errors": search_errors,
        "max_time": max_time,
        "average_depth": average_depth,
        "search_usage": search_usage,
        "runtime": elapsed,
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--games",
        type=int,
        default=100,
    )

    parser.add_argument(
        "--budget",
        type=float,
        default=0.1,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    parser.add_argument(
        "--depth",
        type=int,
        default=6,
    )

    parser.add_argument(
        "--opponent",
        choices=[
            "random",
            "greedy",
            "flood",
            "bomb",
            "v1",
            "v2",
            "all",
        ],
        default="all",
    )

    args = parser.parse_args()

    if args.games < 1:

        parser.error(
            "Games must be positive"
        )

    if not 0 < args.budget <= 1.5:

        parser.error(
            "Budget must be between 0 and 1.5"
        )

    if args.depth < 1:

        parser.error(
            "Depth must be positive"
        )

    config.SEARCH_TIME_LIMIT = args.budget

    config.SEARCH_MAX_DEPTH = args.depth

    opponents = {
        "random": lambda: random_bot,
        "greedy": lambda: greedy_bot,
        "flood": lambda: flood_fill_bot,
        "bomb": lambda: bomb_rusher_bot,
        "v1": AgentV1,
        "v2": AgentV2,
    }

    results = []

    for name, factory in opponents.items():

        if (
            args.opponent != "all"
            and args.opponent != name
        ):

            continue

        result = benchmark(
            name,
            factory,
            args.games,
            args.seed,
        )

        results.append(result)

    print("\n" + "=" * 65)

    print("OVERALL BENCHMARK SUMMARY")

    print("=" * 65)

    for result in results:

        print(
            f"{result['opponent']:10}"
            f" | Win: {result['win_rate']:6.2f}%"
            f" | Depth: {result['average_depth']:.2f}"
            f" | Time: {result['max_time']:.4f}s"
        )

    total_wins = sum(
        r["wins"] for r in results
    )

    total_games = sum(
        r["wins"] + r["losses"] + r["draws"]
        for r in results
    )

    print(
        "\nOverall win rate:",
        round(total_wins / total_games * 100, 2),
        "%",
    )

    print(
        "Total search errors:",
        sum(r["search_errors"] for r in results),
    )

    print(
        "Maximum decision time:",
        round(
            max(r["max_time"] for r in results),
            6,
        ),
        "seconds",
    )

    print(
        "Total runtime:",
        round(
            sum(r["runtime"] for r in results),
            2,
        ),
        "seconds",
    )


if __name__ == "__main__":

    main()


import argparse
import random
import time

from sim.simulator import Agent, run_game
from sim.opponents import (
    random_bot,
    greedy_bot,
    flood_fill_bot,
    bomb_rusher_bot,
)

from src.strategy import SmartAgent


def tournament(
    agent_a: Agent,
    agent_b: Agent,
    games: int = 1000,
    seed: int = 42,
) -> None:

    random.seed(seed)

    wins = 0
    losses = 0
    draws = 0
    total_turns = 0
    max_time = 0.0

    start = time.perf_counter()

    for i in range(games):

        swapped = i % 2 == 1

        if swapped:
            result = run_game(
                agent_b,
                agent_a,
                seed=seed + i // 2,
            )
            our_side = "B"
        else:
            result = run_game(
                agent_a,
                agent_b,
                seed=seed + i // 2,
            )
            our_side = "A"

        if result.winner == our_side:
            wins += 1
        elif result.winner == "draw":
            draws += 1
        else:
            losses += 1

        total_turns += result.turns

        max_time = max(
            max_time,
            result.max_decision_time,
        )

    elapsed = time.perf_counter() - start

    print("\nTOURNAMENT RESULTS")
    print("-" * 35)
    print(f"Games played: {games}")
    print(f"Wins: {wins}")
    print(f"Losses: {losses}")
    print(f"Draws: {draws}")
    print(f"Win rate: {wins / games * 100:.2f}%")
    print(f"Average turns: {total_turns / games:.2f}")
    print(f"Max decision time: {max_time:.6f}s")
    print(f"Total runtime: {elapsed:.2f}s")
 
if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--games",
        type=int,
        default=1000,
    )

    parser.add_argument(
        "--opponent",
        choices=[
            "random",
            "greedy",
            "flood",
            "bomb",
            "all",
        ],
        default="all",
    )

    args = parser.parse_args()

    if args.games <= 0:
        parser.error("--games must be positive")

    opponents = {
        "random": random_bot,
        "greedy": greedy_bot,
        "flood": flood_fill_bot,
        "bomb": bomb_rusher_bot,
    }

    if args.opponent == "all":
        selected = opponents
    else:
        selected = {
            args.opponent: opponents[args.opponent]
        }

    for name, opponent in selected.items():

        print("\nSMART AGENT VS", name.upper())

        tournament(
            SmartAgent(),
            opponent,
            games=args.games,
        )



import argparse

from src.strategy_v1 import SmartAgent as AgentV1
from src.strategy import SmartAgent as AgentV2
from sim.tournament import tournament


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--games",
        type=int,
        default=100,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    args = parser.parse_args()

    v1 = AgentV1()
    v2 = AgentV2()

    print("=" * 50)
    print("VERSION 2 VS VERSION 1")
    print("=" * 50)

    print("Agent A: Version 2")
    print("Agent B: Version 1")
    print("Total games:", args.games)

    tournament(
        v2,
        v1,
        games=args.games,
        seed=args.seed,
    )


if __name__ == "__main__":

    main()

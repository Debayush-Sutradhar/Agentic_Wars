from __future__ import annotations

import time
from typing import Any

from dotenv import load_dotenv

from client import (
    Action,
    EndInfo,
    StartInfo,
    TurnState,
    move,
    place_bomb,
    run_agent,
)

from src.models import Observation

from src.strategy import (
    SmartAgent,
    reachable_area,
    mobility,
)

load_dotenv()

tournament_state: dict[str, Any] = {
    "matches": 0,
    "wins": 0,
    "draws": 0,
    "losses": 0,
}


def setup_match(
    start: StartInfo,
    tournament_state: dict[str, Any],
) -> dict[str, Any]:

    return {
        "match_id": start.match_id,
        "you": start.you,
        "agent": SmartAgent(),
        "max_time": 0.0,
        "fallbacks": 0,
    }



def convert_observation(state: TurnState) -> Observation:

    visible_cells = {
        (r, c)
        for r in range(state.board.size)
        for c in range(state.board.size)
        if state.board.in_vision(r, c)
    }

    return Observation(
        turn=state.t,
        you=state.board.you,
        my_pos=state.pos,
        opponent_pos=state.opp,
        obstacles=set(state.board.obstacles),
        visible_cells=visible_cells,
        visible_trails=set(state.trails),
        bomb_pickup=state.pickup,
        has_bomb=state.has_bomb,
        bomb_pos=(
            state.placed.pos
            if state.placed is not None
            else None
        ),
        bomb_placed_turn=(
            state.placed.pt
            if state.placed is not None
            else None
        ),
    )



def fallback_action(state: TurnState) -> Action:

    legal = [
        direction
        for direction in state.board.legal_moves()
        if (
            state.placed is None
            or state.board.simulate_move(direction)
            != state.placed.pos
        )
    ]

    if not legal:

        if state.has_bomb:
            return place_bomb(5)

        return move("N")

    blocked = (
        set(state.board.obstacles)
        | set(state.board.trails)
        | {state.pos}
    )

    if state.opp is not None:
        blocked.add(state.opp)

    if state.placed is not None:
        blocked.add(state.placed.pos)

    best_direction = legal[0]
    best_score = float("-inf")

    for direction in legal:

        target = state.board.simulate_move(direction)

        if target is None:
            continue

        if target in blocked:
            continue

        area = reachable_area(target, blocked)
        exits = mobility(target, blocked)

        score = area * 10 + exits * 2

        if exits == 0:
            score -= 100000

        if score > best_score:
            best_score = score
            best_direction = direction

    return move(best_direction)


def on_turn(
    state: TurnState,
    match_state: dict[str, Any],
    tournament_state: dict[str, Any],
) -> Action:

    start = time.perf_counter()

    try:

        obs = convert_observation(state)

        agent = match_state["agent"]

        chosen = agent.decide(obs)
        if chosen.kind == "place_bomb":

            if (
                state.has_bomb
                and state.placed is None
                and chosen.countdown in (2, 3, 4, 5)
            ):

                elapsed = time.perf_counter() - start

                match_state["max_time"] = max(
                    match_state["max_time"],
                    elapsed,
                )

                return place_bomb(chosen.countdown)

            match_state["fallbacks"] += 1

            return fallback_action(state)

        target = chosen.target

        for direction in state.board.legal_moves():

            destination = state.board.simulate_move(
                direction
            )

            if destination == target:

                elapsed = time.perf_counter() - start

                match_state["max_time"] = max(
                    match_state["max_time"],
                    elapsed,
                )

                return move(direction)

        match_state["fallbacks"] += 1

        return fallback_action(state)

    except Exception as exc:

        match_state["fallbacks"] += 1

        if match_state["fallbacks"] <= 3:
            print(f"[agent] Fallback: {exc}")

        return fallback_action(state)


def on_match_end(
    end: EndInfo,
    match_state: dict[str, Any],
    tournament_state: dict[str, Any],
) -> None:

    tournament_state["matches"] += 1

    if end.is_draw:
        tournament_state["draws"] += 1

    elif end.is_win:
        tournament_state["wins"] += 1

    else:
        tournament_state["losses"] += 1

    matches = tournament_state["matches"]
    wins = tournament_state["wins"]
    losses = tournament_state["losses"]
    draws = tournament_state["draws"]

    print("\nAGENT PERFORMANCE")
    print("-" * 35)
    print(f"Matches: {matches}")
    print(f"Wins: {wins}")
    print(f"Losses: {losses}")
    print(f"Draws: {draws}")
    print(f"Win rate: {wins / matches * 100:.2f}%")

    if match_state is not None:

        print(
            f"Max decision time: "
            f"{match_state['max_time']:.6f}s"
        )

        print(
            f"Fallbacks: "
            f"{match_state['fallbacks']}"
        )


if __name__ == "__main__":

    run_agent(
        setup_match,
        on_turn,
        on_match_end,
        tournament_state,
    )


import random
import time

from dataclasses import dataclass
from typing import Callable

from src import config
from src.models import (
    Action,
    GameState,
    Observation,
    Player,
    PlayerId,
    Pos,
    Result,
)
from src.rules import (
    start_turn,
    resolve_turn,
    make_observation,
    is_legal_action,
)

Agent = Callable[[Observation], Action]


@dataclass
class MatchResult:
    winner: Result
    turns: int
    reason: str
    max_decision_time: float


def generate_game(seed: int | None = None) -> GameState:

    rng = random.Random(seed)

    players = {
        "A": Player((4, 3)),
        "B": Player((4, 5)),
    }

    reserved = {
        (4, 3),
        (4, 4),
        (4, 5),
    }

    obstacles: set[Pos] = set()

    count = rng.choice((2, 4, 6))

    while len(obstacles) < count:

        r = rng.randrange(config.BOARD_SIZE)
        c = rng.randrange(config.BOARD_SIZE)

        pos = (r, c)
        mirror = (r, config.BOARD_SIZE - 1 - c)

        if pos == mirror:
            continue

        if pos in reserved or mirror in reserved:
            continue

        if pos in obstacles or mirror in obstacles:
            continue

        obstacles.add(pos)
        obstacles.add(mirror)

    state = GameState(
        players=players,
        obstacles=obstacles,
        bomb_spawn_turn=rng.randint(
            config.BOMB_SPAWN_MIN,
            config.BOMB_SPAWN_MAX,
        ),
    )

    start_turn(state)

    return state


def run_game(
    agent_a: Agent,
    agent_b: Agent,
    seed: int | None = None,
    max_turns: int = 200,
    blast_kills: bool = config.BLAST_KILLS,
) -> MatchResult:

    state = generate_game(seed)

    agents = {
        "A": agent_a,
        "B": agent_b,
    }

    max_time = 0.0
    turns = 0

    while not state.finished and turns < max_turns:

        actions: dict[PlayerId, Action] = {}
        failures: set[PlayerId] = set()

        for pid, agent in agents.items():

            observation = make_observation(state, pid)

            start = time.perf_counter()

            try:
                action = agent(observation)
            except Exception:
                failures.add(pid)
                continue

            elapsed = time.perf_counter() - start

            max_time = max(max_time, elapsed)

            if elapsed > config.TURN_TIME_LIMIT:
                failures.add(pid)
                continue

            if not is_legal_action(state, pid, action):
                failures.add(pid)
                continue

            actions[pid] = action

        if failures:

            if len(failures) == 2:
                winner = "draw"
            elif "A" in failures:
                winner = "B"
            else:
                winner = "A"

            return MatchResult(
                winner=winner,
                turns=turns,
                reason="Agent failure or timeout",
                max_decision_time=max_time,
            )

        state = resolve_turn(
            state,
            actions["A"],
            actions["B"],
            blast_kills=blast_kills,
        )

        turns += 1

    return MatchResult(
        winner=state.winner or "draw",
        turns=turns,
        reason=(
            "Game completed"
            if state.finished
            else "Turn limit reached"
        ),
        max_decision_time=max_time,
    )

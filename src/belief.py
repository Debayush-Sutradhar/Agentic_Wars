
from src import config

from src.models import Observation, Pos
from src.rules import neighbours, blast_area


class BeliefTracker:

    def __init__(self):

        self.reset()

    def reset(self) -> None:

        self.obstacles: set[Pos] = set()
        self.known_trails: set[Pos] = set()
        self.my_trails: set[Pos] = set()

        self.possible_opponents: set[Pos] = set()
        self.possibly_cleared: set[Pos] = set()

        self.last_seen: dict[Pos, int] = {}

        self.last_my_pos: Pos | None = None
        self.last_opponent_pos: Pos | None = None
        self.last_opponent_turn: int | None = None

        self.last_bomb_pos: Pos | None = None
        self.possible_blast_turns: set[int] = set()

        self.last_bomb_pickup = False
        self.opponent_may_have_bomb = False

        self.last_turn = 0

    def update(self, obs: Observation) -> None:

        if obs.turn < self.last_turn:
            self.reset()

        if obs.turn == self.last_turn:
            return

        steps = obs.turn - self.last_turn

        self.obstacles = set(obs.obstacles)

        if (
            self.last_my_pos is not None
            and self.last_my_pos != obs.my_pos
        ):
            self.my_trails.add(self.last_my_pos)
            self.known_trails.add(self.last_my_pos)

        if (
            self.last_bomb_pos is not None
            and obs.bomb_pos is None
        ):

            area = blast_area(self.last_bomb_pos)

            self.known_trails.difference_update(area)
            self.my_trails.difference_update(area)

            self.possibly_cleared.update(
                area - obs.visible_cells - self.obstacles
            )

        if obs.bomb_pickup:
            self.known_trails.discard(config.CENTER)
            self.my_trails.discard(config.CENTER)

        self.known_trails.difference_update(
            obs.visible_cells
        )

        self.known_trails.update(
            obs.visible_trails
        )

        self.my_trails.difference_update(
            obs.visible_cells - obs.visible_trails
        )

        self.possibly_cleared.difference_update(
            obs.visible_cells
        )

        for pos in obs.visible_cells:

            self.last_seen[pos] = obs.turn

        if (
            self.last_bomb_pickup
            and not obs.bomb_pickup
            and not obs.has_bomb
            and obs.bomb_pos is None
        ):
            self.opponent_may_have_bomb = True

        if obs.bomb_pos is not None:

            self.opponent_may_have_bomb = False

            if obs.bomb_placed_turn is not None:

                self.possible_blast_turns = {
                    obs.bomb_placed_turn + cd
                    for cd in config.BOMB_COUNTDOWNS
                    if obs.bomb_placed_turn + cd >= obs.turn
                }

        else:
            self.possible_blast_turns.clear()

        if obs.opponent_pos is not None:

            self.possible_opponents = {
                obs.opponent_pos
            }

            self.last_opponent_pos = obs.opponent_pos
            self.last_opponent_turn = obs.turn

        else:

            if not self.possible_opponents:

                self.possible_opponents = {
                    (r, c)
                    for r in range(config.BOARD_SIZE)
                    for c in range(config.BOARD_SIZE)
                    if (r, c) not in self.obstacles
                }

            possible = set(self.possible_opponents)

            for _ in range(min(steps, config.BOARD_SIZE)):

                expanded = set(possible)

                for pos in possible:
                    expanded.update(neighbours(pos))

                possible = expanded - self.obstacles

            blocked = (
                self.obstacles
                | self.known_trails
                | obs.visible_cells
                | {obs.my_pos}
            )

            if obs.bomb_pos is not None:
                blocked.add(obs.bomb_pos)

            self.possible_opponents = possible - blocked

        self.last_my_pos = obs.my_pos
        self.last_bomb_pos = obs.bomb_pos
        self.last_bomb_pickup = obs.bomb_pickup
        self.last_turn = obs.turn

    def blocked_cells(self, obs: Observation) -> set[Pos]:

        blocked = (
            self.obstacles
            | self.known_trails
            | self.my_trails
        )

        if obs.opponent_pos is not None:
            blocked.add(obs.opponent_pos)

        if obs.bomb_pos is not None:
            blocked.add(obs.bomb_pos)

        return blocked

    def staleness(self, pos: Pos) -> int:

        return self.last_turn - self.last_seen.get(pos, 0)

    def uncertainty(self, pos: Pos) -> float:

        if pos in self.obstacles:
            return 1.0

        if pos in self.known_trails:
            return 1.0

        if self.last_seen.get(pos) == self.last_turn:
            return 0.0

        age = self.staleness(pos)

        risk = min(0.6, age * 0.04)

        if pos in self.possible_opponents:
            risk += 0.25

        if pos in self.possibly_cleared:
            risk *= 0.5

        return min(0.95, risk)

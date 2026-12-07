
from dataclasses import dataclass, field
from typing import Literal

Pos = tuple[int, int]
PlayerId = Literal["A", "B"]
ActionType = Literal["move", "place_bomb"]
Result = Literal["A", "B", "draw"]


@dataclass(frozen=True, slots=True)
class Action:
    kind: ActionType
    target: Pos | None = None
    countdown: int | None = None

    @staticmethod
    def move(target: Pos) -> "Action":
        return Action(kind="move", target=target)

    @staticmethod
    def place_bomb(countdown: int) -> "Action":
        return Action(
            kind="place_bomb",
            countdown=countdown
        )


@dataclass(slots=True)
class Player:
    pos: Pos
    has_bomb: bool = False
    alive: bool = True


@dataclass(slots=True)
class Bomb:
    pos: Pos
    owner: PlayerId
    placed_turn: int
    countdown: int

    @property
    def explosion_turn(self) -> int:
        return self.placed_turn + self.countdown


@dataclass(slots=True)
class GameState:
    players: dict[PlayerId, Player]
    obstacles: set[Pos] = field(default_factory=set)
    trails: set[Pos] = field(default_factory=set)
    turn: int = 1
    bomb_spawn_turn: int = 3
    bomb_pickup: bool = False
    bomb_spawned: bool = False
    bomb: Bomb | None = None
    finished: bool = False
    winner: Result | None = None


@dataclass(slots=True)
class Observation:
    turn: int
    you: PlayerId
    my_pos: Pos
    opponent_pos: Pos | None
    obstacles: set[Pos]
    visible_cells: set[Pos]
    visible_trails: set[Pos]
    has_bomb: bool
    bomb_pickup: bool
    bomb_pos: Pos | None = None
    bomb_placed_turn: int | None = None

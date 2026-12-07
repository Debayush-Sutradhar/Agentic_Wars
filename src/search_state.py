
from dataclasses import dataclass, replace

from src.models import Pos, Observation

from src.bitboard import (
    pos_to_index,
    index_to_pos,
    positions_to_mask,
    legal_move_mask,
    iter_bits,
)


@dataclass(frozen=True, slots=True)
class SearchState:

    my_pos: int
    opp_pos: int

    obstacles: int
    trails: int

    turn: int = 1

    bomb_block: int = 0

    @property
    def blocked(self) -> int:

        return (
            self.obstacles
            | self.trails
            | self.bomb_block
        )

    def my_moves(self) -> tuple[int, ...]:

        blocked = (
            self.blocked
            | (1 << self.opp_pos)
        )

        return tuple(
            iter_bits(
                legal_move_mask(
                    self.my_pos,
                    blocked,
                )
            )
        )

    def opp_moves(self) -> tuple[int, ...]:

        blocked = (
            self.blocked
            | (1 << self.my_pos)
        )

        return tuple(
            iter_bits(
                legal_move_mask(
                    self.opp_pos,
                    blocked,
                )
            )
        )

    def result(self) -> str | None:

        my_moves = self.my_moves()
        opp_moves = self.opp_moves()

        if not my_moves and not opp_moves:

            return "draw"

        if not my_moves:

            return "loss"

        if not opp_moves:

            return "win"

        return None

    def advance(
        self,
        my_target: int,
        opp_target: int,
    ) -> "SearchState":

        if my_target not in self.my_moves():

            raise ValueError("Illegal player move")

        if opp_target not in self.opp_moves():

            raise ValueError("Illegal opponent move")

        if my_target == opp_target:

            return replace(
                self,
                trails=(
                    self.trails
                    | (1 << my_target)
                ),
                turn=self.turn + 1,
            )

        new_trails = (
            self.trails
            | (1 << self.my_pos)
            | (1 << self.opp_pos)
        )

        return replace(
            self,
            my_pos=my_target,
            opp_pos=opp_target,
            trails=new_trails,
            turn=self.turn + 1,
        )

    def my_coordinates(self) -> Pos:

        return index_to_pos(self.my_pos)

    def opp_coordinates(self) -> Pos:

        return index_to_pos(self.opp_pos)


def from_observation(
    obs: Observation,
    opponent: Pos,
    known_trails: set[Pos],
) -> SearchState:

    trails = (
        known_trails
        | obs.visible_trails
    ) - {
        obs.my_pos,
        opponent,
    }

    bomb_block = 0

    if obs.bomb_pos is not None:

        bomb_block = (
            1 << pos_to_index(obs.bomb_pos)
        )

    return SearchState(
        my_pos=pos_to_index(obs.my_pos),
        opp_pos=pos_to_index(opponent),
        obstacles=positions_to_mask(
            obs.obstacles
        ),
        trails=positions_to_mask(trails),
        turn=obs.turn,
        bomb_block=bomb_block,
    )


from src.config import BOARD_SIZE
from src.models import Pos
from src.rules import neighbours


CELL_COUNT = BOARD_SIZE * BOARD_SIZE

FULL_MASK = (1 << CELL_COUNT) - 1


def pos_to_index(pos: Pos) -> int:

    r, c = pos

    return r * BOARD_SIZE + c


def index_to_pos(index: int) -> Pos:

    return divmod(index, BOARD_SIZE)


def pos_to_bit(pos: Pos) -> int:

    return 1 << pos_to_index(pos)


def positions_to_mask(
    positions: set[Pos],
) -> int:

    mask = 0

    for pos in positions:

        mask |= pos_to_bit(pos)

    return mask


def mask_to_positions(mask: int) -> set[Pos]:

    positions = set()

    mask &= FULL_MASK

    while mask:

        bit = mask & -mask

        index = bit.bit_length() - 1

        positions.add(index_to_pos(index))

        mask ^= bit

    return positions


def iter_bits(mask: int):

    mask &= FULL_MASK

    while mask:

        bit = mask & -mask

        yield bit.bit_length() - 1

        mask ^= bit


NEIGHBOUR_MASKS = tuple(
    positions_to_mask(
        set(neighbours(index_to_pos(index)))
    )
    for index in range(CELL_COUNT)
)


def legal_move_mask(
    index: int,
    blocked: int,
) -> int:

    return (
        NEIGHBOUR_MASKS[index]
        & ~blocked
        & FULL_MASK
    )


def flood_mask(
    start: int,
    blocked: int,
) -> int:

    start_bit = 1 << start

    if start_bit & blocked:

        return 0

    visited = start_bit
    frontier = start_bit

    while frontier:

        expanded = 0

        for index in iter_bits(frontier):

            expanded |= NEIGHBOUR_MASKS[index]

        frontier = (
            expanded
            & ~blocked
            & ~visited
            & FULL_MASK
        )

        visited |= frontier

    return visited


def reachable_count(
    start: int,
    blocked: int,
) -> int:

    return flood_mask(
        start,
        blocked,
    ).bit_count()

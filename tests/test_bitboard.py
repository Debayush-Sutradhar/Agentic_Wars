
from src.bitboard import (
    FULL_MASK,
    pos_to_index,
    index_to_pos,
    positions_to_mask,
    mask_to_positions,
    legal_move_mask,
    reachable_count,
)


def test_full_mask():

    assert FULL_MASK.bit_count() == 81


def test_coordinate_conversion():

    for r in range(9):

        for c in range(9):

            pos = (r, c)

            index = pos_to_index(pos)

            assert index_to_pos(index) == pos


def test_mask_conversion():

    positions = {
        (0, 0),
        (4, 4),
        (8, 8),
    }

    mask = positions_to_mask(positions)

    assert mask.bit_count() == 3

    assert mask_to_positions(mask) == positions


def test_center_neighbours():

    mask = legal_move_mask(
        pos_to_index((4, 4)),
        0,
    )

    assert mask.bit_count() == 8


def test_corner_neighbours():

    mask = legal_move_mask(
        pos_to_index((0, 0)),
        0,
    )

    assert mask.bit_count() == 3


def test_blocked_neighbours():

    blocked = positions_to_mask({
        (4, 5),
        (5, 4),
    })

    mask = legal_move_mask(
        pos_to_index((4, 4)),
        blocked,
    )

    assert mask.bit_count() == 6


def test_empty_board_flood():

    assert reachable_count(
        pos_to_index((4, 4)),
        0,
    ) == 81


def test_separated_region():

    blocked = positions_to_mask({
        (r, 4)
        for r in range(9)
    })

    assert reachable_count(
        pos_to_index((4, 2)),
        blocked,
    ) == 36


def test_blocked_start():

    blocked = positions_to_mask({
        (4, 4),
    })

    assert reachable_count(
        pos_to_index((4, 4)),
        blocked,
    ) == 0

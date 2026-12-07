
from dataclasses import replace

from src.search_state import SearchState

from src.search_eval import (
    bitboard_voronoi,
    evaluate_state,
    WIN_SCORE,
)

from src.bitboard import (
    pos_to_index,
    positions_to_mask,
    mask_to_positions,
)

from src.territory import voronoi_territory


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 2)),
        opp_pos=pos_to_index((4, 6)),
        obstacles=0,
        trails=0,
    )


def test_symmetric_territory():

    state = make_state()

    mine, opp, contested = (
        bitboard_voronoi(state)
    )

    assert mine == opp

    assert mine + opp + contested == 81


def test_symmetric_evaluation():

    state = make_state()

    assert evaluate_state(state) == 0.0


def test_voronoi_matches_original():

    state = replace(
        make_state(),
        obstacles=positions_to_mask({
            (2, 3),
            (5, 4),
            (6, 7),
        }),
    )

    expected = voronoi_territory(
        state.my_coordinates(),
        state.opp_coordinates(),
        mask_to_positions(state.blocked),
    )

    assert bitboard_voronoi(state) == expected


def test_winning_state():

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask({
            (7, 7),
            (7, 8),
            (8, 7),
        }),
        trails=0,
    )

    assert evaluate_state(state) == WIN_SCORE


def test_losing_state():

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask({
            (0, 1),
            (1, 0),
            (1, 1),
        }),
        trails=0,
    )

    assert evaluate_state(state) == -WIN_SCORE


def test_draw_state():

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask({
            (0, 1),
            (1, 0),
            (1, 1),
            (7, 7),
            (7, 8),
            (8, 7),
        }),
        trails=0,
    )

    assert evaluate_state(state) == 0.0


def test_evaluation_symmetry():

    state = replace(
        make_state(),
        trails=positions_to_mask({
            (4, 1),
            (3, 2),
            (5, 2),
        }),
    )

    swapped = replace(
        state,
        my_pos=state.opp_pos,
        opp_pos=state.my_pos,
    )

    assert evaluate_state(state) == (
        -evaluate_state(swapped)
    )

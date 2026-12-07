
from src.search_state import SearchState

from src.bitboard import (
    FULL_MASK,
    NEIGHBOUR_MASKS,
    iter_bits,
    reachable_count,
)


WIN_SCORE = 100000.0


def expand_mask(mask: int) -> int:

    expanded = 0

    for index in iter_bits(mask):

        expanded |= NEIGHBOUR_MASKS[index]

    return expanded


def bitboard_voronoi(
    state: SearchState,
) -> tuple[int, int, int]:

    my_bit = 1 << state.my_pos
    opp_bit = 1 << state.opp_pos

    blocked = state.blocked

    my_seen = my_bit
    opp_seen = opp_bit

    my_frontier = my_bit
    opp_frontier = opp_bit

    claimed = my_bit | opp_bit

    my_area = 1
    opp_area = 1
    contested = 0

    while my_frontier or opp_frontier:

        my_frontier = (
            expand_mask(my_frontier)
            & ~blocked
            & ~my_seen
            & ~opp_bit
            & FULL_MASK
        )

        opp_frontier = (
            expand_mask(opp_frontier)
            & ~blocked
            & ~opp_seen
            & ~my_bit
            & FULL_MASK
        )

        my_seen |= my_frontier
        opp_seen |= opp_frontier

        my_new = my_frontier & ~claimed
        opp_new = opp_frontier & ~claimed

        shared = my_new & opp_new

        my_area += (
            my_new & ~shared
        ).bit_count()

        opp_area += (
            opp_new & ~shared
        ).bit_count()

        contested += shared.bit_count()

        claimed |= my_new | opp_new

    return my_area, opp_area, contested


def evaluate_state(
    state: SearchState,
) -> float:

    result = state.result()

    if result == "win":

        return WIN_SCORE

    if result == "loss":

        return -WIN_SCORE

    if result == "draw":

        return 0.0

    my_area, opp_area, contested = (
        bitboard_voronoi(state)
    )

    my_mobility = len(state.my_moves())
    opp_mobility = len(state.opp_moves())

    my_reachable = reachable_count(
        state.my_pos,
        state.blocked | (1 << state.opp_pos),
    )

    opp_reachable = reachable_count(
        state.opp_pos,
        state.blocked | (1 << state.my_pos),
    )

    score = (
        (my_area - opp_area) * 5.0
        + (my_mobility - opp_mobility) * 3.0
        + (my_reachable - opp_reachable) * 1.0
    )

    if my_mobility == 1:

        score -= 10.0

    if opp_mobility == 1:

        score += 10.0

    return score

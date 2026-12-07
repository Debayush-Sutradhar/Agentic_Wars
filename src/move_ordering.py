
from src.search_state import SearchState

from src.bitboard import (
    legal_move_mask,
    NEIGHBOUR_MASKS,
)


def move_priority(
    state: SearchState,
    target: int,
    is_mine: bool,
) -> float:

    if is_mine:

        current = state.my_pos
        opponent = state.opp_pos

    else:

        current = state.opp_pos
        opponent = state.my_pos

    blocked = (
        state.blocked
        | (1 << current)
        | (1 << opponent)
    )

    mobility = legal_move_mask(
        target,
        blocked,
    ).bit_count()

    if mobility == 0:

        return -100000.0

    opponent_mobility = legal_move_mask(
        opponent,
        blocked
        | (1 << target),
    ).bit_count()

    collision_risk = bool(
        NEIGHBOUR_MASKS[opponent]
        & (1 << target)
    )

    score = (
        mobility * 5.0
        - opponent_mobility * 2.0
    )

    if mobility == 1:

        score -= 10.0

    if collision_risk:

        score -= 3.0

    return score


def order_my_moves(
    state: SearchState,
    preferred: int | None = None,
) -> tuple[int, ...]:

    moves = state.my_moves()

    return tuple(
        sorted(
            moves,
            key=lambda target: (
                target == preferred,
                move_priority(
                    state,
                    target,
                    True,
                ),
            ),
            reverse=True,
        )
    )


def order_opp_moves(
    state: SearchState,
) -> tuple[int, ...]:

    moves = state.opp_moves()

    return tuple(
        sorted(
            moves,
            key=lambda target: move_priority(
                state,
                target,
                False,
            ),
            reverse=True,
        )
    )

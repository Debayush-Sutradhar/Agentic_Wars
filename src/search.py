
from dataclasses import dataclass

from src.search_state import SearchState
from src.search_eval import evaluate_state
from src.timing import TimeBudget

from src.move_ordering import (
    order_my_moves,
    order_opp_moves,
)


class SearchTimeout(Exception):

    pass


@dataclass(slots=True)
class SearchStats:

    nodes: int = 0
    leaves: int = 0
    completed_depth: int = 0
    cutoffs: int = 0
    pruned: int = 0


@dataclass(slots=True)
class SearchResult:

    move: int | None
    score: float
    depth: int
    nodes: int
    completed: bool
    cutoffs: int = 0
    pruned: int = 0


def check_deadline(
    budget: TimeBudget,
):

    if budget.soft_expired():

        raise SearchTimeout()


def maximin(
    state: SearchState,
    depth: int,
    budget: TimeBudget,
    stats: SearchStats,
    use_pruning: bool = True,
) -> float:

    check_deadline(budget)

    stats.nodes += 1

    result = state.result()

    if depth <= 0 or result is not None:

        stats.leaves += 1

        return evaluate_state(state)

    my_moves = order_my_moves(state)
    opp_moves = order_opp_moves(state)

    best_score = float("-inf")

    for my_move in my_moves:

        check_deadline(budget)

        worst_score = float("inf")

        for i, opp_move in enumerate(opp_moves):

            check_deadline(budget)

            next_state = state.advance(
                my_move,
                opp_move,
            )

            score = maximin(
                next_state,
                depth - 1,
                budget,
                stats,
                use_pruning,
            )

            if score < worst_score:

                worst_score = score

            remaining = len(opp_moves) - i - 1

            if (
                use_pruning
                and worst_score <= best_score
                and remaining > 0
            ):

                stats.cutoffs += 1
                stats.pruned += remaining

                break

        if worst_score > best_score:

            best_score = worst_score

    return best_score


def search_best_move(
    state: SearchState,
    depth: int,
    budget: TimeBudget,
    use_pruning: bool = True,
    preferred: int | None = None,
) -> SearchResult:

    if depth < 1:

        raise ValueError(
            "Search depth must be at least 1"
        )

    stats = SearchStats()

    if state.result() is not None:

        return SearchResult(
            move=None,
            score=evaluate_state(state),
            depth=0,
            nodes=0,
            completed=True,
        )

    my_moves = order_my_moves(
        state,
        preferred,
    )

    opp_moves = order_opp_moves(state)

    best_move = my_moves[0]
    best_score = float("-inf")

    try:

        for my_move in my_moves:

            check_deadline(budget)

            worst_score = float("inf")

            for i, opp_move in enumerate(opp_moves):

                check_deadline(budget)

                next_state = state.advance(
                    my_move,
                    opp_move,
                )

                score = maximin(
                    next_state,
                    depth - 1,
                    budget,
                    stats,
                    use_pruning,
                )

                if score < worst_score:

                    worst_score = score

                remaining = len(opp_moves) - i - 1

                if (
                    use_pruning
                    and worst_score <= best_score
                    and remaining > 0
                ):

                    stats.cutoffs += 1
                    stats.pruned += remaining

                    break

            if worst_score > best_score:

                best_score = worst_score
                best_move = my_move

        stats.completed_depth = depth

        return SearchResult(
            move=best_move,
            score=best_score,
            depth=depth,
            nodes=stats.nodes,
            completed=True,
            cutoffs=stats.cutoffs,
            pruned=stats.pruned,
        )

    except SearchTimeout:

        return SearchResult(
            move=best_move,
            score=best_score,
            depth=0,
            nodes=stats.nodes,
            completed=False,
            cutoffs=stats.cutoffs,
            pruned=stats.pruned,
        )

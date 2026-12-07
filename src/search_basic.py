
from dataclasses import dataclass

from src.search_state import SearchState
from src.search_eval import evaluate_state
from src.timing import TimeBudget


class SearchTimeout(Exception):

    pass


@dataclass(slots=True)
class SearchStats:

    nodes: int = 0
    leaves: int = 0
    completed_depth: int = 0


@dataclass(slots=True)
class SearchResult:

    move: int | None
    score: float
    depth: int
    nodes: int
    completed: bool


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
) -> float:

    check_deadline(budget)

    stats.nodes += 1

    result = state.result()

    if depth <= 0 or result is not None:

        stats.leaves += 1

        return evaluate_state(state)

    my_moves = state.my_moves()
    opp_moves = state.opp_moves()

    best_score = float("-inf")

    for my_move in my_moves:

        check_deadline(budget)

        worst_score = float("inf")

        for opp_move in opp_moves:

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
            )

            if score < worst_score:

                worst_score = score

        if worst_score > best_score:

            best_score = worst_score

    return best_score


def search_best_move(
    state: SearchState,
    depth: int,
    budget: TimeBudget,
) -> SearchResult:

    if depth < 1:

        raise ValueError(
            "Search depth must be at least 1"
        )

    stats = SearchStats()

    my_moves = state.my_moves()
    opp_moves = state.opp_moves()

    if state.result() is not None:

        return SearchResult(
            move=None,
            score=evaluate_state(state),
            depth=0,
            nodes=0,
            completed=True,
        )

    best_move = my_moves[0]
    best_score = float("-inf")

    try:

        for my_move in my_moves:

            check_deadline(budget)

            worst_score = float("inf")

            for opp_move in opp_moves:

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
                )

                if score < worst_score:

                    worst_score = score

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
        )

    except SearchTimeout:

        return SearchResult(
            move=best_move,
            score=best_score,
            depth=0,
            nodes=stats.nodes,
            completed=False,
        )

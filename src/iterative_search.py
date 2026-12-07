from src.transposition import TranspositionTable
from src.config import TRANSPOSITION_ENABLED

from dataclasses import dataclass

from src.config import MAX_SEARCH_DEPTH
from src.search_state import SearchState
from src.search import search_best_move
from src.search_eval import evaluate_state
from src.move_ordering import order_my_moves
from src.timing import TimeBudget


@dataclass(slots=True)
class IterativeResult:

    move: int | None
    score: float
    depth: int
    nodes: int
    cutoffs: int
    pruned: int
    elapsed: float
    timed_out: bool
    cache_hits: int = 0
    cache_size: int = 0


def iterative_deepening(
    state: SearchState,
    budget: TimeBudget,
    max_depth: int = MAX_SEARCH_DEPTH,
    fallback: int | None = None,
) -> IterativeResult:

    if max_depth < 1:

        raise ValueError(
            "Maximum depth must be at least 1"
        )

    if state.result() is not None:

        return IterativeResult(
            move=None,
            score=evaluate_state(state),
            depth=0,
            nodes=0,
            cutoffs=0,
            pruned=0,
            elapsed=budget.elapsed(),
            timed_out=False,
        )

    moves = order_my_moves(
        state,
        fallback,
    )

    best_move = moves[0]
    best_score = float("-inf")

    completed_depth = 0

    total_nodes = 0
    total_cutoffs = 0
    total_pruned = 0

    timed_out = False
    table = TranspositionTable()
    total_cache_hits = 0

    for depth in range(1, max_depth + 1):

        if budget.soft_expired():

            timed_out = True

            break

        result = search_best_move(
            state=state,
            depth=depth,
            budget=budget,
            use_pruning=True,
            preferred=best_move,
            table=table,
            use_cache=TRANSPOSITION_ENABLED,
        )

        total_nodes += result.nodes
        total_cutoffs += result.cutoffs
        total_pruned += result.pruned
        total_cache_hits += result.cache_hits

        if not result.completed:

            timed_out = True

            break

        if result.move is not None:

            best_move = result.move
            best_score = result.score

            completed_depth = depth

    return IterativeResult(
        move=best_move,
        score=best_score,
        depth=completed_depth,
        nodes=total_nodes,
        cutoffs=total_cutoffs,
        pruned=total_pruned,
        elapsed=budget.elapsed(),
        timed_out=timed_out,
        cache_hits=total_cache_hits,
        cache_size=table.size(),
    )

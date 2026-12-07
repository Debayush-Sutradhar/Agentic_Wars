
from src.search import search_best_move

from src.search_basic import (
    search_best_move as basic_search,
)

from src.search_state import (
    SearchState,
    from_observation,
)

from src.bitboard import (
    pos_to_index,
    positions_to_mask,
)

from src.rules import make_observation
from src.timing import TimeBudget
from sim.simulator import generate_game


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )


def test_pruning_preserves_score():

    state = make_state()

    basic = basic_search(
        state,
        1,
        TimeBudget(),
    )

    optimized = search_best_move(
        state,
        1,
        TimeBudget(),
    )

    assert basic.completed
    assert optimized.completed

    assert basic.score == optimized.score


def test_pruning_reduces_nodes():

    state = make_state()

    basic = search_best_move(
        state,
        1,
        TimeBudget(),
        use_pruning=False,
    )

    optimized = search_best_move(
        state,
        1,
        TimeBudget(),
        use_pruning=True,
    )

    assert basic.completed
    assert optimized.completed

    assert optimized.nodes < basic.nodes


def test_pruning_statistics():

    result = search_best_move(
        make_state(),
        1,
        TimeBudget(),
    )

    assert result.completed
    assert result.cutoffs > 0
    assert result.pruned > 0


def test_pruning_disabled():

    result = search_best_move(
        make_state(),
        1,
        TimeBudget(),
        use_pruning=False,
    )

    assert result.completed
    assert result.cutoffs == 0
    assert result.pruned == 0


def test_random_board_correctness():

    for seed in range(20):

        game = generate_game(seed)

        obs = make_observation(
            game,
            "A",
        )

        state = from_observation(
            obs,
            game.players["B"].pos,
            set(),
        )

        basic = basic_search(
            state,
            1,
            TimeBudget(),
        )

        optimized = search_best_move(
            state,
            1,
            TimeBudget(),
        )

        assert basic.completed
        assert optimized.completed

        assert basic.score == optimized.score


def test_depth_two_correctness():

    free = {
        (0, 0),
        (0, 1),
        (0, 2),
        (1, 0),
        (1, 1),
        (8, 8),
        (8, 7),
        (8, 6),
        (7, 8),
        (7, 7),
    }

    blocked = {
        (r, c)
        for r in range(9)
        for c in range(9)
        if (r, c) not in free
    }

    state = SearchState(
        my_pos=pos_to_index((0, 0)),
        opp_pos=pos_to_index((8, 8)),
        obstacles=positions_to_mask(blocked),
        trails=0,
    )

    basic = basic_search(
        state,
        2,
        TimeBudget(),
    )

    optimized = search_best_move(
        state,
        2,
        TimeBudget(),
    )

    assert basic.completed
    assert optimized.completed

    assert basic.score == optimized.score

    assert optimized.nodes <= basic.nodes


def test_pruning_timeout():

    state = make_state()

    result = search_best_move(
        state,
        4,
        TimeBudget(latency=10.0),
    )

    assert not result.completed

    assert result.move in state.my_moves()

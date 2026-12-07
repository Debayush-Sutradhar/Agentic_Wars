
import pytest

from src.transposition import TranspositionTable

from src.search_state import SearchState
from src.search import search_best_move

from src.timing import TimeBudget
from src.bitboard import pos_to_index


def make_state():

    return SearchState(
        my_pos=pos_to_index((4, 3)),
        opp_pos=pos_to_index((4, 5)),
        obstacles=0,
        trails=0,
    )


def test_empty_cache():

    table = TranspositionTable()

    assert table.size() == 0


def test_store_and_retrieve():

    table = TranspositionTable()

    state = make_state()

    table.store(state, 2, 25.0)

    entry = table.get(state, 2)

    assert entry is not None

    assert entry.score == 25.0


def test_cache_miss():

    table = TranspositionTable()

    assert table.get(make_state(), 1) is None

    assert table.misses == 1


def test_cache_hit():

    table = TranspositionTable()

    state = make_state()

    table.store(state, 1, 10.0)

    table.get(state, 1)

    assert table.hits == 1


def test_depth_specific_cache():

    table = TranspositionTable()

    state = make_state()

    table.store(state, 1, 10.0)

    table.store(state, 2, 20.0)

    assert table.get(state, 1).score == 10.0

    assert table.get(state, 2).score == 20.0


def test_capacity():

    table = TranspositionTable(
        max_entries=2,
    )

    state = make_state()

    table.store(state, 1, 10.0)

    table.store(state, 2, 20.0)

    table.store(state, 3, 30.0)

    assert table.size() == 2

    assert table.evictions == 1

    assert table.get(state, 1) is None


def test_lru_eviction():

    table = TranspositionTable(
        max_entries=2,
    )

    state = make_state()

    table.store(state, 1, 10.0)

    table.store(state, 2, 20.0)

    table.get(state, 1)

    table.store(state, 3, 30.0)

    assert table.get(state, 2) is None

    assert table.get(state, 1) is not None


def test_clear():

    table = TranspositionTable()

    table.store(make_state(), 1, 10.0)

    table.clear()

    assert table.size() == 0

    assert table.stores == 0

    assert table.hits == 0


def test_hit_rate():

    table = TranspositionTable()

    state = make_state()

    table.store(state, 1, 10.0)

    table.get(state, 1)

    table.get(state, 2)

    assert table.hit_rate() == 0.5


def test_invalid_capacity():

    with pytest.raises(ValueError):

        TranspositionTable(max_entries=0)


def test_cache_preserves_score():

    state = make_state()

    uncached = search_best_move(
        state,
        1,
        TimeBudget(),
        use_cache=False,
    )

    cached = search_best_move(
        state,
        1,
        TimeBudget(),
        use_cache=True,
    )

    assert uncached.completed

    assert cached.completed

    assert uncached.score == cached.score


def test_repeated_search_cache_hits():

    state = make_state()

    table = TranspositionTable()

    first = search_best_move(
        state,
        1,
        TimeBudget(),
        table=table,
        use_cache=True,
    )

    second = search_best_move(
        state,
        1,
        TimeBudget(),
        table=table,
        use_cache=True,
    )

    assert first.completed

    assert second.completed

    assert first.score == second.score

    assert second.cache_hits > 0


def test_expired_search_not_cached():

    table = TranspositionTable()

    result = search_best_move(
        make_state(),
        3,
        TimeBudget(latency=10.0),
        table=table,
        use_cache=True,
    )

    assert not result.completed

    assert table.size() == 0

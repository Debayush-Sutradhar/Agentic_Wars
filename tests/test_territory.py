
from src.territory import (
    distance_map,
    voronoi_territory,
    territory_score,
    is_separated,
)


def test_distance_map_empty_board():

    distances = distance_map((4, 4), set())

    assert len(distances) == 81
    assert distances[(4, 4)] == 0
    assert distances[(0, 0)] == 4


def test_distance_map_obstacles():

    blocked = {(4, 5), (5, 4)}

    distances = distance_map((4, 4), blocked)

    assert (4, 5) not in distances
    assert (5, 4) not in distances
    assert len(distances) == 79


def test_voronoi_symmetric_board():

    my_area, opp_area, contested = voronoi_territory(
        (4, 2),
        (4, 6),
        set(),
    )

    assert my_area == opp_area
    assert contested > 0

    assert my_area + opp_area + contested == 81


def test_voronoi_blocked_cells():

    blocked = {(0, 0), (8, 8)}

    my_area, opp_area, contested = voronoi_territory(
        (4, 2),
        (4, 6),
        blocked,
    )

    assert my_area + opp_area + contested == 79


def test_territory_advantage():

    blocked = {
        (0, 6),
        (1, 6),
        (2, 6),
        (3, 6),
        (4, 6),
        (5, 6),
        (6, 6),
        (7, 6),
        (8, 6),
    }

    score = territory_score(
        (4, 2),
        (4, 8),
        blocked,
    )

    assert score > 0


def test_separated_players():

    blocked = {
        (r, 4)
        for r in range(9)
    }

    assert is_separated(
        (4, 2),
        (4, 6),
        blocked,
    )


def test_connected_players():

    assert not is_separated(
        (4, 2),
        (4, 6),
        set(),
    )


def test_blocked_start():

    distances = distance_map(
        (4, 4),
        {(4, 4)},
    )

    assert distances == {}

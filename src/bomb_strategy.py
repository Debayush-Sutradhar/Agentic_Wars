
from src import config

from src.models import Action

from src.rules import neighbours, blast_area

from src.strategy_v2 import (
    reachable_area,
    mobility,
    legal_observed_moves,
)


def distance(a, b):

    return max(
        abs(a[0] - b[0]),
        abs(a[1] - b[1]),
    )


def get_blocked(obs, belief):

    blocked = (
        obs.obstacles
        | obs.visible_trails
        | belief.known_trails
        | belief.my_trails
    )

    if obs.opponent_pos is not None:

        blocked.add(obs.opponent_pos)

    if obs.bomb_pos is not None:

        blocked.add(obs.bomb_pos)

    blocked.discard(obs.my_pos)

    return blocked


def pickup_score(
    target,
    obs,
    blocked,
):

    if not obs.bomb_pickup:

        return 0.0

    if obs.has_bomb:

        return 0.0

    future = blocked | {obs.my_pos}

    exits = mobility(
        target,
        future,
    )

    if exits < 2:

        return 0.0

    current_distance = distance(
        obs.my_pos,
        config.CENTER,
    )

    new_distance = distance(
        target,
        config.CENTER,
    )

    score = (
        current_distance
        - new_distance
    ) * config.BOMB_PICKUP_WEIGHT

    if target == config.CENTER:

        score += 15.0

        if obs.opponent_pos is not None:

            if distance(
                obs.opponent_pos,
                target,
            ) <= 1:

                score -= 40.0

    return score


def evaluate_pickup(
    obs,
    belief,
    fallback,
    budget,
):

    if not obs.bomb_pickup:

        return fallback

    if obs.has_bomb:

        return fallback

    blocked = get_blocked(
        obs,
        belief,
    )

    future = blocked | {obs.my_pos}

    best_action = fallback

    best_score = float("-inf")

    for target in legal_observed_moves(obs):

        if budget.soft_expired():

            break

        exits = mobility(
            target,
            future,
        )

        if exits == 0:

            continue

        area = reachable_area(
            target,
            future,
        )

        score = (
            area * 3.0
            + exits * 4.0
        )

        if exits == 1:

            score -= 30.0

        score += pickup_score(
            target,
            obs,
            blocked,
        )

        if obs.opponent_pos is not None:

            if distance(
                target,
                obs.opponent_pos,
            ) <= 1:

                score -= 20.0

        if target == fallback.target:

            score += 8.0

        if score > best_score:

            best_score = score

            best_action = Action.move(
                target
            )

    return best_action


def escape_path_exists(
    start,
    blocked,
    danger,
    steps,
    budget,
):

    def dfs(pos, occupied, remaining):

        if budget.soft_expired():
            return False

        if remaining == 0:

            if config.BLAST_KILLS:
                return pos not in danger

            return True

        future = occupied | {pos}

        for target in neighbours(pos):

            if target in future:
                continue

            if dfs(
                target,
                future,
                remaining - 1,
            ):
                return True

        return False

    return dfs(
        start,
        blocked,
        steps,
    )


def evaluate_placement(
    obs,
    belief,
    budget,
):

    if not config.BOMB_PLACEMENT_ENABLED:

        return None

    if not obs.has_bomb:

        return None

    if obs.bomb_pos is not None:

        return None

    blocked = get_blocked(
        obs,
        belief,
    )

    moves = legal_observed_moves(obs)

    if len(moves) < config.BOMB_MIN_EXITS:

        return None

    danger = blast_area(
        obs.my_pos
    )

    trails = (
        obs.visible_trails
        | belief.known_trails
        | belief.my_trails
    )

    removable = (
        trails & danger
    ) - obs.obstacles

    if not removable:

        return None

    after = (
        blocked - removable
    ) | obs.obstacles

    before_area = reachable_area(
        obs.my_pos,
        blocked,
    )

    after_area = reachable_area(
        obs.my_pos,
        after,
    )

    gain = after_area - before_area

    if gain < config.BOMB_MIN_GAIN:

        return None

    score = (
        gain * 4.0
        + len(removable) * 2.0
    )

    if obs.opponent_pos is not None:

        if distance(
            obs.my_pos,
            obs.opponent_pos,
        ) <= 2:

            return None

    if score < config.BOMB_PLACEMENT_THRESHOLD:

        return None

    for countdown in (2, 3, 4, 5):

        if budget.soft_expired():

            return None

        if escape_path_exists(
            obs.my_pos,
            blocked,
            danger,
            countdown,
            budget,
        ):

            return Action.place_bomb(
                countdown
            )

    return None


def choose_bomb_action(
    obs,
    belief,
    fallback,
    budget,
):

    if not config.BOMB_STRATEGY_ENABLED:

        return fallback

    if budget.soft_expired():

        return fallback

    if obs.has_bomb:

        placement = evaluate_placement(
            obs,
            belief,
            budget,
        )

        if placement is not None:

            return placement

    if obs.bomb_pickup:

        return evaluate_pickup(
            obs,
            belief,
            fallback,
            budget,
        )

    return fallback

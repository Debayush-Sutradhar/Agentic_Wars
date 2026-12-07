
from copy import deepcopy

from src import config
from src.models import (
    Action,
    Bomb,
    GameState,
    Observation,
    PlayerId,
    Pos,
)


def in_bounds(pos: Pos) -> bool:
    r, c = pos

    return (
        0 <= r < config.BOARD_SIZE
        and 0 <= c < config.BOARD_SIZE
    )


def opponent_of(player: PlayerId) -> PlayerId:
    return "B" if player == "A" else "A"


def neighbours(pos: Pos) -> list[Pos]:
    r, c = pos
    result = []

    for dr, dc in config.DIRECTIONS:
        target = (r + dr, c + dc)

        if in_bounds(target):
            result.append(target)

    return result


def blocked_cells(
    state: GameState,
    player: PlayerId
) -> set[Pos]:

    blocked = state.obstacles | state.trails

    opponent = state.players[opponent_of(player)]
    blocked.add(opponent.pos)

    if state.bomb is not None:
        blocked.add(state.bomb.pos)

    return blocked


def legal_moves(
    state: GameState,
    player: PlayerId
) -> list[Pos]:

    if state.finished or not state.players[player].alive:
        return []

    pos = state.players[player].pos
    blocked = blocked_cells(state, player)

    return [
        target
        for target in neighbours(pos)
        if target not in blocked
    ]


def legal_actions(
    state: GameState,
    player: PlayerId
) -> list[Action]:

    moves = legal_moves(state, player)

    if not moves:
        return []

    actions = [Action.move(pos) for pos in moves]

    if (
        state.players[player].has_bomb
        and state.bomb is None
    ):
        for countdown in config.BOMB_COUNTDOWNS:
            actions.append(
                Action.place_bomb(countdown)
            )

    return actions


def is_legal_action(
    state: GameState,
    player: PlayerId,
    action: Action
) -> bool:

    return action in legal_actions(state, player)


def spawn_bomb(state: GameState) -> None:

    if state.bomb_spawned:
        return

    if state.turn < state.bomb_spawn_turn:
        return

    if state.turn > config.BOMB_SPAWN_MAX:
        state.bomb_spawned = True
        return

    occupied = {
        player.pos
        for player in state.players.values()
        if player.alive
    }

    if config.CENTER in occupied:
        if state.turn == config.BOMB_SPAWN_MAX:
            state.bomb_spawned = True
        return

    state.trails.discard(config.CENTER)
    state.bomb_pickup = True
    state.bomb_spawned = True


def check_result(state: GameState) -> None:

    if state.finished:
        return

    a = state.players["A"]
    b = state.players["B"]

    if not a.alive or not b.alive:

        state.finished = True

        if not a.alive and not b.alive:
            state.winner = "draw"
        elif not a.alive:
            state.winner = "B"
        else:
            state.winner = "A"

        return

    a_moves = legal_moves(state, "A")
    b_moves = legal_moves(state, "B")

    if not a_moves and not b_moves:
        state.finished = True
        state.winner = "draw"

    elif not a_moves:
        state.finished = True
        state.winner = "B"

    elif not b_moves:
        state.finished = True
        state.winner = "A"


def start_turn(state: GameState) -> None:

    if state.finished:
        return

    spawn_bomb(state)
    check_result(state)


def blast_area(pos: Pos) -> set[Pos]:

    return {pos, *neighbours(pos)}


def explode_bomb(
    state: GameState,
    blast_kills: bool | None = None
) -> None:

    if blast_kills is None:
        blast_kills = config.BLAST_KILLS

    bomb = state.bomb

    if bomb is None:
        return

    if state.turn < bomb.explosion_turn:
        return

    area = blast_area(bomb.pos)

    state.trails.difference_update(area)

    if blast_kills:
        for player in state.players.values():
            if player.pos in area:
                player.alive = False

    state.bomb = None

    a = state.players["A"]
    b = state.players["B"]

    if not a.alive or not b.alive:
        check_result(state)


def resolve_turn(
    state: GameState,
    action_a: Action,
    action_b: Action,
    blast_kills: bool | None = None
) -> GameState:

    new_state = deepcopy(state)

    if new_state.finished:
        return new_state

    start_turn(new_state)

    if new_state.finished:
        return new_state

    if not is_legal_action(new_state, "A", action_a):
        raise ValueError("Illegal action by player A")

    if not is_legal_action(new_state, "B", action_b):
        raise ValueError("Illegal action by player B")

    actions = {
        "A": action_a,
        "B": action_b
    }

    collision = (
        action_a.kind == "move"
        and action_b.kind == "move"
        and action_a.target == action_b.target
    )

    if collision:

        target = action_a.target

        if target is not None:
            new_state.trails.add(target)

            if target == config.CENTER:
                new_state.bomb_pickup = False

    else:

        for pid, action in actions.items():

            if action.kind != "move":
                continue

            player = new_state.players[pid]
            target = action.target

            if target is None:
                raise ValueError("Missing move target")

            new_state.trails.add(player.pos)
            player.pos = target

            if (
                new_state.bomb_pickup
                and target == config.CENTER
            ):
                player.has_bomb = True
                new_state.bomb_pickup = False

    for pid, action in actions.items():

        if action.kind != "place_bomb":
            continue

        player = new_state.players[pid]

        if action.countdown is None:
            raise ValueError("Missing bomb countdown")

        new_state.bomb = Bomb(
            pos=player.pos,
            owner=pid,
            placed_turn=new_state.turn,
            countdown=action.countdown
        )

        player.has_bomb = False

    explode_bomb(new_state, blast_kills)

    new_state.turn += 1

    start_turn(new_state)

    return new_state


def make_observation(
    state: GameState,
    player: PlayerId
) -> Observation:

    me = state.players[player]
    opponent = state.players[opponent_of(player)]

    r, c = me.pos
    visible = set()

    for dr in range(
        -config.VISION_RADIUS,
        config.VISION_RADIUS + 1
    ):
        for dc in range(
            -config.VISION_RADIUS,
            config.VISION_RADIUS + 1
        ):
            pos = (r + dr, c + dc)

            if in_bounds(pos):
                visible.add(pos)

    opponent_pos = (
        opponent.pos
        if opponent.pos in visible
        else None
    )

    return Observation(
        turn=state.turn,
        you=player,
        my_pos=me.pos,
        opponent_pos=opponent_pos,
        obstacles=set(state.obstacles),
        visible_cells=visible,
        visible_trails=state.trails & visible,
        has_bomb=me.has_bomb,
        bomb_pickup=state.bomb_pickup,
        bomb_pos=(
            state.bomb.pos
            if state.bomb else None
        ),
        bomb_placed_turn=(
            state.bomb.placed_turn
            if state.bomb else None
        )
    )

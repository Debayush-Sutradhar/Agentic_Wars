
from client.board import BoardState
from client.types import StartInfo, TurnState

from play import setup_match, on_turn, tournament_state

board = BoardState.from_start(
    size=9,
    you="A",
    pos=(4, 3),
    opp_start=(4, 5),
    obstacles=[],
)

board.update_from_turn(
    t=1,
    pos=(4, 3),
    opp=(4, 5),
    trails=[],
    pickup=False,
    has_bomb=False,
    placed=None,
    strikes=0,
)

start = StartInfo(
    match_id="test",
    resume_token="test",
    you="A",
    size=9,
    pos=(4, 3),
    opp_start=(4, 5),
    obstacles=[],
    turn_timeout_ms=3000,
    max_strikes=3,
)

state = TurnState(
    t=1,
    pos=(4, 3),
    opp=(4, 5),
    trails=[],
    pickup=False,
    has_bomb=False,
    placed=None,
    strikes=0,
    deadline_ms=3000,
    board=board,
)

match_state = setup_match(start, tournament_state)

action = on_turn(state, match_state, tournament_state)

print("Legal moves:", board.legal_moves())
print("Agent action:", action)
print("Server payload:", action.to_wire(1))
print("Decision time:", match_state["max_time"])
print("Fallbacks:", match_state["fallbacks"])

assert action.kind == "MOVE"
assert action.dir in board.legal_moves()
assert match_state["fallbacks"] == 0

print("Integration test passed!")

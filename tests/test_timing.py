
import time

from src.timing import TimeBudget, LatencyTracker
from src.strategy import SmartAgent
from src.rules import make_observation
from sim.simulator import generate_game


def test_initial_budget():

    budget = TimeBudget()

    assert budget.hard_limit == 2.3
    assert budget.soft_limit == 1.5
    assert not budget.hard_expired()


def test_high_latency():

    budget = TimeBudget(latency=1.0)

    assert budget.hard_limit < 2.3


def test_expired_budget():

    budget = TimeBudget(
        started_at=time.perf_counter() - 3.0
    )

    assert budget.soft_expired()
    assert budget.hard_expired()


def test_latency_average():

    tracker = LatencyTracker()

    tracker.update(0.1)
    tracker.update(0.3)

    assert abs(
        tracker.get_latency() - 0.14
    ) < 0.000001


def test_agent_decision_time():

    agent = SmartAgent()

    for seed in range(100):

        state = generate_game(seed)

        obs = make_observation(state, "A")

        start = time.perf_counter()

        agent.decide(obs)

        elapsed = time.perf_counter() - start

        assert elapsed < 2.3

from src.bomb_strategy import choose_bomb_action

from src.survival import survival_override

from dataclasses import dataclass

from src import config

from src.models import (
    Action,
    Observation,
)

from src.strategy_v2 import (
    SmartAgent as TerritoryAgent,
    flood_fill,
    reachable_area,
    mobility,
    legal_observed_moves,
    safe_fallback,
)

from src.timing import TimeBudget

from src.search_state import from_observation

from src.iterative_search import (
    iterative_deepening,
)

from src.bitboard import (
    pos_to_index,
    index_to_pos,
)


@dataclass(slots=True)
class AgentStats:

    turns: int = 0

    search_turns: int = 0

    fallback_turns: int = 0

    search_errors: int = 0

    search_timeouts: int = 0

    total_nodes: int = 0

    total_depth: int = 0

    total_cutoffs: int = 0

    total_cache_hits: int = 0

    max_depth: int = 0

    max_decision_time: float = 0.0


class SmartAgent:

    def __init__(self):

        self.territory_agent = TerritoryAgent()

        self.belief = self.territory_agent.belief

        self.stats = AgentStats()

        self.last_error = None

    def reset(self):

        self.territory_agent.reset()

        self.belief = self.territory_agent.belief

        self.stats = AgentStats()

        self.last_error = None

    def finish(
        self,
        action,
        budget,
        used_search=False,
    ):

        elapsed = budget.elapsed()

        self.stats.max_decision_time = max(
            self.stats.max_decision_time,
            elapsed,
        )

        if used_search:

            self.stats.search_turns += 1

        else:

            self.stats.fallback_turns += 1

        return action

    def fallback(
        self,
        obs,
        budget,
    ):

        visible_blocked = (
            obs.obstacles
            | obs.visible_trails
        )

        if obs.opponent_pos is not None:

            visible_blocked.add(
                obs.opponent_pos
            )

        if obs.bomb_pos is not None:

            visible_blocked.add(
                obs.bomb_pos
            )

        best_action = safe_fallback(
            obs,
            visible_blocked,
        )

        self.belief.update(obs)

        blocked = self.belief.blocked_cells(
            obs
        )

        best_score = float("-inf")

        moves = legal_observed_moves(obs)

        stop_at = min(
            budget.soft_limit,
            budget.elapsed()
            + config.FALLBACK_TIME_LIMIT,
        )

        class FallbackBudget:

            def soft_expired(inner_self):

                return (
                    budget.elapsed() >= stop_at
                    or budget.soft_expired()
                )

        local_budget = FallbackBudget()

        for target in moves:

            if local_budget.soft_expired():

                break

            score = self.territory_agent.evaluate(
                target,
                obs,
                blocked,
                local_budget,
            )

            if local_budget.soft_expired():

                break

            if score > best_score:

                best_score = score

                best_action = Action.move(
                    target
                )

        return best_action

    def should_search(
        self,
        obs,
        budget,
    ):

        if not config.SEARCH_ENABLED:

            return False

        if budget.soft_expired():

            return False

        remaining = (
            budget.soft_limit
            - budget.elapsed()
        )

        if remaining < config.SEARCH_MIN_REMAINING:

            return False

        if (
            config.SEARCH_VISIBLE_OPPONENT_ONLY
            and obs.opponent_pos is None
        ):

            return False

        if (
            config.SEARCH_SKIP_ACTIVE_BOMB
            and obs.bomb_pos is not None
        ):

            return False

        if obs.has_bomb:

            return False

        if obs.bomb_pickup:

            return False

        if self.belief.opponent_may_have_bomb:

            return False

        return True

    def decide(
        self,
        obs: Observation,
        latency: float = 0.0,
    ) -> Action:

        budget = TimeBudget(latency)
        budget.soft_limit = min(
            budget.soft_limit,
            config.SEARCH_TIME_LIMIT,
        )

        if obs.turn == 1:

            self.reset()

        self.stats.turns += 1

        moves = legal_observed_moves(obs)

        if not moves:

            raise ValueError(
                "No legal moves available"
            )

        fallback_action = Action.move(
            moves[0]
        )

        try:

            fallback_action = self.fallback(
                obs,
                budget,
            )
            if config.BOMB_STRATEGY_ENABLED:

                bomb_stop = min(
                    budget.soft_limit,
                    budget.elapsed()
                    + config.BOMB_EVALUATION_TIME,
                )

                class BombBudget:

                    def soft_expired(inner_self):

                        return (
                            budget.elapsed() >= bomb_stop
                            or budget.soft_expired()
                        )

                fallback_action = choose_bomb_action(
                    obs,
                    self.belief,
                    fallback_action,
                    BombBudget(),
                )

                if fallback_action.kind == "place_bomb":

                    return self.finish(
                        fallback_action,
                        budget,
                    )
            if len(moves) == 1:

                return self.finish(
                    fallback_action,
                    budget,
                )

            if not self.should_search(
                obs,
                budget,
            ):

                return self.finish(
                    fallback_action,
                    budget,
                )

            opponent = obs.opponent_pos

            if opponent is None:

                return self.finish(
                    fallback_action,
                    budget,
                )

            known_trails = (
                self.belief.known_trails
                | self.belief.my_trails
            )

            state = from_observation(
                obs,
                opponent,
                known_trails,
            )

            fallback_index = pos_to_index(
                fallback_action.target
            )

            result = iterative_deepening(
                state=state,
                budget=budget,
                max_depth=config.SEARCH_MAX_DEPTH,
                fallback=fallback_index,
            )

            self.stats.total_nodes += result.nodes

            self.stats.total_cutoffs += (
                result.cutoffs
            )

            self.stats.total_cache_hits += (
                result.cache_hits
            )

            if result.timed_out:

                self.stats.search_timeouts += 1

            if (
                result.depth == 0
                or result.move is None
            ):

                return self.finish(
                    fallback_action,
                    budget,
                )

            target = index_to_pos(
                result.move
            )

            if target not in moves:

                return self.finish(
                    fallback_action,
                    budget,
                )

            self.stats.total_depth += (
                result.depth
            )

            self.stats.max_depth = max(
                self.stats.max_depth,
                result.depth,
            )

            return self.finish(
                Action.move(target),
                budget,
                used_search=True,
            )

        except Exception as exc:

            self.stats.search_errors += 1

            self.last_error = repr(exc)

            return self.finish(
                fallback_action,
                budget,
            )

    def get_stats(self):

        average_depth = 0.0

        if self.stats.search_turns > 0:

            average_depth = (
                self.stats.total_depth
                / self.stats.search_turns
            )

        return {
            "turns": self.stats.turns,
            "search_turns": self.stats.search_turns,
            "fallback_turns": self.stats.fallback_turns,
            "search_errors": self.stats.search_errors,
            "search_timeouts": self.stats.search_timeouts,
            "total_nodes": self.stats.total_nodes,
            "total_cutoffs": self.stats.total_cutoffs,
            "total_cache_hits": self.stats.total_cache_hits,
            "average_depth": average_depth,
            "max_depth": self.stats.max_depth,
            "max_decision_time": self.stats.max_decision_time,
            "last_error": self.last_error,
        }

    def __call__(self, obs):

        return self.decide(obs)

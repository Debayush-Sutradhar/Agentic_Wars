

from dataclasses import dataclass
from collections import OrderedDict

from src.config import TRANSPOSITION_MAX_ENTRIES
from src.search_state import SearchState


@dataclass(frozen=True, slots=True)
class TableEntry:

    score: float


class TranspositionTable:

    def __init__(
        self,
        max_entries=TRANSPOSITION_MAX_ENTRIES,
    ):

        if max_entries < 1:

            raise ValueError(
                "Cache capacity must be positive"
            )

        self.max_entries = max_entries

        self.table = OrderedDict()

        self.hits = 0
        self.misses = 0
        self.stores = 0
        self.evictions = 0

    def get(
        self,
        state: SearchState,
        depth: int,
    ) -> TableEntry | None:

        key = (state, depth)

        entry = self.table.get(key)

        if entry is None:

            self.misses += 1

            return None

        self.hits += 1

        self.table.move_to_end(key)

        return entry

    def store(
        self,
        state: SearchState,
        depth: int,
        score: float,
    ):

        key = (state, depth)

        self.table[key] = TableEntry(
            score=score,
        )

        self.table.move_to_end(key)

        self.stores += 1

        while len(self.table) > self.max_entries:

            self.table.popitem(last=False)

            self.evictions += 1

    def clear(self):

        self.table.clear()

        self.hits = 0
        self.misses = 0
        self.stores = 0
        self.evictions = 0

    def size(self) -> int:

        return len(self.table)

    def hit_rate(self) -> float:

        total = self.hits + self.misses

        if total == 0:

            return 0.0

        return self.hits / total

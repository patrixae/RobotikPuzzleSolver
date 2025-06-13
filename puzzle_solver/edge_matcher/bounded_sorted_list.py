from dataclasses import dataclass
from sortedcontainers import SortedList

@dataclass
class Quadruple:
    match_val: float
    x1: int
    x2: int
    y1: int
    y2: int

class BoundedSortedList:
    def __init__(self, key, maxlen: int):
        self.key = key
        self.maxlen = maxlen
        self._list = SortedList(key=self._wrapped_key)

    def _wrapped_key(self, item):
        k = self.key(item)
        return -k

    def add(self, item):
        self._list.add(item)
        if len(self._list) > self.maxlen:
            self._list.pop(-1)

    def __iter__(self):
        return iter(self._list)

    def __len__(self):
        return len(self._list)

    def __getitem__(self, i):
        return self._list[i]

    def __repr__(self):
        return repr(list(self._list))

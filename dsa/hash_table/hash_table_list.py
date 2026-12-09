from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeIs

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


@dataclass(frozen=True, slots=True)
class SlotEntry[K: str, V]:
    key: K
    value: V


@dataclass(frozen=True, slots=True)
class Occupied[K: str, V]:
    entry: SlotEntry[K, V]


@dataclass(frozen=True, slots=True)
class Tombstone:
    pass


@dataclass(frozen=True, slots=True)
class Empty:
    pass


TOMBSTONE = Tombstone()
EMPTY = Empty()

type Slot[K: str, V] = Occupied[K, V] | Tombstone | Empty


def is_occupied[K: str, V](slot: Slot[K, V]) -> TypeIs[Occupied[K, V]]:
    match slot:
        case Occupied():
            return True
        case _:
            return False


def is_tombstone[K: str, V](slot: Slot[K, V]) -> TypeIs[Tombstone]:
    match slot:
        case Tombstone():
            return True
        case _:
            return False


def is_empty[K: str, V](slot: Slot[K, V]) -> TypeIs[Empty]:
    match slot:
        case Empty():
            return True
        case _:
            return False


class HashTableList[K: str, V]:
    """HashTable implemented using list - Open Addressing."""

    buckets: list[Slot[K, V]]
    _keys: set[K]
    _occupied_count: int
    _tombstones_count: int
    _capacity: int

    def __init__(self, capacity: int = 8) -> None:
        self._capacity = capacity
        self.buckets: list[Slot[K, V]] = [EMPTY] * self._capacity
        self._keys = set()
        self._occupied_count = 0
        self._tombstones_count = 0

    def __len__(self) -> int:
        return len(self._keys)

    def __setitem__(self, key: K, value: V) -> None:
        self.set(key, value)

    def __getitem__(self, key: K) -> V | None:
        return self.get(key)

    def __delitem__(self, key: K) -> None:
        self.delete(key)

    def __iter__(self) -> Iterator[K]:
        for e in self._iter_entries():
            yield e.key

    def __contains__(self, key: K) -> bool:
        return self.has(key)

    def _iter_entries(self) -> Iterator[SlotEntry[K, V]]:
        return (s.entry for s in self.buckets if is_occupied(s))

    def _map_entries[R](self, fn: Callable[[SlotEntry[K, V]], R]) -> list[R]:
        return [fn(e) for e in self._iter_entries()]

    def _change_occupied(self, delta: int = 1) -> None:
        self._occupied_count += delta

    def _change_tombstones(self, delta: int = 1) -> None:
        self._tombstones_count += delta

    def load_factor(self) -> float:
        return ((self._occupied_count + self._tombstones_count) / self._capacity) * 100

    def hash(self, key: K) -> int:
        return sum(ord(char) for char in key) % self._capacity

    def _probe(self, start_index: int, step: int) -> int:
        return (start_index + step) % self._capacity

    def set(self, key: K, value: V) -> None:
        start_index = self.hash(key)
        first_tombstone: int | None = None
        occupied = Occupied(SlotEntry(key, value))

        for step in range(self._capacity):
            index = self._probe(start_index, step)
            slot = self.buckets[index]

            match slot:
                case Occupied(SlotEntry(entry_key, _)):
                    if key == entry_key:
                        self.buckets[index] = occupied
                        return None
                case Tombstone():
                    if first_tombstone is None:
                        first_tombstone = index
                case Empty():
                    target = index
                    if first_tombstone is not None:
                        target = first_tombstone
                        self._change_tombstones(-1)

                    self.buckets[target] = occupied
                    self._change_occupied(1)
                    self._keys.add(key)
                    return None

        if first_tombstone is None:
            raise OverflowError("HashTable is full")

        self._keys.add(key)
        self._change_occupied(1)
        self._change_tombstones(-1)
        self.buckets[first_tombstone] = occupied

        return None

    def get(self, key: K) -> V | None:
        start_index = self.hash(key)

        for step in range(self._capacity):
            index = self._probe(start_index, step)
            slot = self.buckets[index]

            match slot:
                case Occupied(SlotEntry(entry_key, value)):
                    if key == entry_key:
                        return value
                case Tombstone():
                    continue
                case Empty():
                    return None

        return None

    def delete(self, key: K) -> None:
        self._keys.discard(key)
        start_index = self.hash(key)

        for step in range(self._capacity):
            index = self._probe(start_index, step)
            slot = self.buckets[index]

            match slot:
                case Occupied(SlotEntry(entry_key, _)):
                    if key == entry_key:
                        self.buckets[index] = TOMBSTONE
                        self._change_occupied(-1)
                        self._change_tombstones(1)
                case Tombstone():
                    continue
                case Empty():
                    return None

        return None

    def has(self, key: K) -> bool:
        start_index = self.hash(key)

        for step in range(self._capacity):
            index = self._probe(start_index, step)
            slot = self.buckets[index]

            match slot:
                case Occupied(SlotEntry(entry_key, _)):
                    if key == entry_key:
                        return True
                case Tombstone():
                    continue
                case Empty():
                    return False
        return False

    def get_keys(self) -> list[K]:
        return self._map_entries(lambda entry: entry.key)

    def get_values(self) -> list[V]:
        return self._map_entries(lambda entry: entry.value)

    def to_string(self, stringifier: Callable[[K, V], str] | None = None) -> str:
        cb: Callable[[K, V], str] = (
            stringifier if callable(stringifier) else lambda _key, value: f"{value}"
        )
        return ",".join(cb(entry.key, entry.value) for entry in self._iter_entries())

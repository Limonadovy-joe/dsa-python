from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


class HashTableStorage[K, V](Protocol):
    """Storage backend contract for HashTable."""

    def __len__(self) -> int: ...

    def __iter__(self) -> Iterator[K]: ...

    def hash(self, key: K) -> int: ...

    def set(self, key: K, value: V) -> None: ...

    def get(self, key: K) -> V | None: ...

    def delete(self, key: K) -> None: ...

    def has(self, key: K) -> bool: ...

    def get_keys(self) -> list[K]: ...

    def get_values(self) -> list[V]: ...

    def to_string(self, stringifier: Callable[[K, V], str] | None = None) -> str: ...


class HashTable[K, V]:
    _storage: HashTableStorage[K, V]

    def __init__(self, storage: HashTableStorage[K, V]) -> None:
        self._storage = storage

    def __setitem__(self, key: K, value: V) -> None:
        self._storage.set(key, value)

    def __getitem__(self, key: K) -> V | None:
        return self._storage.get(key)

    def __delitem__(self, key: K) -> None:
        self._storage.delete(key)

    def __contains__(self, key: K) -> bool:
        return self._storage.has(key)

    def __len__(self) -> int:
        return len(self._storage)

    def __iter__(self) -> Iterator[K]:
        return iter(self._storage)

    def __str__(self) -> str:
        return self._storage.to_string()

    def hash(self, key: K) -> int:
        return self._storage.hash(key)

    def set(self, key: K, value: V) -> None:
        self._storage.set(key, value)

    def get(self, key: K) -> V | None:
        return self._storage.get(key)

    def delete(self, key: K) -> None:
        self._storage.delete(key)

    def has(self, key: K) -> bool:
        return self._storage.has(key)

    def keys(self) -> list[K]:
        return self._storage.get_keys()

    def values(self) -> list[V]:
        return self._storage.get_values()

    def is_empty(self) -> bool:
        return len(self._storage) == 0

    def to_string(self, stringifier: Callable[[K, V], str] | None = None) -> str:
        return self._storage.to_string(stringifier)

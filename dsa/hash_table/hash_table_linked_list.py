from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import TYPE_CHECKING, Concatenate, Literal

from dsa.linked_lists import LinkedList
from utils.comparator.comparator import Comparator

if TYPE_CHECKING:
    from collections.abc import Iterator

type KeyAction = Literal["save", "discard"]
type ChainEntry[K, V] = tuple[K, V]
type Bucket[K, V] = LinkedList[ChainEntry[K, V]]


def _compare_chain_entry[K: str, V](
    entry_a: ChainEntry[K, V], entry_b: ChainEntry[K, V]
) -> int:
    key_a, key_b = entry_a[0], entry_b[0]
    return Comparator.default_compare(key_a, key_b)


type _KeyMethod[K: str, V, **P, R] = Callable[
    Concatenate[HashTableLinkedList[K, V], K, P], R
]


def _manage_key[K: str, V, **P, R](
    action: KeyAction,
) -> Callable[[_KeyMethod[K, V, P, R]], _KeyMethod[K, V, P, R]]:
    """Keep ``_keys`` in sync with a method whose first argument is the key."""

    def decorator(fn: _KeyMethod[K, V, P, R]) -> _KeyMethod[K, V, P, R]:
        @wraps(fn)
        def wrapper(
            self: HashTableLinkedList[K, V],
            key: K,
            /,
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> R:
            res = fn(self, key, *args, **kwargs)
            if action == "save":
                self._set_key(key)
            else:
                self._discard_key(key)
            return res

        return wrapper

    return decorator


class HashTableLinkedList[K: str, V]:
    """HashTable implemented using LinkedList - Closed Addressing."""

    buckets: list[Bucket[K, V]]
    _keys: set[K]

    def __init__(self, capacity: int = 32) -> None:
        self.buckets = [
            LinkedList[ChainEntry[K, V]](_compare_chain_entry) for _ in range(capacity)
        ]
        self._keys = set()

    def __setitem__(self, key: K, value: V) -> None:
        self.set(key, value)

    def __getitem__(self, key: K) -> V | None:
        return self.get(key)

    def __delitem__(self, key: K) -> None:
        self.delete(key)

    def __iter__(self) -> Iterator[K]:
        for bucket in self._iter_buckets():
            for k, _ in bucket:
                yield k

    def _iter_buckets(self) -> Iterator[Bucket[K, V]]:
        for index in {self._index(key) for key in self._keys}:
            yield self.buckets[index]

    def __contains__(self, key: K) -> bool:
        return self.has(key)

    def __len__(self) -> int:
        return len(self._keys)

    def _index(self, key: K) -> int:
        return self.hash(key)

    def _bucket(self, key: K) -> Bucket[K, V]:
        return self.buckets[self._index(key)]

    def _set_key(self, key: K) -> None:
        self._keys.add(key)

    def _discard_key(self, key: K) -> None:
        self._keys.discard(key)

    def hash(self, key: K) -> int:
        return sum(ord(char) for char in key) % len(self.buckets)

    @_manage_key("save")
    def set(self, key: K, value: V) -> None:
        key_value = (key, value)
        ll = self._bucket(key)
        node = ll.find(key_value)
        if node:
            node.value = key_value
        else:
            ll.append((key, value))

    def get(self, key: K) -> V | None:
        ll = self._bucket(key)
        node = ll.find_if(lambda entry: entry[0] == key)
        return node.value[1] if node else None

    @_manage_key("discard")
    def delete(self, key: K) -> None:
        self._bucket(key).delete_if(lambda entry: entry[0] == key)

    def get_keys(self) -> list[K]:
        return list(self._keys)

    def has(self, key: K) -> bool:
        return any(key == k for k in self._keys)

    # TODO
    # performance research
    # guess the time and space asymptotic complexity of this method
    def _values(self) -> list[V]:
        bucket_indices = {self._index(key) for key in self._keys}
        return [v for u_hash in bucket_indices for _, v in self.buckets[u_hash]]

    def _entries(self) -> list[ChainEntry[K, V]]:
        bucket_indices = {self._index(key) for key in self._keys}
        return [entry for index in bucket_indices for entry in self.buckets[index]]

    def get_values(self) -> list[V]:
        return self._values()

    def to_string(self, stringifier: Callable[[K, V], str] | None = None) -> str:
        cb: Callable[[K, V], str] = (
            stringifier if callable(stringifier) else lambda _key, value: f"{value}"
        )
        return ",".join(cb(key, value) for key, value in self._entries())

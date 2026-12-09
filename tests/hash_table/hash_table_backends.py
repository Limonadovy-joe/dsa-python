"""HashTable backends under test, shared by unit, integration and performance tests."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from dsa.hash_table import HashTable, HashTableLinkedList, HashTableList

if TYPE_CHECKING:
    from collections.abc import Iterable


class MakeHashTable(Protocol):
    """Build a fresh hash table, optionally pre-filled with ``(key, value)`` items."""

    def __call__[T](self, items: Iterable[tuple[str, T]] = ()) -> HashTable[str, T]: ...


def _fill[T](
    hash_table: HashTable[str, T], items: Iterable[tuple[str, T]]
) -> HashTable[str, T]:
    for key, value in items:
        hash_table.set(key, value)
    return hash_table


def linked_list_hash_table[T](
    items: Iterable[tuple[str, T]] = (),
) -> HashTable[str, T]:
    return _fill(HashTable(HashTableLinkedList[str, T]()), items)


def list_hash_table[T](items: Iterable[tuple[str, T]] = ()) -> HashTable[str, T]:
    return _fill(HashTable(HashTableList[str, T]()), items)


# Adding a backend here runs every hash_table test against it.
BACKENDS: dict[str, MakeHashTable] = {
    "linked_list": linked_list_hash_table,
    "list": list_hash_table,
}

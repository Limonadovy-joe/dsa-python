"""Temporary tests for HashTableLinkedList; replaced by the HashTable backend suite."""

from __future__ import annotations

import pytest

from dsa.hash_table import HashTableLinkedList

# _keys is a set, so key/value/to_string order is undefined: always compare sorted.


def test_empty_table_has_no_keys_or_values() -> None:
    table = HashTableLinkedList[str, int]()
    assert table.get_keys() == []
    assert table.get_values() == []
    assert table.to_string() == ""


def test_get_missing_key_returns_none() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    assert table.get("missing") is None


def test_has_missing_key_is_false() -> None:
    table = HashTableLinkedList[str, int]()
    assert not table.has("a")


def test_set_then_get_returns_value() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    assert table.get("a") == 1


def test_set_then_has_is_true() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    assert table.has("a")


def test_set_existing_key_overwrites_value() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.set("a", 2)
    assert table.get("a") == 2
    assert table.get_keys() == ["a"]
    assert table.get_values() == [2]


def test_empty_string_key_is_stored() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("", 7)
    assert table.get("") == 7
    assert table.has("")


def test_none_value_is_stored_and_has_is_true() -> None:
    table = HashTableLinkedList[str, int | None]()
    table.set("a", None)
    assert table.has("a")
    assert table.get("a") is None
    assert table.get_values() == [None]


@pytest.mark.parametrize("capacity", [1, 7, 32])
@pytest.mark.parametrize("key", ["", "a", "ab", "hello", "zzzzzzzzzz", "ěščř"])
def test_hash_is_within_capacity(capacity: int, key: str) -> None:
    table = HashTableLinkedList[str, int](capacity)
    assert 0 <= table.hash(key) < capacity


def test_hash_is_deterministic() -> None:
    table = HashTableLinkedList[str, int]()
    assert table.hash("hello") == table.hash("hello")


def test_hash_of_empty_string_is_zero() -> None:
    table = HashTableLinkedList[str, int]()
    assert table.hash("") == 0


def test_anagram_keys_collide_and_both_are_retrievable() -> None:
    table = HashTableLinkedList[str, int]()
    assert table.hash("ab") == table.hash("ba")
    table.set("ab", 1)
    table.set("ba", 2)
    assert table.get("ab") == 1
    assert table.get("ba") == 2


def test_capacity_one_keeps_every_key() -> None:
    table = HashTableLinkedList[str, int](capacity=1)
    for i in range(20):
        table.set(f"k{i}", i)
    for i in range(20):
        assert table.get(f"k{i}") == i
    assert sorted(table.get_keys()) == sorted(f"k{i}" for i in range(20))


def test_overwrite_in_shared_bucket_keeps_other_key() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("ab", 1)
    table.set("ba", 2)
    table.set("ab", 10)
    assert table.get("ab") == 10
    assert table.get("ba") == 2


def test_delete_removes_key_value_and_has() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.delete("a")
    assert table.get("a") is None
    assert not table.has("a")
    assert table.get_keys() == []
    assert table.get_values() == []


def test_delete_missing_key_is_a_noop() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.delete("missing")
    assert table.get("a") == 1
    assert table.get_keys() == ["a"]


def test_delete_one_colliding_key_keeps_the_other() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("ab", 1)
    table.set("ba", 2)
    table.delete("ab")
    assert table.get("ab") is None
    assert table.get("ba") == 2
    assert table.get_keys() == ["ba"]


def test_delete_then_set_again_works() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.delete("a")
    table.set("a", 2)
    assert table.get("a") == 2
    assert table.has("a")


def test_get_keys_lists_every_key_once() -> None:
    table = HashTableLinkedList[str, int]()
    for key, value in [("a", 1), ("b", 2), ("c", 3), ("a", 4)]:
        table.set(key, value)
    assert sorted(table.get_keys()) == ["a", "b", "c"]


def test_get_values_lists_every_value_once() -> None:
    table = HashTableLinkedList[str, int]()
    for key, value in [("a", 1), ("b", 2), ("c", 3)]:
        table.set(key, value)
    assert sorted(table.get_values()) == [1, 2, 3]


def test_get_values_with_colliding_keys_has_no_duplicates() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("ab", 1)
    table.set("ba", 2)
    assert sorted(table.get_values()) == [1, 2]


def test_to_string_default_uses_str() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.set("b", 2)
    assert sorted(table.to_string().split(",")) == ["1", "2"]


def test_to_string_uses_stringifier() -> None:
    table = HashTableLinkedList[str, int]()
    table.set("a", 1)
    table.set("b", 2)
    result = table.to_string(lambda _key, value: f"<{value}>")
    assert sorted(result.split(",")) == ["<1>", "<2>"]

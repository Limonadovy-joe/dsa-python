"""Tests for HashTableList (open addressing with linear probing and tombstones)."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from dsa.hash_table import HashTableList

# get_keys / get_values / to_string walk the buffer in slot order, which depends on
# the hash, so results are always compared sorted.
#
# hash(key) == sum(ord(c)) % capacity. With the default capacity 8:
#   "a" -> 1, "ab" / "ba" -> 3 (anagrams collide), "g" / "o" -> 7 (last slot).


@dataclass(frozen=True)
class _User:
    id: int
    name: str


def _table(*items: tuple[str, int]) -> HashTableList[str, int]:
    table = HashTableList[str, int]()
    for key, value in items:
        table.set(key, value)
    return table


# --- empty ---------------------------------------------------------------------


def test_empty_table_has_no_keys_or_values() -> None:
    table = HashTableList[str, int]()
    assert table.get_keys() == []
    assert table.get_values() == []
    assert table.to_string() == ""


def test_empty_table_get_returns_none_and_has_is_false() -> None:
    table = HashTableList[str, int]()
    assert table.get("a") is None
    assert not table.has("a")


def test_empty_table_load_factor_is_zero() -> None:
    assert HashTableList[str, int]().load_factor() == 0.0


# --- set / get / has -----------------------------------------------------------


def test_set_then_get_returns_value() -> None:
    table = _table(("a", 1))
    assert table.get("a") == 1
    assert table.has("a")


def test_get_missing_key_returns_none() -> None:
    table = _table(("a", 1))
    assert table.get("missing") is None
    assert not table.has("missing")


def test_set_existing_key_overwrites_value() -> None:
    table = _table(("a", 1), ("a", 2))
    assert table.get("a") == 2
    assert table.get_keys() == ["a"]
    assert table.get_values() == [2]


def test_overwrite_does_not_grow_load_factor() -> None:
    table = _table(("a", 1))
    before = table.load_factor()
    table.set("a", 2)
    assert table.load_factor() == before


def test_empty_string_key_is_stored() -> None:
    table = _table(("", 7))
    assert table.get("") == 7
    assert table.has("")


def test_none_value_is_stored_and_has_is_true() -> None:
    table = HashTableList[str, int | None]()
    table.set("a", None)
    assert table.has("a")
    assert table.get("a") is None
    assert table.get_values() == [None]


def test_object_value_returns_same_instance() -> None:
    alice = _User(1, "Alice")
    table = HashTableList[str, _User]()
    table.set("alice", alice)
    assert table.get("alice") is alice


# --- hash ----------------------------------------------------------------------


@pytest.mark.parametrize("capacity", [1, 7, 8, 32])
@pytest.mark.parametrize("key", ["", "a", "ab", "hello", "zzzzzzzzzz", "ěščř"])
def test_hash_is_within_capacity(capacity: int, key: str) -> None:
    table = HashTableList[str, int](capacity)
    assert 0 <= table.hash(key) < capacity


def test_hash_is_deterministic() -> None:
    table = HashTableList[str, int]()
    assert table.hash("hello") == table.hash("hello")


def test_hash_of_empty_string_is_zero() -> None:
    assert HashTableList[str, int]().hash("") == 0


# --- collisions / probing ------------------------------------------------------


def test_anagram_keys_collide_and_both_are_retrievable() -> None:
    table = HashTableList[str, int]()
    assert table.hash("ab") == table.hash("ba")
    table.set("ab", 1)
    table.set("ba", 2)
    assert table.get("ab") == 1
    assert table.get("ba") == 2


def test_overwrite_of_probed_key_keeps_the_other() -> None:
    table = _table(("ab", 1), ("ba", 2), ("ba", 20))
    assert table.get("ab") == 1
    assert table.get("ba") == 20
    assert sorted(table.get_values()) == [1, 20]


def test_probe_wraps_around_past_the_last_slot() -> None:
    table = HashTableList[str, int]()
    assert table.hash("g") == table.hash("o") == 7
    table.set("g", 1)
    table.set("o", 2)
    assert table.get("g") == 1
    assert table.get("o") == 2


# --- full table ----------------------------------------------------------------


def test_capacity_one_holds_one_key() -> None:
    table = HashTableList[str, int](capacity=1)
    table.set("a", 1)
    assert table.get("a") == 1
    assert table.load_factor() == 100.0


def test_set_new_key_on_full_table_raises_overflow_error() -> None:
    table = HashTableList[str, int](capacity=1)
    table.set("a", 1)
    with pytest.raises(OverflowError, match="full"):
        table.set("b", 2)
    assert table.get("a") == 1


def test_overwrite_on_full_table_does_not_raise() -> None:
    table = HashTableList[str, int](capacity=1)
    table.set("a", 1)
    table.set("a", 2)
    assert table.get("a") == 2


# --- delete / tombstones -------------------------------------------------------


def test_delete_removes_key_and_value() -> None:
    table = _table(("a", 1))
    table.delete("a")
    assert table.get("a") is None
    assert not table.has("a")
    assert table.get_keys() == []
    assert table.get_values() == []


def test_delete_missing_key_is_a_noop() -> None:
    table = _table(("a", 1))
    table.delete("missing")
    assert table.get("a") == 1
    assert table.get_keys() == ["a"]


def test_delete_on_empty_table_is_a_noop() -> None:
    table = HashTableList[str, int]()
    table.delete("a")
    assert table.get_keys() == []
    assert table.load_factor() == 0.0


def test_get_probes_past_tombstone() -> None:
    table = _table(("ab", 1), ("ba", 2))
    table.delete("ab")
    assert table.get("ab") is None
    assert table.get("ba") == 2
    assert table.has("ba")
    assert table.get_keys() == ["ba"]


def test_delete_leaves_a_tombstone_in_the_load_factor() -> None:
    table = _table(("a", 1))
    before = table.load_factor()
    table.delete("a")
    assert table.load_factor() == before


def test_delete_then_set_again_works() -> None:
    table = _table(("a", 1))
    table.delete("a")
    table.set("a", 2)
    assert table.get("a") == 2
    assert table.has("a")
    assert table.get_keys() == ["a"]


def test_set_into_tombstone_does_not_grow_load_factor() -> None:
    table = _table(("ab", 1), ("ba", 2))
    before = table.load_factor()
    table.delete("ab")
    table.set("ab", 3)
    assert table.load_factor() == before


def test_full_table_with_tombstone_accepts_new_key() -> None:
    table = HashTableList[str, int](capacity=1)
    table.set("a", 1)
    table.delete("a")
    table.set("b", 2)
    assert table.get("b") == 2
    assert table.get("a") is None


# --- get_keys / get_values / to_string -----------------------------------------


def test_get_keys_lists_every_key_once() -> None:
    table = _table(("a", 1), ("b", 2), ("c", 3), ("a", 4))
    assert sorted(table.get_keys()) == ["a", "b", "c"]


def test_get_values_lists_every_value_once() -> None:
    table = _table(("a", 1), ("b", 2), ("ab", 3), ("ba", 4))
    assert sorted(table.get_values()) == [1, 2, 3, 4]


def test_to_string_default_uses_str_of_value() -> None:
    table = _table(("a", 1), ("b", 2))
    assert sorted(table.to_string().split(",")) == ["1", "2"]


def test_to_string_stringifier_receives_value() -> None:
    table = HashTableList[str, _User]()
    table.set("alice", _User(1, "Alice"))
    table.set("bob", _User(2, "Bob"))
    result = table.to_string(lambda _key, user: user.name)
    assert sorted(result.split(",")) == ["Alice", "Bob"]


def test_to_string_stringifier_receives_key_and_value() -> None:
    table = _table(("a", 1), ("b", 2))
    result = table.to_string(lambda key, value: f"{key}={value}")
    assert sorted(result.split(",")) == ["a=1", "b=2"]


# --- len / iter ----------------------------------------------------------------


def test_len_counts_distinct_keys() -> None:
    table = _table(("a", 1), ("b", 2), ("a", 3))
    assert len(table) == 2


def test_iter_yields_every_key_once() -> None:
    table = _table(("a", 1), ("ab", 2), ("ba", 3))
    assert sorted(table) == ["a", "ab", "ba"]

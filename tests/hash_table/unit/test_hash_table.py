from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from dsa.hash_table import HashTable
    from tests.hash_table.hash_table_backends import MakeHashTable

# Every test below runs once per backend via the `make_hash_table` fixture.
# Key/value iteration order is undefined, so results are always compared sorted.

ITEMS = [("a", 1), ("b", 2), ("c", 3)]

SIZE_CASES = [
    pytest.param([], id="empty"),
    pytest.param([("a", 1)], id="single"),
    pytest.param(ITEMS, id="three"),
    pytest.param([("ab", 1), ("ba", 2)], id="colliding"),
]


@dataclass(frozen=True)
class _User:
    id: int
    name: str


ALICE = _User(1, "Alice")
BOB = _User(2, "Bob")


# --- __setitem__ / __getitem__ -------------------------------------------------


def test_setitem_then_getitem_returns_value(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    table["a"] = 1
    assert table["a"] == 1


def test_setitem_existing_key_overwrites(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1)])
    table["a"] = 2
    assert table["a"] == 2
    assert len(table) == 1


def test_getitem_missing_key_returns_none(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1)])
    assert table["missing"] is None


def test_getitem_on_empty_table_returns_none(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    assert table["a"] is None


def test_setitem_colliding_keys_keeps_both(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    table["ab"] = 1
    table["ba"] = 2
    assert table["ab"] == 1
    assert table["ba"] == 2


# --- __delitem__ ---------------------------------------------------------------


def test_delitem_removes_key(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1), ("b", 2)])
    del table["a"]
    assert table["a"] is None
    assert "a" not in table
    assert len(table) == 1


def test_delitem_missing_key_is_a_noop(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1)])
    del table["missing"]
    assert table["a"] == 1
    assert len(table) == 1


def test_delitem_colliding_key_keeps_the_other(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("ab", 1), ("ba", 2)])
    del table["ab"]
    assert table["ab"] is None
    assert table["ba"] == 2


# --- __contains__ --------------------------------------------------------------


def test_contains_present_key(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1)])
    assert "a" in table


def test_contains_missing_key(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1)])
    assert "b" not in table


def test_contains_key_with_none_value(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int | None] = make_hash_table([("a", None)])
    assert "a" in table


# --- __len__ / is_empty --------------------------------------------------------


@pytest.mark.parametrize("items", SIZE_CASES)
def test_len_counts_distinct_keys(
    make_hash_table: MakeHashTable, items: list[tuple[str, int]]
) -> None:
    table = make_hash_table(items)
    assert len(table) == len(items)


def test_len_ignores_overwrites(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1), ("a", 2), ("a", 3)])
    assert len(table) == 1


def test_new_table_is_empty(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    assert table.is_empty()


def test_is_empty_tracks_set_and_delete(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    table["a"] = 1
    assert not table.is_empty()
    del table["a"]
    assert table.is_empty()


# --- __iter__ ------------------------------------------------------------------


@pytest.mark.parametrize("items", SIZE_CASES)
def test_iter_yields_every_key_once(
    make_hash_table: MakeHashTable, items: list[tuple[str, int]]
) -> None:
    table = make_hash_table(items)
    assert sorted(table) == sorted(key for key, _ in items)


def test_iter_skips_deleted_keys(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table(ITEMS)
    del table["b"]
    assert sorted(table) == ["a", "c"]


# --- __str__ / to_string -------------------------------------------------------


def test_str_of_empty_table_is_empty(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    assert str(table) == ""


def test_str_joins_values(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table(ITEMS)
    assert sorted(str(table).split(",")) == ["1", "2", "3"]


def test_to_string_default_matches_str(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table(ITEMS)
    assert sorted(table.to_string().split(",")) == sorted(str(table).split(","))


def test_to_string_uses_stringifier(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1), ("b", 2)])
    result = table.to_string(lambda _key, value: f"<{value}>")
    assert sorted(result.split(",")) == ["<1>", "<2>"]


def test_to_string_stringifier_receives_original_value(
    make_hash_table: MakeHashTable,
) -> None:
    table = make_hash_table([("a", 1), ("b", 2)])
    result = table.to_string(lambda _key, value: str(value * 10))
    assert sorted(result.split(",")) == ["10", "20"]


def test_to_string_stringifier_receives_key_and_value(
    make_hash_table: MakeHashTable,
) -> None:
    table = make_hash_table([("a", 1), ("b", 2)])
    result = table.to_string(lambda key, value: f"{key}={value}")
    assert sorted(result.split(",")) == ["a=1", "b=2"]


# --- named methods -------------------------------------------------------------


def test_set_get_delete_has(make_hash_table: MakeHashTable) -> None:
    table: HashTable[str, int] = make_hash_table()
    table.set("a", 1)
    assert table.get("a") == 1
    assert table.has("a")
    table.delete("a")
    assert table.get("a") is None
    assert not table.has("a")


@pytest.mark.parametrize("items", SIZE_CASES)
def test_keys_lists_every_key_once(
    make_hash_table: MakeHashTable, items: list[tuple[str, int]]
) -> None:
    table = make_hash_table(items)
    assert sorted(table.keys()) == sorted(key for key, _ in items)


@pytest.mark.parametrize("items", SIZE_CASES)
def test_values_lists_every_value_once(
    make_hash_table: MakeHashTable, items: list[tuple[str, int]]
) -> None:
    table = make_hash_table(items)
    assert sorted(table.values()) == sorted(value for _, value in items)


def test_values_reflect_overwrite(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("a", 1), ("a", 2)])
    assert table.values() == [2]


@pytest.mark.parametrize("key", ["", "a", "ab", "hello", "ěščř"])
def test_hash_is_deterministic_and_non_negative(
    make_hash_table: MakeHashTable, key: str
) -> None:
    table: HashTable[str, int] = make_hash_table()
    assert table.hash(key) == table.hash(key)
    assert table.hash(key) >= 0


# --- object values -------------------------------------------------------------


def test_object_value_returns_same_instance(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("alice", ALICE)])
    assert table["alice"] is ALICE


def test_object_value_overwrite_replaces_instance(
    make_hash_table: MakeHashTable,
) -> None:
    table = make_hash_table([("user", ALICE)])
    table["user"] = BOB
    assert table["user"] is BOB
    assert table.values() == [BOB]


def test_object_values_lists_every_instance(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("alice", ALICE), ("bob", BOB)])
    assert sorted(table.values(), key=lambda user: user.id) == [ALICE, BOB]


def test_to_string_with_object_stringifier(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("alice", ALICE), ("bob", BOB)])
    result = table.to_string(lambda _key, user: user.name)
    assert sorted(result.split(",")) == ["Alice", "Bob"]


def test_contains_and_delete_with_object_value(make_hash_table: MakeHashTable) -> None:
    table = make_hash_table([("alice", ALICE), ("bob", BOB)])
    assert "alice" in table
    del table["alice"]
    assert "alice" not in table
    assert table["bob"] is BOB

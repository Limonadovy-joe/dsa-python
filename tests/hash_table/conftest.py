from __future__ import annotations

import pytest

from tests.hash_table.hash_table_backends import BACKENDS, MakeHashTable


@pytest.fixture(params=list(BACKENDS))
def hash_table_backend(request: pytest.FixtureRequest) -> str:
    return request.param  # type: ignore[no-any-return]


@pytest.fixture
def make_hash_table(hash_table_backend: str) -> MakeHashTable:
    return BACKENDS[hash_table_backend]

# SPDX-License-Identifier: Apache-2.0
"""Adapter happy-path + error-path tests for seoul_subway.

Constitution §IV: tests must NOT call the live Seoul Open API. The
network is blocked by the autouse fixture in conftest.py; happy-path
test monkey-patches httpx.AsyncClient.get to replay the recorded
fixture under tests/fixtures/.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import httpx
import pytest

from plugin_seoul_subway.adapter import adapter
from plugin_seoul_subway.schema import LookupInput, LookupOutput

_FIXTURE = (
    Path(__file__).parent / "fixtures" / "plugin.seoul_subway.lookup.json"
)


class _FakeResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return self._payload


@pytest.fixture
def env_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KOSMOS_SEOUL_OPEN_API_KEY", "test-key")


@pytest.fixture
def fixture_payload() -> dict[str, Any]:
    return json.loads(_FIXTURE.read_text(encoding="utf-8"))


@pytest.mark.asyncio
@pytest.mark.allow_network  # monkeypatched httpx — autouse block stays for sockets
async def test_adapter_happy_path(
    monkeypatch: pytest.MonkeyPatch,
    env_key: None,
    fixture_payload: dict[str, Any],
) -> None:
    async def _fake_get(self: httpx.AsyncClient, url: str, **_: Any) -> _FakeResponse:
        return _FakeResponse(fixture_payload)

    monkeypatch.setattr(httpx.AsyncClient, "get", _fake_get)

    result = await adapter(LookupInput(station_name="강남"))
    parsed = LookupOutput.model_validate(result)
    assert parsed.station_name == "강남"
    assert parsed.total_count >= 1
    assert any("강남" in a.arrival_message_ko for a in parsed.arrivals)


@pytest.mark.asyncio
async def test_adapter_missing_api_key_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("KOSMOS_SEOUL_OPEN_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="KOSMOS_SEOUL_OPEN_API_KEY"):
        await adapter(LookupInput(station_name="강남"))


def test_input_validation_rejects_empty_station() -> None:
    with pytest.raises(Exception):
        LookupInput(station_name="")


def test_input_validation_rejects_inverted_paging() -> None:
    # end_index < 1 is rejected by the constraint; this guards the contract.
    with pytest.raises(Exception):
        LookupInput(station_name="강남", end_index=0)

# SPDX-License-Identifier: Apache-2.0
"""KOSMOS plugin adapter for seoul_subway.

Layer 1 (green) — public data, no PII.

Calls the Seoul Open Data Plaza realtimeStationArrival endpoint:
http://swopenAPI.seoul.go.kr/api/subway/{KEY}/json/realtimeStationArrival/{START}/{END}/{STATION}

API key is read from the KOSMOS_SEOUL_OPEN_API_KEY environment variable
(no hardcoding per AGENTS.md hard rule). Free key registration:
https://data.seoul.go.kr/dataList/OA-12914/A/1/datasetView.do
"""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

import httpx

from .schema import LookupInput, LookupOutput

_ENDPOINT_TEMPLATE = (
    "http://swopenAPI.seoul.go.kr/api/subway/{key}/json/"
    "realtimeStationArrival/{start}/{end}/{station}"
)


def _build_tool() -> Any:
    from kosmos.tools.models import GovAPITool

    return GovAPITool(
        id="plugin.seoul_subway.lookup",
        name_ko="서울 지하철 실시간 도착 정보",
        ministry="OTHER",
        category=["교통", "지하철"],
        endpoint="http://swopenAPI.seoul.go.kr/api/subway/.../realtimeStationArrival",
        auth_type="api_key",
        input_schema=LookupInput,
        output_schema=LookupOutput,
        search_hint=(
            "서울 지하철 도착 정보 실시간 호선 station 환승 운행 metro / "
            "Seoul subway realtime arrival station line metro transfer"
        ),
        auth_level="AAL1",
        pipa_class="non_personal",
        is_irreversible=False,
        dpa_reference=None,
        is_personal_data=False,
        primitive="lookup",
        published_tier_minimum="digital_onepass_level1_aal1",
        nist_aal_hint="AAL1",
        is_concurrency_safe=True,
        cache_ttl_seconds=15,
        rate_limit_per_minute=20,
    )


_TOOL_CACHE: Any = None


def __getattr__(name: str) -> Any:
    """PEP 562 lazy TOOL."""
    global _TOOL_CACHE
    if name == "TOOL":
        if _TOOL_CACHE is None:
            _TOOL_CACHE = _build_tool()
        return _TOOL_CACHE
    raise AttributeError(name)

def _row_to_arrival(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "train_line_name_ko": row.get("subwayId", ""),
        "train_destination": row.get("trainLineNm", "").split(" - ")[0] or "미상",
        "arrival_time_seconds": int(row.get("barvlDt") or 0),
        "arrival_message_ko": row.get("arvlMsg2", ""),
        "direction": row.get("updnLine") or "미상",
    }


async def adapter(payload: LookupInput) -> dict[str, Any]:
    api_key = os.environ.get("KOSMOS_SEOUL_OPEN_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "KOSMOS_SEOUL_OPEN_API_KEY env var is required "
            "(see https://data.seoul.go.kr to register a free key)."
        )

    url = _ENDPOINT_TEMPLATE.format(
        key=api_key,
        start=payload.start_index,
        end=payload.end_index,
        station=quote(payload.station_name, safe=""),
    )
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        body = response.json()

    rows = body.get("realtimeArrivalList") or []
    total = int(
        body.get("errorMessage", {}).get("total")
        or body.get("RESULT", {}).get("total")
        or len(rows)
    )
    return {
        "station_name": payload.station_name,
        "arrivals": [_row_to_arrival(r) for r in rows],
        "total_count": total,
    }

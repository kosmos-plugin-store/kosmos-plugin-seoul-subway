# SPDX-License-Identifier: Apache-2.0
"""Pydantic v2 schemas for the seoul_subway lookup primitive.

Models mirror the realtimeStationArrival response from Seoul Open Data
Plaza's subway API (http://swopenAPI.seoul.go.kr/api/subway/.../realtimeStationArrival).
Field-level Korean descriptions match the upstream documentation
(`서울특별시 지하철 실시간 도착정보`); per FR-025 only description text
is Korean, identifier names remain English.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LookupInput(BaseModel):
    """Input for `seoul_subway.lookup` — station name + paging window."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    station_name: str = Field(
        min_length=1,
        max_length=64,
        description="역 이름 한국어 (예: '강남', '시청', '서울역'). UTF-8 그대로 전달.",
    )
    start_index: int = Field(
        default=0,
        ge=0,
        le=999,
        description="페이징 시작 index (0 부터). 기본 0.",
    )
    end_index: int = Field(
        default=10,
        ge=1,
        le=1000,
        description="페이징 끝 index (포함). 기본 10. start_index 보다 커야 함.",
    )


class SubwayArrival(BaseModel):
    """단일 도착 정보 row."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    train_line_name_ko: str = Field(description="호선 한국어 이름 (예: '2호선', '신분당선').")
    train_destination: str = Field(description="종착역 한국어 이름.")
    arrival_time_seconds: int = Field(
        ge=0,
        description="도착 예정까지 남은 초 (0 = 곧 도착).",
    )
    arrival_message_ko: str = Field(description="시민 표시용 한국어 메시지 (예: '곧 도착').")
    direction: str = Field(description="진행 방향 ('상행' / '하행' / '내선' / '외선').")


class LookupOutput(BaseModel):
    """`seoul_subway.lookup` 응답."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    station_name: str = Field(description="질의한 역 이름 (echo).")
    arrivals: list[SubwayArrival] = Field(
        default_factory=list,
        description="도착 정보 목록. 비어있으면 해당 역에 도착 예정 열차가 없음.",
    )
    total_count: int = Field(
        ge=0,
        description="전체 도착 정보 row 수 (페이징 외 합계).",
    )

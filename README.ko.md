# kosmos-plugin-seoul-subway

> KOSMOS 플러그인 — 서울특별시 지하철 실시간 도착 정보 (`seoul_subway.lookup`).

서울 열린데이터광장의 [실시간 지하철 도착정보 API](https://data.seoul.go.kr/dataList/OA-12914/A/1/datasetView.do) 를 KOSMOS 의 `lookup` primitive 로 노출합니다.

## 설치

```bash
kosmos plugin install seoul-subway
```

## 키 발급

서울 열린데이터광장에서 **실시간 지하철 도착정보** 인증키를 발급받아 환경변수로 설정:

```bash
export KOSMOS_SEOUL_OPEN_API_KEY="발급받은-인증키"
```

## 개발

```bash
uv sync
uv run pytest
```

테스트는 `tests/fixtures/plugin.seoul_subway.lookup.json` 을 replay 하므로 키 없이도 통과합니다 (Constitution §IV).

## 사용 예시

```python
from plugin_seoul_subway.adapter import adapter
from plugin_seoul_subway.schema import LookupInput

result = await adapter(LookupInput(station_name="강남"))
for arrival in result["arrivals"]:
    print(arrival["arrival_message_ko"])
```

## 라이선스

Apache-2.0.

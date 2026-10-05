# ADR-0004: ASGI 서버는 uvicorn[standard]를 쓴다 ("Granian RSGI 도입" 주장은 채택하지 않는다)

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0004 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** |
| 관련 문서 | `../ARCHITECTURE.md` §4 · `../REQUIREMENTS.md` NFR-01, NFR-07 |

## 배경

ASGI 서버는 Python 비동기 웹 앱(FastAPI 등)을 실제로 네트워크에 연결해 실행하는 프로그램이다. 후보는 uvicorn, hypercorn, Granian이다. Granian은 Rust로 만든 서버로, 자체 프로토콜 RSGI가 빠르다고 알려져 있다.

## 근거

- *"Granian RSGI 는 ASGI 와 별개 프로토콜 — FastAPI 는 ASGI 앱이므로 Granian 에서 `--interface asgi` 로만 동작하고 RSGI 의 성능 이점 … 을 얻을 수 없다."* (`P5_streaming/research_async_concurrent.json` `_pitfall`, PS)
- *"long-I/O(100ms, c=512) 체제에서는 Granian RSGI 5,015 / Granian ASGI 5,067 / uvicorn+httptools 5,053 / hypercorn 4,977 / gunicorn ASGI 4,898 rps 로 전부 ~5000 rps 로 수렴"* — Granian 2.8.1 벤치마크 기준판 (`P5_streaming/research_fastapi_streaming.json` superseded.current, PS)
- 같은 기록에 따르면 짧은 요청에서는 Granian이 1.25x~17x 우위다. 그러나 SSE 장기 연결은 long-I/O 체제에 해당한다.

## 결정

uvicorn[standard](uvloop·httptools 포함)를 쓴다. "Granian RSGI를 도입해 성능을 높였다"는 주장은 하지 않는다.

## 결과

- 면접 소재: "벤치마크 순위가 워크로드 체제에 따라 뒤집힌다. 이 서비스는 long-I/O 체제라서 서버 선택이 병목이 아니다"를 측정으로 보일 수 있다.
- 선택 실험: `../BASELINE.md` M-06 조건에서 uvicorn과 Granian(ASGI 모드)을 한 번 비교해, 수렴 여부를 직접 확인할 수 있다. 결과가 리서치와 다르면 이 ADR을 고친다.

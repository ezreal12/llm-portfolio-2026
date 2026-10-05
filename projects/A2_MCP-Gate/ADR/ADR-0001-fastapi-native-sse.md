# ADR-0001: SSE는 FastAPI 네이티브 `EventSourceResponse`를 쓴다 (sse_starlette 사용 안 함)

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0001 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** |
| 관련 문서 | `../ARCHITECTURE.md` · `../API_SPEC.md` §6 · `../REQUIREMENTS.md` NFR-07 |

## 배경

SSE(Server-Sent Events)는 서버가 HTTP 연결 하나로 이벤트를 계속 보내는 방식이다. MCP Streamable HTTP는 이 방식으로 서버→클라이언트 메시지를 보낸다. FastAPI에서 SSE를 구현하는 방법은 두 가지다.
- 외부 라이브러리 `sse_starlette`
- FastAPI 0.135.0부터 내장된 `fastapi.sse.EventSourceResponse` / `ServerSentEvent`

## 근거

- *"SSE 가 FastAPI 0.135.0+ 부터 1급 기능 … `Cache-Control: no-cache` 와 `X-Accel-Buffering: no` 자동 설정 … 따라서 sse-starlette 불필요"* (`P5_streaming/research_fastapi_streaming.json`, PS — 해당 항목은 `still_valid`)
- 리서치 기준 현행 FastAPI는 0.141.1이다.
- *"Sends a 'keep alive' ping comment every 15 seconds when no messages"* (같은 파일)
- `INTEGRATION_MAP.md`(CwC) 결함 9: 초판은 `sse_starlette`를 썼고 heartbeat·Last-Event-ID·abort가 없었다. 교정판은 `fastapi.sse.EventSourceResponse`로 바꿨다.
- `../../PORTFOLIO_PROJECTS.md` §7-5는 `sse_starlette`를 "쓰지 말 것" 목록에 둔다.

## 결정

FastAPI ≥ 0.135.0의 `EventSourceResponse`를 사용한다. 이벤트 `id`는 `ServerSentEvent(id=…)`로 지정한다(재개용, ADR-0002).

## 결과

- 장점: 의존성 하나 감소, 프록시 버퍼링 회피 헤더와 keepalive를 직접 구현하지 않아도 됨.
- 확인 필요: keepalive 간격·메시지를 바꾸는 파라미터 이름(`ping=` 등)은 `INTEGRATION_MAP.md` §0.1이 미검증으로 분류했다.
  > ⏸ 보류(웹 리서치 필요): [B-07] `EventSourceResponse`의 ping 간격·메시지 조정 파라미터 이름과 기본값.
- MCP SDK의 전송 구현을 쓰기로 하면(ADR-0005), SDK가 SSE를 직접 처리할 수 있다. 그 경우 이 결정은 "SDK 밖에서 SSE를 다룰 때"에만 적용된다.

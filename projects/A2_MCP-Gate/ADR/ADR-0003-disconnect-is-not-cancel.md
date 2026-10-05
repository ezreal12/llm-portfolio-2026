# ADR-0003: 클라이언트 연결 끊김은 취소가 아니다. 취소는 CancelledNotification으로만 한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0003 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** |
| 관련 문서 | `../REQUIREMENTS.md` FR-07 · `../ARCHITECTURE.md` §3-3, §3-4 · `../PROTOCOL_COMPLIANCE.md` P-02 |

## 배경

일반적인 LLM 스트리밍 API는 클라이언트가 연결을 끊으면 생성을 멈춘다. GPU 자원을 회수하기 위해서다. 그런데 MCP에는 재개(FR-05)가 있다. 끊김을 곧 취소로 처리하면 재개할 작업이 이미 사라진다.

## 근거

- *"On client disconnect do NOT treat that as cancellation; instead, honour CancelledNotification sent over POST. Optionally mark the SSE stream resumable so reconnects can pick up where they left off."* (`P5_streaming/research_v2_mcp_streamable_http.json` server_side_patterns, CURRENT)
- *"can cancel via CancelledNotification without server needing to disambiguate 'client went away' from 'work finished'."* (같은 파일)
- 취소 전파의 함정: *"`await anyio.sleep(0)` 이 없는 async generator 는 취소 불가 … 취소를 감지하면 엔진 측 abort … 까지 호출해 KV 캐시와 슬롯을 실제로 회수한다. (1)만 하고 (2)를 빼면 Python 태스크는 죽지만 엔진 시퀀스는 살아 있을 수 있다."* (`P5_streaming/research_async_concurrent.json` `_pitfall`, PS — `still_valid`)

## 결정

1. 연결 끊김: 도구 작업을 계속한다. 이후 이벤트는 이벤트 로그(ADR-0002)에 쌓는다. 재연결하면 재개한다.
2. 취소: POST로 온 CancelledNotification을 받았을 때만 대상 작업을 취소한다.
3. 취소 전파: 스트리밍 제너레이터의 yield 사이에 `await anyio.sleep(0)`을 넣어 취소 지점을 만든다. 하위 LLM 스트리밍 HTTP 연결을 닫아 엔진 쪽 중단을 유도한다.
4. 고아 작업 방지: 세션이 종료(DELETE)되거나 만료되면 그 세션의 작업을 취소한다. 끊긴 뒤 재연결 없이 일정 시간이 지난 작업에도 상한을 둔다. 값은 측정 후 정한다 (추론).

## 결과

- 끊김 뒤에도 작업이 돌기 때문에 자원 점유가 늘 수 있다. §4의 상한으로 제한한다.
- CancelledNotification의 정확한 메서드 이름과 필드는 사양 대조가 필요하다.
  > ⏸ 보류(웹 리서치 필요): [B-03] 취소 알림의 메서드 이름·파라미터, 진행 알림 필드.
- LLM 서버가 HTTP 연결 종료를 받고 실제로 생성을 멈추는지는 엔진마다 다르다 (추론). 시연에서는 확인한 사실만 보고한다.

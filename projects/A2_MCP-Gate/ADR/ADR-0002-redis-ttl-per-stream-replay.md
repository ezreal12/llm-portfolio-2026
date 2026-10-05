# ADR-0002: 스트림별 이벤트 로그를 Redis에 TTL로 저장해 `Last-Event-ID` 재개를 구현한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0002 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** (Redis 배포판·버전은 보류) |
| 관련 문서 | `../REQUIREMENTS.md` FR-05, NFR-03 · `../API_SPEC.md` §6~7 · `../SECURITY.md` C-05, C-06 |

## 배경

연결이 끊긴 클라이언트가 `Last-Event-ID`로 재연결하면, 서버는 그 이후 이벤트를 다시 보내야 한다(FR-05). 그러려면 보낸 이벤트를 어딘가에 보관해야 한다.

## 근거

- 사양: *"replay only the events that would have been sent on that specific stream after that id; do not replay events that would have been on a different stream."* (`P5_streaming/research_v2_mcp_streamable_http.json`, CURRENT)
- 운영 패턴: *"Persist SSE event ids (e.g. in Redis with TTL) to support resumability without unbounded memory."* (같은 파일)
- v1 포트폴리오가 정리한 리서치 공백: 리서치에는 "Redis에 event id를 TTL로 저장" 수준의 운영 패턴만 있고 **스트림별 격리 리플레이 로직**이 없다 (`../../PORTFOLIO_PROJECTS.md` A2 ② 공백 1).

## 대안

| 대안 | 장점 | 단점 |
|---|---|---|
| A. 프로세스 메모리 | 단순, 빠름 | 워커가 여러 개거나 재시작하면 재개 불가. 메모리 상한 관리 필요 |
| B. **Redis + TTL** | 워커 간 공유, TTL로 메모리 상한 | 외부 의존 추가, 왕복 지연 |
| C. 디스크 로그 | 영속성 | 재개 시점 검색·정리 구현 부담 |

## 결정

B를 택한다.
- 키 구조(안): 세션 상태는 `mcp:session:{session_id}`, 스트림 이벤트 로그는 `mcp:stream:{session_id}:{stream_id}`이다. 로그는 순번 순서 목록이고 둘 다 TTL을 둔다.
- 이벤트 id는 `{stream_id}:{seq}`로 만든다. 그래서 `Last-Event-ID`만 보고 스트림과 위치를 찾을 수 있다.
- 로그에는 출력 필터(한글·PII)를 통과한 **후**의 이벤트만 기록한다.

## 결과

- TTL 값은 재개 지연 분포를 측정해서 정한다(`../BASELINE.md` M-01, M-07). TTL이 지난 구간은 재개할 수 없다.
  > ⏸ 보류(웹 리서치 필요): [B-01] 재개 불가 시 사양이 규정한 응답이 있는지.
- 저장소 선택:
  > ⏸ 보류(웹 리서치 필요): [B-16] Redis와 호환 대안(예: Valkey) 중 현재 버전·라이선스 조건 확인 후 선택.
- MCP SDK의 전송이 이벤트 저장소를 바꿔 끼울 수 있게 되어 있는지에 따라 구현 위치가 달라진다(ADR-0005).

# ADR-0005: MCP Python SDK v2를 어디까지 쓰고, 무엇을 직접 구현하는가

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0005 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **제안 — 보류 항목 확인 후 확정** |
| 관련 문서 | `../ARCHITECTURE.md` §2 · `../REQUIREMENTS.md` §8 가정 · ADR-0001, ADR-0002 |

## 배경

리서치에 따르면 MCP Python SDK v2는 Streamable HTTP 전송에서 세션 id·`Mcp-Session-Id` 에코·`Last-Event-ID` 재개·Origin 검증을 이미 처리한다.

> *"v2 Streamable HTTP transport handles session ids, Mcp-Session-Id echoing, Last-Event-ID resumption, and origin validation according to the 2025-06-18 / 2026-07-28 specs."* (`P5_streaming/research_v2_mcp_streamable_http.json` python_sdk, CURRENT — 패키지 `mcp`, MIT, 24.4k stars, Python 3.10+, v1.x는 `mcp>=1.28,<2`)

그렇다면 이 프로젝트가 SDK로 이미 되는 일을 다시 만드는 것은 포트폴리오 가치가 낮다. 차별점은 SDK가 하지 않는 부분에 있어야 한다.

## 이 프로젝트가 직접 만들어야 하는 것 (SDK 기능 여부와 무관)

| 항목 | 이유 |
|---|---|
| 다중 워커·재시작에도 유지되는 이벤트 저장소(Redis, ADR-0002) | SDK의 기본 저장 방식이 무엇인지 리서치에 없다. 바꿔 끼울 수 있는지 확인 필요 |
| 한글 경계 버퍼·PII 경계 마스킹 (FR-10, FR-11) | 리서치 전체에 없는 국내 특화 처리 |
| 테넌트 매핑·연동 계약 헤더 (FR-13) | 이 포트폴리오의 연동 규칙 |
| 관측 지표 5종 (FR-12) | 운영 패턴으로만 존재 |
| 강제 끊김·경계 fuzz 측정 하네스 | 수치로 증명하기 위함 |

## 대안

| 대안 | 내용 | 장점 | 단점 |
|---|---|---|---|
| A | SDK 전송을 그대로 쓰고, 이벤트 저장소·출력 필터를 SDK 확장 지점에 끼움 | 사양 변경을 SDK가 따라감, 구현량 적음 | 확장 지점이 없으면 불가 |
| B | 전송 계층(세션·버전·재개·SSE)을 FastAPI로 직접 구현, JSON-RPC 메시지 처리만 SDK 사용 | 전송 계층 이해를 직접 증명, 필터·저장소 자유 | 사양 추종 부담, SDK와 동작 불일치 위험 |
| C | 전부 직접 구현 | 의존 최소 | 바퀴 재발명, 사양 위반 위험 최대 |

## 제안

**A를 우선 검토하고, 확장 지점이 없으면 B**로 간다. C는 택하지 않는다.
어느 쪽이든 `../PROTOCOL_COMPLIANCE.md`의 항목은 MCP Inspector와 자체 테스트 클라이언트로 확인한다.

> ⏸ 보류(웹 리서치 필요): [B-05] SDK v2 Streamable HTTP 전송이 이벤트 저장소 교체·출력 가로채기(필터)를 지원하는지, 그 API.
> ⏸ 보류(웹 리서치 필요): [B-06] SDK v2 서버를 FastAPI/ASGI 앱에 마운트하는 공식 방법.

## 결과

- 확정 시 이 ADR의 상태를 "채택"으로 바꾸고 `../ARCHITECTURE.md` §2 JSON-RPC 디스패처 행을 갱신한다.
- 면접에서는 "SDK가 해 주는 것과 내가 만든 것"을 구분해서 말할 수 있어야 한다. 이 ADR이 그 근거다.

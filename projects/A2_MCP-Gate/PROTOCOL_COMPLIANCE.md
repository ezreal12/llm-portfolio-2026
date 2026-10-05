# MCP 규약 준수 항목 (PROTOCOL_COMPLIANCE)

| 항목 | 내용 |
|---|---|
| 문서명 | MCP 규약 준수 항목 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) — 구현 전 (모든 항목 "미구현") |
| 관련 문서 | `REQUIREMENTS.md` · `API_SPEC.md` · `SECURITY.md` |

## 0. 기준 사양과 근거의 한계

- 기준: MCP 사양 **2025-06-18**의 Streamable HTTP 전송·인가 규정. 근거 파일 `P5_streaming/research_v2_mcp_streamable_http.json`(v2, CURRENT, 조사일 2026-09-29).
- 같은 파일에 따르면 Python·TypeScript SDK v2는 **2026-07-28** 개정판을 구현한다. 이 개정판의 세부는 리서치에 없다.
- 따라서 아래 표는 2025-06-18 기준이다. 2026-07-28에서 바뀐 항목이 있는지 착수 전에 대조한다.

> ⏸ 보류(웹 리서치 필요): [B-01] 2026-07-28 개정판에서 Streamable HTTP 전송·세션·재개·인가 규정의 변경 사항.

표기: **MUST** = 반드시 · **SHOULD** = 권장 · **MAY** = 선택 (사양 용어). 상태: 미구현 / 구현 / 검증.

---

## 1. 전송 — 엔드포인트와 메서드

| # | 규정 | 강도 | 대응 요구사항 | 상태 |
|---|---|---|---|---|
| T-01 | 단일 MCP 엔드포인트가 POST와 GET을 모두 지원 | MUST | FR-01 | 미구현 |
| T-02 | 클라이언트 POST는 `Accept: application/json, text/event-stream` 포함 | MUST (클라이언트) | FR-02 — 서버는 누락 시 거부 여부 결정 | 미구현 |
| T-03 | 클라이언트 GET은 `Accept: text/event-stream` | MUST (클라이언트) | FR-06 | 미구현 |
| T-04 | 알림·응답 POST → 202 Accepted(본문 없음) 또는 4xx/5xx(id 없는 JSON-RPC 오류 선택) | MUST | FR-02 | 미구현 |
| T-05 | 요청 POST → `application/json` 단일 객체 또는 `text/event-stream`(관련 메시지 후 최종 응답) | MUST | FR-02 | 미구현 |
| T-06 | GET으로 서버→클라이언트 장기 SSE 스트림 개설 가능 | MAY | FR-06 | 미구현 |
| T-07 | 같은 JSON-RPC 메시지를 여러 열린 스트림에 중복 송신 금지 | MUST NOT | FR-06 | 미구현 |
| T-08 | 클라이언트는 여러 SSE 스트림을 동시에 유지할 수 있음 | MAY | FR-06 | 미구현 |

## 2. 세션

| # | 규정 | 강도 | 대응 | 상태 |
|---|---|---|---|---|
| S-01 | InitializeResult 응답에 `Mcp-Session-Id` 발급 가능 (암호학적으로 안전, ASCII 0x21–0x7E) | MAY | FR-03 (이 프로젝트는 항상 발급) | 미구현 |
| S-02 | 클라이언트는 이후 모든 요청에 `Mcp-Session-Id` 포함 | MUST (클라이언트) | FR-03 | 미구현 |
| S-03 | 세션이 필요한 서버는 세션 id 없는 비초기화 요청에 400 | MUST | FR-03 | 미구현 |
| S-04 | 서버는 세션 종료 가능. 클라이언트는 404를 받으면 재초기화 | MAY / MUST (클라이언트) | FR-03 | 미구현 |
| S-05 | 클라이언트는 DELETE로 세션 종료 요청 | SHOULD (클라이언트) | FR-03 | 미구현 |

## 3. 프로토콜 버전

| # | 규정 | 강도 | 대응 | 상태 |
|---|---|---|---|---|
| V-01 | 초기화 이후 모든 요청에 `MCP-Protocol-Version` 헤더 | MUST (클라이언트) | FR-04 | 미구현 |
| V-02 | 헤더가 없으면 하위 호환을 위해 2025-03-26 가정 | SHOULD | FR-04 | 미구현 |
| V-03 | 지원하지 않는 버전 → 400 | MUST | FR-04 | 미구현 |

> ⏸ 보류(웹 리서치 필요): [B-02] 지원할 버전 목록(2025-06-18, 2026-07-28 등)과 V-02 기본값이 최신 개정에서도 유지되는지.

## 4. 재개와 재전송

| # | 규정 | 강도 | 대응 | 상태 |
|---|---|---|---|---|
| R-01 | SSE 이벤트에 스트림 단위로 전역 유일한 `id` 부여 가능 | MAY | FR-05 (이 프로젝트는 항상 부여) | 미구현 |
| R-02 | 클라이언트는 `Last-Event-ID`로 재연결해 놓친 메시지를 받음 | — | FR-05 | 미구현 |
| R-03 | 재전송은 **그 스트림**에서 보냈어야 할 이벤트만. 다른 스트림 이벤트 재전송 금지 | MUST (서버 패턴) | FR-05 AC-05b | 미구현 |

리서치 원문: *"replay only the events that would have been sent on that specific stream after that id; do not replay events that would have been on a different stream."*

## 5. 진행·취소

| # | 규정 | 강도 | 대응 | 상태 |
|---|---|---|---|---|
| P-01 | 오래 걸리는 도구는 같은 SSE 스트림으로 `notifications/progress` 송신 | 권장 패턴 | FR-07 | 미구현 |
| P-02 | **클라이언트 연결 끊김을 취소로 취급하지 않음.** POST로 온 CancelledNotification만 취소 | 권장 패턴 | FR-07, ADR-0003 | 미구현 |

> ⏸ 보류(웹 리서치 필요): [B-03] CancelledNotification의 정확한 메서드 이름, 진행 알림의 필드(progress token 등)와 오류 코드.

## 6. 보안 (전송 규정)

| # | 규정 | 강도 | 대응 | 상태 |
|---|---|---|---|---|
| X-01 | 모든 수신 연결의 `Origin` 검증 (DNS rebinding 방어) | MUST | FR-09 | 미구현 |
| X-02 | 로컬 서버는 0.0.0.0이 아닌 127.0.0.1에 바인딩 | SHOULD | FR-09 | 미구현 |
| X-03 | 모든 연결에 인증 구현 (MCP 인가 프레임워크와 결합) | SHOULD | FR-08 | 미구현 |
| X-04 | 운영 환경은 HTTPS, HSTS 권장 | 권장 패턴 | NFR-04 | 미구현 |
| X-05 | stdio 서버의 stderr는 프로토콜 데이터가 아니라 신뢰하지 않는 로그로 취급 | 권장 패턴 | 비범위(stdio) | 해당 없음 |

## 7. 인가 (OAuth 2.1)

| # | 규정 (리서치 기술) | 대응 | 상태 |
|---|---|---|---|
| A-01 | HTTP 전송에 OAuth 2.1 기반 인가 프레임워크. stdio는 사용하지 않음(환경변수로 자격 증명) | FR-08 | 미구현 |
| A-02 | bearer 토큰을 `Authorization` 헤더로 | FR-08 | 미구현 |
| A-03 | `/.well-known/oauth-authorization-server`로 탐색 | FR-08 | 미구현 |
| A-04 | 지원 시 동적 클라이언트 등록(DCR) | FR-08 | 미구현 |
| A-05 | Origin만으로 보안을 대신하지 않음 | FR-08, FR-09 | 미구현 |

> ⏸ 보류(웹 리서치 필요): [B-04] 2026-07-28 개정판 인가 규정 — 탐색 경로 추가 여부, DCR 엔드포인트, 토큰 audience 검증, PKCE 등 세부.

## 8. 하위 호환 (비범위)

| # | 규정 | 대응 |
|---|---|---|
| L-01 | 서버는 2024-11-05 HTTP+SSE 전송의 구 GET/POST 엔드포인트를 함께 둘 수 있음. 클라이언트는 POST 실패(4xx) 시 구 방식으로 후퇴 | 비범위. ⏸ B-15 |

## 9. 검증 도구

- **MCP Inspector**: 리서치상 *"canonical visual debugger"* (11k stars, 2026). 세션·재개 동작 확인에 사용. ⏸ 보류(웹 리서치 필요): [B-11] 현재 버전의 Streamable HTTP 세션·재개 지원 범위.
- **자체 테스트 클라이언트**: 강제 끊김 주입, 경계 fuzz, 다중 스트림 중복 검사(T-07, R-03)는 Inspector로 할 수 없으므로 직접 작성한다 (추론).

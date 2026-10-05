# API 명세 (API_SPEC)

| 항목 | 내용 |
|---|---|
| 문서명 | API 명세 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` · `ARCHITECTURE.md` · `PROTOCOL_COMPLIANCE.md` · `SECURITY.md` |

근거: `P5_streaming/research_v2_mcp_streamable_http.json`(CURRENT, MCP 2025-06-18 사양 정리). JSON-RPC 메시지 본문의 정확한 스키마는 MCP 공식 스키마(`schema.ts`)를 따르며 이 문서에 옮겨 적지 않는다. ⏸ 보류(웹 리서치 필요): [B-03] 메서드·알림 이름과 오류 코드를 2025-06-18 및 2026-07-28 스키마와 대조.

---

## 1. 기본 정보

| 항목 | 값 |
|---|---|
| 기본 주소 (로컬) | `http://127.0.0.1:8300` |
| MCP 엔드포인트 | `/mcp` |
| 메시지 형식 | JSON-RPC 2.0, UTF-8 |
| 스트리밍 형식 | SSE (`text/event-stream`) — FastAPI 0.135.0+ 네이티브 `EventSourceResponse` (ADR-0001) |

## 2. 엔드포인트 목록

| 메서드 | 경로 | 용도 | 요구사항 |
|---|---|---|---|
| POST | `/mcp` | 클라이언트 → 서버 JSON-RPC 요청·알림·응답 | FR-01, FR-02 |
| GET | `/mcp` | 서버 → 클라이언트 장기 SSE 스트림 열기 / `Last-Event-ID` 재개 | FR-05, FR-06 |
| DELETE | `/mcp` | 세션 종료 | FR-03 |
| GET | `/.well-known/oauth-authorization-server` | 인가 서버 메타데이터 탐색 (또는 외부 인가 서버로 안내) | FR-08 · ⏸ B-04 |
| (미정) | 동적 클라이언트 등록 | DCR 엔드포인트 | FR-08 · ⏸ B-04 |
| GET | `/metrics` | Prometheus 지표 | FR-12 |
| GET | `/healthz` | 생존 확인 (인증 불필요, 127.0.0.1 전용) | — |

⏸ 보류(웹 리서치 필요): [B-04] 2026-07-28 개정판 기준 인가 탐색 경로(보호 자원 메타데이터 등 추가 경로 여부), DCR 등록 엔드포인트 경로, 토큰 대상(audience) 검증 규칙.

## 3. 요청 헤더

| 헤더 | 필수 | 설명 |
|---|---|---|
| `Accept` | POST: `application/json, text/event-stream` / GET: `text/event-stream` | 콘텐츠 협상 (FR-02) |
| `Authorization` | 비로컬 필수 | `Bearer <access_token>` (FR-08) |
| `Mcp-Session-Id` | 초기화 이후 필수 | 서버가 발급한 세션 id 그대로 (FR-03) |
| `MCP-Protocol-Version` | 초기화 이후 필수 | 예: `2025-06-18`. 누락 시 `2025-03-26` 가정(리서치 기술). 지원 목록 ⏸ B-02 |
| `Last-Event-ID` | 재개 시 | 마지막으로 받은 SSE 이벤트 id (FR-05) |
| `Origin` | 브라우저 출처 요청 시 | 허용 목록 검사 (FR-09) |
| `X-Request-ID` | 선택 | 없으면 서버가 생성. 응답·span·하위 LLM 호출에 전파 (연동 계약 v0) |
| `X-Tenant-ID` | 선택 | 신뢰된 앞단만 설정. 토큰의 테넌트와 다르면 403 (FR-13) |

## 4. 응답 헤더

| 헤더 | 조건 |
|---|---|
| `Mcp-Session-Id` | InitializeResult 응답에 발급. 이후 응답에도 같은 값 |
| `Content-Type` | `application/json` 또는 `text/event-stream` |
| `X-Request-ID` | 항상 |
| `Cache-Control: no-cache`, `X-Accel-Buffering: no` | SSE 응답. FastAPI 0.135.0+가 자동 설정 (`research_fastapi_streaming.json`, PS — `still_valid` 항목) |

## 5. 상태 코드

| 코드 | 경우 | 요구사항 |
|---|---|---|
| 200 | JSON 단일 응답 또는 SSE 스트림 시작 | FR-02 |
| 202 | 알림·응답 POST 수락 (본문 없음) | FR-02 |
| 400 | 초기화 외 요청에 `Mcp-Session-Id` 누락 / 미지원 `MCP-Protocol-Version` / 잘못된 JSON-RPC | FR-03, FR-04 |
| 401 | 토큰 없음·만료·서명 오류 | FR-08 |
| 403 | 허용되지 않은 `Origin` / `X-Tenant-ID`와 토큰 테넌트 불일치 / 권한 범위 밖 도구 | FR-09, FR-13 |
| 404 | 종료됐거나 존재하지 않는 세션, 다른 테넌트의 세션 → 클라이언트는 재초기화 | FR-03, FR-13 |
| 405 | `/mcp`에 POST·GET·DELETE 외 메서드 | FR-01 |
| 429 | 세션·테넌트별 요청 한도 초과 | `SECURITY.md` 통제 C-08 |
| 5xx | 서버 오류. 가능하면 id 없는 JSON-RPC 오류 본문 포함 | — |

## 6. SSE 이벤트 형식

```
id: <stream_id>:<seq>
event: message
data: {"jsonrpc":"2.0", ...}

```

| 필드 | 규칙 |
|---|---|
| `id` | 세션 안에서 유일. 스트림 식별자 + 순번으로 구성해 `Last-Event-ID`만으로 스트림을 찾을 수 있게 한다 (설계 선택, ADR-0002). 출력 가능한 ASCII만 사용 |
| `event` | JSON-RPC 메시지는 기본 이벤트. 이벤트 이름 규칙 ⏸ B-03 |
| `data` | JSON-RPC 메시지 하나. 출력 필터(FR-10·11) 통과 후 값 |
| keepalive | 메시지가 없을 때 15초마다 주석 줄 ping — FastAPI 0.135.0+ 기본 동작 (`research_fastapi_streaming.json`). 간격 조정 파라미터 이름 ⏸ B-07 |

스트림 종료 규칙: 요청에 대한 POST 응답 스트림은 최종 JSON-RPC 응답 이벤트를 보낸 뒤 닫는다. GET으로 연 스트림은 세션 종료(DELETE·만료) 시 닫는다.

## 7. 재개 동작 (FR-05)

1. 클라이언트가 `GET /mcp` + `Last-Event-ID: <stream_id>:<seq>` + `Mcp-Session-Id`로 재연결한다.
2. 서버는 `stream_id`가 이 세션 소속인지 확인한다. 아니면 404.
3. Redis의 해당 스트림 로그에서 `seq` 초과 이벤트를 순서대로 재전송한다.
4. 이후 그 스트림의 실시간 이벤트를 이어서 보낸다.
5. TTL로 이미 삭제된 구간을 요청하면 재개할 수 없다. 이때의 응답 규칙(오류 이벤트 vs 404)은 사양 확인 후 정한다. ⏸ 보류(웹 리서치 필요): [B-01] 재개 불가 시 규정된 동작이 있는지.

## 8. 도구 (FR-14)

| 도구 | 입력 | 출력 방식 | 시연 대상 |
|---|---|---|---|
| `long_task` | `steps: int`, `delay_ms: int` | SSE: `notifications/progress` N회 → 최종 결과 | 재개(FR-05), 취소(FR-07) |
| `korean_generate` | `prompt: str`, `max_tokens: int` | SSE: 생성 조각 → 최종 결과. 내부에서 `LLM_BASE_URL` 호출 | 한글 경계(FR-10), PII 경계(FR-11) |
| `doc_search` | `query: str`, `top_k: int` | JSON 단일 응답 | 일반 도구 호출, 인가 범위(scope) |

도구 입력 스키마는 MCP SDK가 타입 힌트에서 JSON Schema를 만든다는 리서치 기술(`research_v2_mcp_streamable_http.json` python_sdk)을 따른다. SDK 사용 범위는 ADR-0005.

## 9. Prometheus 지표 (FR-12)

| 지표 이름 (안) | 종류 | 의미 |
|---|---|---|
| `mcp_sse_streams_open` | gauge | 현재 열린 SSE 스트림 수 |
| `mcp_sse_bytes_total` | counter (라벨 `stream_kind`) | 송신 바이트 → 스트림당 바이트는 조회식으로 계산 |
| `mcp_sse_events_total` | counter | 송신 이벤트 수 → 초당 이벤트는 `rate()` |
| `mcp_resume_total` / `mcp_resume_failed_total` | counter | `Last-Event-ID` 재개 시도·실패 → 재개 성공률 |
| `mcp_sessions_created_total` / `mcp_sessions_closed_total` | counter | 세션 생성·종료 → 세션 회전율(churn) |
| `mcp_filter_hold_ms` | histogram (라벨 `filter`) | 출력 필터가 조각을 보류한 시간 → FR-11 추가 지연 |

지표 목록은 리서치의 운영 패턴(*"open SSE streams, bytes per stream, events-per-second, Last-Event-ID resume rate, Mcp-Session-Id churn"*)을 그대로 따른다. 이름은 이 프로젝트의 정의다. 테넌트 라벨은 카디널리티(라벨 값 종류 수)를 고려해 시연 테넌트 수가 적을 때만 붙인다 (추론).

## 10. 환경변수

| 이름 | 용도 | 기본값 |
|---|---|---|
| `LLM_BASE_URL` | OpenAI 호환 API 주소 (`korean_generate`) | 없음 (필수) |
| `LLM_API_KEY` | 위 API 키 | 없음 |
| `LLM_MODEL` | 모델 이름 | 없음 |
| `MCP_BIND_HOST` | 바인딩 주소 | `127.0.0.1` |
| `MCP_PORT` | 포트 | `8300` |
| `MCP_ALLOWED_ORIGINS` | Origin 허용 목록 (쉼표 구분) | 빈 값 = 브라우저 출처 차단 |
| `REDIS_URL` | 세션·이벤트 저장소 | `redis://redis:6379/0` |
| `MCP_EVENT_TTL_S` | 이벤트 로그 TTL(초) | 측정 후 결정 (`BASELINE.md`) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP 수신 주소 | `http://otel-collector:4318` |
| `MCP_DEV_NO_AUTH` | 로컬 개발용 인증 비활성 (127.0.0.1에서만 허용) | `false` |

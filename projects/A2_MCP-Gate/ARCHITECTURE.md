# 아키텍처 설계서 (ARCHITECTURE)

| 항목 | 내용 |
|---|---|
| 문서명 | 아키텍처 설계서 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` (FR/NFR ID) · `API_SPEC.md` · `KOREAN_STREAMING.md` · `SECURITY.md` · `ADR/` |

표기: `⏸ B-xx` = 웹 리서치가 필요한 보류 항목 (`README.md` 보류 목록 번호) · **(추론)** = 근거 문서 없이 논리로 끌어낸 내용 · 등급 C = CURRENT, PS = PARTIALLY_SUPERSEDED, CwC = CURRENT_WITH_CAVEATS

---

## 1. 구성도

```mermaid
flowchart LR
    C1[MCP 클라이언트<br/>MCP Inspector · 테스트 클라이언트] -- "HTTPS POST/GET/DELETE /mcp<br/>Authorization · Mcp-Session-Id<br/>MCP-Protocol-Version · Last-Event-ID" --> APP

    subgraph APP[mcp-gate 컨테이너 · FastAPI + uvicorn · :8300]
        direction TB
        G1[Origin 검사<br/>FR-09] --> G2[인증 미들웨어<br/>OAuth 2.1 bearer · FR-08]
        G2 --> G3[테넌트·요청 ID 부여<br/>FR-13]
        G3 --> T[전송 계층<br/>세션 관리 FR-03 · 버전 협상 FR-04<br/>콘텐츠 협상 FR-02]
        T --> D[JSON-RPC 디스패처<br/>MCP SDK 또는 자체 구현 · ADR-0005]
        D --> TOOLS[도구 3종 · FR-14<br/>long_task · korean_generate · doc_search]
        TOOLS --> F[출력 필터 파이프라인<br/>① UTF-8·한글 경계 버퍼 FR-10<br/>② PII 슬라이딩 윈도우 FR-11]
        F --> S[스트림 관리자<br/>이벤트 id 부여 · 재개 FR-05 · GET 스트림 FR-06<br/>진행·취소 FR-07]
        OBS[관측<br/>Prometheus /metrics · OTel span FR-12]
    end

    S <-- "이벤트 로그 (TTL)" --> R[(Redis)]
    T <-- "세션 상태" --> R
    TOOLS -- "OpenAI 호환 API<br/>LLM_BASE_URL" --> LLM[LLM 서버<br/>외부 API 또는 로컬]
    OBS -- "OTLP 4317/4318" --> OC[OTel Collector]
    PR[Prometheus :9090] -- scrape --> OBS
    AS[인가 서버<br/>OAuth 2.1 · DCR] -. "토큰 검증 키" .- G2
```

인가 서버는 별도 프로세스로 두는 안과 앱 안에 최소 구현을 넣는 안이 있다. 결정은 ADR 대상이며, 세부 엔드포인트 규칙 확인(⏸ B-04)이 선행이다.

## 2. 구성요소

| 구성요소 | 책임 | 요구사항 | 비고 |
|---|---|---|---|
| Origin 검사 | 허용 목록에 없는 `Origin` 차단 | FR-09 | DNS rebinding 방어. 인증을 대신하지 않는다(리서치: "Never rely on Origin alone") |
| 인증 미들웨어 | `Authorization: Bearer` 토큰 검증, 토큰의 클라이언트 → 테넌트 매핑 | FR-08, FR-13 | 로컬 개발 모드에서는 비활성화 가능하되 127.0.0.1 바인딩 강제 |
| 테넌트·요청 ID | `X-Request-ID` 생성·전파, `X-Tenant-ID`와 토큰 테넌트 일치 확인 | FR-13 | 연동 계약 v0 |
| 전송 계층 | `/mcp` 메서드 분기, `Accept` 협상, `Mcp-Session-Id` 발급·검증, `MCP-Protocol-Version` 검사, 202/400/404/405 처리 | FR-01~04 | 세션 상태는 Redis(다중 워커 대비) |
| JSON-RPC 디스패처 | initialize, tools/list, tools/call 등 메서드 처리 | FR-14 | MCP Python SDK v2 활용 범위는 ADR-0005 (⏸ B-05, B-06) |
| 도구 | 시연 도구 3종 | FR-14 | `korean_generate`만 LLM 호출 |
| 출력 필터 파이프라인 | ① 불완전 UTF-8 바이트·미완성 한글 음절을 버퍼에 보류 ② PII 패턴이 경계에 걸칠 수 있는 꼬리 부분을 보류한 뒤 마스킹 | FR-10, FR-11 | 순서 고정: 문자 복원 → PII 검사. 상세 `KOREAN_STREAMING.md` |
| 스트림 관리자 | SSE 이벤트 id 부여, 이벤트를 Redis 스트림별 로그에 TTL로 기록, `Last-Event-ID` 재개, 메시지당 단일 스트림 송신 보장, 진행 알림, 취소 처리 | FR-05~07 | ADR-0002, ADR-0003 |
| 관측 | Prometheus 지표 5종, OTel span(요청 → 도구 → LLM 호출) | FR-12 | OpenLLMetry 0.62.4가 MCP 자동 계측을 지원한다는 리서치 기술(`research_v3_quantconfig_karpenter_ebpf.json`, C). 서버 측 span 생성 범위 ⏸ B-09 |
| Redis | 세션 상태, 스트림별 이벤트 로그(TTL) | FR-03, FR-05, NFR-03 | 버전·배포판 선택 ⏸ B-16 |

## 3. 데이터 흐름

### 3-1. 초기화

```
클라이언트 → POST /mcp (initialize, Accept: application/json, text/event-stream, Authorization)
  Origin 검사 → 토큰 검증 → 테넌트 결정 → 세션 id 생성(암호학적 난수, ASCII 0x21–0x7E)
  Redis: session:{id} = {tenant, protocol_version, created_at} (TTL)
← 200 application/json (InitializeResult) + Mcp-Session-Id 헤더
클라이언트 → 이후 모든 요청에 Mcp-Session-Id, MCP-Protocol-Version 헤더
```

### 3-2. 진행 알림이 있는 도구 호출

```
POST /mcp (tools/call long_task) → 200 text/event-stream
  스트림 id = stream:{session}:{n} 생성
  이벤트마다: id 부여 → Redis 이벤트 로그에 추가(TTL) → 출력 필터 → SSE 송신
  event: notifications/progress … (반복)
  event: 최종 JSON-RPC 응답 → 스트림 종료
```

### 3-3. 연결 끊김과 재개 (FR-05, FR-07)

```
… 이벤트 id=17 수신 후 네트워크 끊김
  서버: 도구 작업은 계속(끊김 ≠ 취소), 새 이벤트는 Redis 로그에 계속 기록
클라이언트 → GET /mcp + Last-Event-ID: 17 + Mcp-Session-Id
  서버: id 17이 속한 스트림을 찾아 18 이후 이벤트만 재전송 → 이후 실시간 이벤트 이어서 송신
  다른 스트림의 이벤트는 재전송하지 않음
```

### 3-4. 취소 (FR-07)

```
클라이언트 → POST /mcp (CancelledNotification, 대상 요청 id) → 202
  서버: 해당 도구 태스크 취소 → 하위 LLM 스트리밍 HTTP 요청 종료(엔진 측 abort 유도)
  스트리밍 제너레이터는 yield 사이 await anyio.sleep(0)로 취소 지점 확보
```

리서치 근거: *"await anyio.sleep(0) 이 없는 async generator 는 취소 불가 … 취소를 감지하면 엔진 측 abort(vLLM AsyncLLMEngine.abort(request_id))까지 호출해 KV 캐시와 슬롯을 실제로 회수한다"* (`P5_streaming/research_async_concurrent.json` `_pitfall`, PS — 해당 항목은 `still_valid`).
A2는 OpenAI 호환 HTTP로 LLM을 부르므로, 엔진을 직접 abort하지 않고 **스트리밍 HTTP 연결을 닫아** 서버가 abort하게 한다. 이 동작이 실제로 슬롯 회수로 이어지는지는 엔진별로 다르다 (추론).

### 3-5. 출력 필터 (FR-10, FR-11)

```
LLM 스트림 조각(바이트 또는 문자열)
  → [UTF-8 증분 디코더] 불완전 바이트 보류
  → [한글 음절 버퍼] 결합이 끝나지 않은 자모 보류
  → [PII 윈도우] 꼬리 K자 보류, 패턴 일치 시 마스킹
  → SSE 이벤트 (이벤트 로그에는 마스킹된 결과만 기록)
스트림 종료 시 버퍼 전부 비움(flush) → 마스킹 후 송신
```

재개 시 원문이 아니라 **마스킹된 결과**만 재전송되도록, 이벤트 로그에는 필터 통과 후의 값을 기록한다.

## 4. 배포 구성 (Docker Compose, WSL2)

| 서비스 | 포트 | 비고 |
|---|---|---|
| `mcp-gate` | 8300 (127.0.0.1 바인딩 기본) | FastAPI + uvicorn[standard]. ASGI 서버 선택 근거 ADR-0004 |
| `redis` | 6379 (내부 네트워크만) | 세션·이벤트 로그 |
| `otel-collector` | 4317 / 4318 | OTLP 수신. 리서치 기준 Collector v0.162.0 (`research_v2_precise_versions_2026.json`, C) |
| `prometheus` | 9090 | `/metrics` 수집 |
| `auth` (선택) | 미정 | 인가 서버. ⏸ B-04 확인 후 결정 |

GPU는 쓰지 않는다. `korean_generate`의 LLM은 `LLM_BASE_URL`로 지정한다.

## 5. 연동 계약 v0 준수 (`../../PORTFOLIO_PROJECTS.md` §5-1)

| 항목 | A2의 처리 |
|---|---|
| 모델 호출 | 환경변수 `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`. OpenAI 호환 HTTP API만 사용 |
| 테넌트 식별 | 입력: 토큰의 클라이언트 → 테넌트 매핑, 신뢰된 앞단의 `X-Tenant-ID`(일치 검사). 출력: LLM 호출에 `X-Tenant-ID`, `X-Request-ID` 전달 |
| 세션 ↔ 테넌트 | `Mcp-Session-Id`는 생성 테넌트에 묶임. OTel 속성 `tenant.id`, `request.id`, `mcp.session.id`(자체 정의 속성. 표준 이름 존재 여부 ⏸ B-08) |
| 관측 | OTLP 4317/4318, Prometheus `/metrics`. GenAI 속성은 `gen_ai.*` 사용, 정확한 이름 ⏸ B-08 |
| 단위 | 시간 ms, 메모리 MiB |
| 포트 | A2 = 8300 (A1 게이트웨이 8000, A1 엔진 8001–8009, S2 8100, S1 8200, Prometheus 9090) |

## 6. 확장 (이번 범위 밖)

| 확장 | 근거 | 상태 |
|---|---|---|
| Envoy를 앞단 MCP 게이트웨이로 | *"MCP (Model Context Protocol) filtering … in v1.39.0"*, *"MCP router with elicitation and server-to-client request routing"*, *"MCP JSON REST Bridge"* (`research_v2_precise_versions_2026.json`, C) | 현재 상태·설정 형식 ⏸ B-10 |
| 레거시 HTTP+SSE 호환 | 리서치: 서버가 구 엔드포인트를 함께 둘 수 있음 | 클라이언트 요구 여부 ⏸ B-15 |
| Playwright MCP로 E2E | Microsoft 공식, ~37.7k stars, `--allowed-hosts`·secrets file 가드레일 (`research_v2_playwright_mcp.json`, C) | 설계 참고 + E2E 도구. ⏸ B-14 |
| B3 StreamGate 부품 흡수 | `../../PORTFOLIO_PROJECTS.md` §4 B3 | 사용자 결정 대기 (ADR-0007) |

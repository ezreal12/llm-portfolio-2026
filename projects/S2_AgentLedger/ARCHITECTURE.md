# 아키텍처 설계서 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | ARCHITECTURE.md (아키텍처 설계서) |
| 프로젝트 | S2 AgentLedger — 에이전트 거버넌스·관측·비용 |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) · [API_SPEC.md](API_SPEC.md) · [DATA_MODEL.md](DATA_MODEL.md) · [TELEMETRY_SPEC.md](TELEMETRY_SPEC.md) · [GOVERNANCE_POLICY.md](GOVERNANCE_POLICY.md) · [ADR/](ADR/) |

---

## 1. 설계 원칙

| 원칙 | 이유 | 관련 요구사항 |
|---|---|---|
| **집행 지점을 두 곳에 둔다** — LLM 호출은 프록시에서, 툴 호출은 에이전트 프로세스 안의 가드에서 | LLM 호출은 네트워크를 거치므로 프록시로 가로챌 수 있다. 툴 호출은 에이전트 프로세스 안에서 실행되므로 프로세스 안에서 막아야 한다 | FR-01, FR-04 |
| **OpenAI 호환 API 하나로만 상위 LLM에 연결** | 독립 개발 중에는 API·로컬 엔진에, 연동 단계에서는 A1 게이트웨이에 주소만 바꿔 붙는다 (연동 계약 v0) | FR-01, NFR-06, NFR-07 |
| **관측은 OTel로 통일** | S1·A1의 추적을 변환 없이 받는다 | FR-09, NFR-07 |
| **비밀정보는 저장 전에 가린다** | 저장된 뒤 지우는 방식은 백업·복제본에 원문이 남는다 | FR-03 |
| **감사 로그는 추가만 가능 + 해시 체인** | 수정·삭제를 DB 권한으로 막고, 그래도 바뀐 경우 해시 불일치로 찾아낸다 | FR-05, NFR-08 |
| **GPU를 쓰지 않는다** | S2는 통제·기록 계층. GPU 측정은 A1 담당 | NFR-05 |

## 2. 구성도

```mermaid
flowchart LR
  subgraph AgentProc["에이전트 프로세스 (사용자 기존 LangGraph 멀티에이전트)"]
    AG[LangGraph 에이전트]
    SDK["s2-sdk<br/>· OTel 계측(OpenLLMetry/Langfuse)<br/>· 툴 가드 데코레이터<br/>· X-Tenant-ID / X-Request-ID 부착"]
    AG --- SDK
  end

  subgraph S2["S2 AgentLedger (FastAPI, :8100)"]
    PX["LLM 프록시<br/>/v1/*"]
    PE["정책 엔진<br/>scope · budget · replay"]
    RD["Redactor<br/>비밀정보 가림"]
    LG["원장 기록기<br/>cost ledger"]
    AU["감사 기록기<br/>hash chain"]
    API["관리·조회 API<br/>/tenants /audit /costs /guard"]
    EI["에너지 수신<br/>/ingest/energy (연동 단계)"]
    MX["/metrics"]
  end

  UP[("상위 LLM<br/>LLM_BASE_URL:<br/>API / 로컬 엔진 /<br/>(연동) A1 게이트웨이 :8000")]
  PG[("PostgreSQL<br/>tenants · ledger · audit · nonce")]
  OC["OTel Collector<br/>:4317 / :4318"]
  LF["Langfuse (자가 호스팅)<br/>LLM 추적 화면"]
  PR["Prometheus :9090<br/>+ 번레이트 규칙"]
  GF["Grafana<br/>비용·예산·SLO 대시보드"]
  A1[["A1 SharedGPU<br/>(연동 단계)"]]

  SDK -- "OpenAI 호환 요청<br/>Bearer 키 + X-Tenant-ID + X-Request-ID" --> PX
  SDK -- "툴 호출 전 판정 요청" --> API
  PX --> PE --> RD
  PX -- 전달 --> UP
  PX --> LG --> PG
  PE --> AU --> PG
  API --> PG
  SDK -- OTLP --> OC
  PX -- OTLP --> OC
  OC --> LF
  OC --> PR
  MX --> PR
  PR --> GF
  PG --> GF
  A1 -. "테넌트별 energy.joules" .-> EI --> PG
```

ASCII 요약:

```
[LangGraph 에이전트 + s2-sdk] ──(OpenAI 호환, :8100/v1)──> [S2 프록시] ──> [상위 LLM: API | 로컬 엔진 | (연동) A1 :8000]
        │  └─(툴 호출 전 /guard/tool-call)──> [S2 정책 엔진] ──> [감사 로그(해시 체인)] ─┐
        └─(OTLP)──> [OTel Collector] ──> [Langfuse] / [Prometheus] ──> [Grafana]         ├─> [PostgreSQL]
                                                    [S2 원장 기록기] ─────────────────────┘
(연동 단계) [A1] ──(POST /ingest/energy)──> [S2 에너지 수신] ──> [PostgreSQL energy_ledger]
```

## 3. 구성요소

| 구성요소 | 역할 | 요구사항 |
|---|---|---|
| **s2-sdk** (Python 패키지) | ① 에이전트 기동 시 OTel 계측 초기화 ② 모든 LLM 요청에 `X-Tenant-ID`·`X-Request-ID`·요청 시각 헤더 부착 ③ 툴 함수를 감싸는 `@guarded_tool(scope=...)` 데코레이터 — 실행 전 `/guard/tool-call` 판정, 거부 시 예외 | FR-04, FR-06, FR-09 |
| **LLM 프록시** | OpenAI 호환 엔드포인트. 인증 → 재전송 검사 → 예산 사전 검사 → 비밀정보 가림(로그용 사본) → 상위 전달 → 응답의 사용량(usage)으로 원장 기록 → 예산 차감 | FR-01, FR-02, FR-06, FR-08, FR-10 |
| **정책 엔진** | 테넌트 키 검증, 툴 scope 판정, 예산 판정, 재전송 판정. 판정 결과를 감사 기록기로 보냄 | FR-02, FR-04, FR-06, FR-07, FR-08 |
| **Redactor** | 저장·내보내기 직전의 텍스트에서 비밀정보 패턴을 가림. 프록시 로그, 감사 레코드, OTel 내보내기 경로에 모두 적용 | FR-03 |
| **원장 기록기** | 요청별 토큰·단가·비용을 `request_ledger`에 기록. 단가는 `price_table`에서 조회 | FR-10, FR-15 |
| **감사 기록기** | 판정·사건을 `audit_log`에 추가. 각 레코드에 `prev_hash`, `record_hash` | FR-05, FR-14 |
| **관리·조회 API** | 테넌트·키·정책·예산 관리, 비용 조회, 감사 조회·검증 | FR-07, FR-13, FR-14 |
| **에너지 수신** | 연동 단계에서 A1이 보내는 테넌트별 에너지(J) 수신 → `energy_ledger` | FR-11 |
| **PostgreSQL** | 모든 상태 저장 ([DATA_MODEL.md](DATA_MODEL.md)) | — |
| **OTel Collector** | 에이전트·프록시의 OTLP 수신 → Langfuse(추적), Prometheus(지표)로 분배 | FR-09 |
| **Langfuse** | LLM 추적 조회 화면 (MIT, 자가 호스팅) — [ADR-0001](ADR/ADR-0001-observability-backend.md) | FR-09, FR-13 |
| **Prometheus + Grafana** | 지표 저장, 번레이트 알림 규칙, 비용·예산·SLO 대시보드 | FR-12, FR-13 |

> ⏸ 보류(웹 리서치 필요): Langfuse v4 자가 호스팅에 필요한 부속 구성요소(데이터베이스·큐·객체 저장소 등)의 현재 목록과 최소 메모리. 리서치에는 v4.47.0(MIT)·OTel 기반 SDK·`@observe`만 확인됨 (`P4_mlops/research_v2_helicone_langfuse_v447.json`, CURRENT). WSL 16GB 안에서 다른 구성요소와 함께 뜨는지 확인 필요.

## 4. 요청 처리 흐름

### 4-1. LLM 호출 (FR-01, 02, 03, 06, 08, 10)

```mermaid
sequenceDiagram
  participant A as 에이전트(s2-sdk)
  participant P as S2 프록시
  participant E as 정책 엔진
  participant U as 상위 LLM
  participant D as PostgreSQL
  A->>P: POST /v1/chat/completions<br/>Bearer key, X-Tenant-ID, X-Request-ID, X-Request-Timestamp
  P->>E: 인증(키↔테넌트)
  E-->>P: 실패 시 401/403 (+감사)
  P->>E: 재전송 검사(request_id, 시각)
  E-->>P: 중복이면 409 (+감사)
  P->>E: 예산 사전 검사(추정 토큰)
  E-->>P: 초과면 429 (+감사)
  P->>U: 요청 전달 (상위용 키로 교체)
  U-->>P: 응답(+usage)
  P->>D: request_ledger 기록(토큰·캐시 토큰·단가·cost.usd)
  P->>D: 예산 차감
  P-->>A: 응답 + X-S2-Cost-USD 헤더
```

- 스트리밍 응답은 조각을 그대로 전달하고, 마지막 사용량 정보로 원장을 기록한다. ⏸ 보류(웹 리서치 필요): OpenAI 호환 스트리밍에서 사용량을 마지막 조각에 포함시키는 요청 옵션의 정확한 이름과, 로컬 엔진(vLLM·SGLang·llama.cpp)의 지원 여부.
- 사전 예산 검사의 토큰 추정은 입력 토큰 수 + 요청의 최대 출력 토큰 값으로 한다 **(추론 — 보수적 상한)**. 실제 차감은 응답의 사용량으로 한다.

### 4-2. 툴 호출 (FR-04, 05)

```
에이전트가 툴 X 호출
 → @guarded_tool 이 POST /guard/tool-call {tenant, agent, tool, args_digest}
 → 정책 엔진: tool_scopes에 (tenant, agent, tool) 허용이 있는가? (기본 거부)
 → 허용: 감사 레코드(allow) 후 툴 실행 / 거부: 감사 레코드(deny) 후 ToolDenied 예외
```

툴 인자는 원문을 저장하지 않고 가림 처리한 사본과 해시(`args_digest`)만 남긴다.

### 4-3. 연동 단계 에너지 수신 (FR-11)

A1이 집계 창(예: 1분)마다 `{tenant_id, window_start, window_end, energy_joules, tokens}`를 `POST /ingest/energy`로 보낸다. S2는 [COST_MODEL.md](COST_MODEL.md) §3 식으로 GPU 비용을 계산해 같은 창의 토큰 비용과 합친다.

## 5. 배포 구성 (Docker Compose, WSL2)

| 서비스 | 포트 (연동 계약 v0) | 비고 |
|---|---|---|
| `s2-api` (프록시 + 관리 API) | 8100 | FastAPI |
| `postgres` | 내부 | 상태 저장 |
| `otel-collector` | 4317 (gRPC) / 4318 (HTTP) | |
| `prometheus` | 9090 | 번레이트 규칙 |
| `grafana` | 내부 포트, 호스트 노출은 착수 시 결정 | |
| `langfuse` (+부속) | 착수 시 결정 | ⏸ 보류(위 §3) |

포트 8000~8009(A1), 8200(S1), 8300(A2)는 다른 프로젝트 예약이므로 쓰지 않는다.

## 6. 환경변수

| 변수 | 의미 |
|---|---|
| `S2_UPSTREAM_BASE_URL` | 상위 LLM 주소 (API / 로컬 엔진 / 연동 단계 `http://localhost:8000/v1`) |
| `S2_UPSTREAM_API_KEY` | 상위 LLM 키 (테넌트 키와 분리) |
| `S2_DATABASE_URL` | PostgreSQL 주소 |
| `S2_ADMIN_KEY` | 관리 API 키 |
| `S2_REPLAY_WINDOW_SEC` | 재전송 허용 시각 범위 (값은 BASELINE 후 확정) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTel Collector 주소 |
| 에이전트 쪽 `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` | 연동 계약 v0 — `LLM_BASE_URL=http://localhost:8100/v1`, `LLM_API_KEY`=테넌트 키 |

## 7. 요구사항 → 구성요소 추적

| 요구사항 | 구성요소 |
|---|---|
| FR-01 | LLM 프록시 |
| FR-02, FR-07 | 정책 엔진, 관리 API, PostgreSQL 테넌트 분할 |
| FR-03 | Redactor (프록시 로그·감사·OTel 내보내기) |
| FR-04 | s2-sdk 툴 가드 + 정책 엔진 |
| FR-05, FR-14 | 감사 기록기, 관리·조회 API |
| FR-06 | s2-sdk 헤더 + 정책 엔진 + `nonces` 테이블 |
| FR-08 | 정책 엔진 + `budgets` |
| FR-09 | s2-sdk 계측 + OTel Collector + Langfuse |
| FR-10, FR-15 | 원장 기록기 + `price_table` |
| FR-11 | 에너지 수신 (연동 단계) |
| FR-12, FR-13 | Prometheus 규칙 + Grafana |

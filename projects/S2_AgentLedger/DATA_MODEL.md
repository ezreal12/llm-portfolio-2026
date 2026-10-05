# 데이터 설계서 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | DATA_MODEL.md (데이터 설계서) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [API_SPEC.md](API_SPEC.md) · [GOVERNANCE_POLICY.md](GOVERNANCE_POLICY.md) · [COST_MODEL.md](COST_MODEL.md) |

저장소: PostgreSQL (사용자 보유 ★). 추적(trace) 원본은 Langfuse·OTel 백엔드에 있고, 이 문서는 S2가 직접 관리하는 상태만 다룬다.

---

## 1. 공통 규칙

| 규칙 | 이유 | 요구사항 |
|---|---|---|
| 모든 테넌트 데이터 테이블에 `tenant_id NOT NULL` | 테넌트 격리 — 조회는 항상 `tenant_id` 조건 포함 | FR-07 |
| 키·비밀은 해시만 저장 (`key_hash`) | 저장소 유출 시 원문 노출 방지 | NFR-02 |
| 텍스트 필드는 Redactor 통과 후 저장 | 비밀정보 원문 저장 금지 | FR-03 |
| `audit_log`는 INSERT만 허용 (애플리케이션 DB 역할에서 UPDATE·DELETE 권한 회수) | 감사 무결성 | FR-05, NFR-08 |
| 시각은 `timestamptz`(UTC) | 창 집계·재전송 검사 | — |
| 비용은 `numeric(18,8)` USD, 에너지는 `double precision` J | 연동 계약 v0 단위 | NFR-07 |

> ⏸ 보류(웹 리서치 필요): PostgreSQL 행 수준 보안(Row-Level Security)으로 테넌트 격리를 DB에서 강제하는 방식을 쓸지, 애플리케이션 조건으로만 할지. 현재 PostgreSQL 버전의 RLS 동작·성능 확인 후 [ADR](ADR/)로 결정.

## 2. 엔터티 관계

```mermaid
erDiagram
  tenants ||--o{ tenant_keys : has
  tenants ||--o{ tool_scopes : allows
  tenants ||--o{ budgets : limits
  tenants ||--o{ request_ledger : charges
  tenants ||--o{ audit_log : records
  tenants ||--o{ nonces : uses
  tenants ||--o{ energy_ledger : "연동 단계"
  price_table ||--o{ request_ledger : prices
```

## 3. 테이블

### 3-1. `tenants`

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `tenant_id` | text PK | 예: `tenant-a` (연동 계약 v0의 `X-Tenant-ID` 값) |
| `display_name` | text | |
| `created_at` | timestamptz | |
| `status` | text | `active` / `suspended` |

### 3-2. `tenant_keys`

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `key_id` | uuid PK | |
| `tenant_id` | text FK | |
| `key_hash` | text | 키 원문의 해시 ⏸ 보류(웹 리서치 필요): API 키 해시에 쓸 알고리즘 권고(일반 해시 vs 키 유도 함수) 확인 |
| `key_prefix` | text | 식별용 앞 몇 글자 (원문 아님) |
| `created_at`, `revoked_at` | timestamptz | |

### 3-3. `tool_scopes` (최소 권한)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `tenant_id` | text FK | |
| `agent_id` | text | 에이전트 이름 |
| `tool` | text | 툴 이름 |
| PK | (`tenant_id`, `agent_id`, `tool`) | 행이 있으면 허용, 없으면 거부(기본 거부) |

### 3-4. `budgets`

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `tenant_id` | text FK | |
| `period` | text | `day` / `month` |
| `token_limit` | bigint null | null = 제한 없음 |
| `usd_limit` | numeric(18,8) null | |
| `period_start` | timestamptz | 현재 기간 시작 |
| `tokens_used` | bigint | 현재 기간 소진량 |
| `usd_used` | numeric(18,8) | |

동시 요청에서 소진량이 어긋나지 않도록 차감은 행 잠금 또는 원자적 갱신으로 한다 **(추론)**.

### 3-5. `price_table`

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `model` | text PK | 상위 LLM 모델 이름 |
| `input_usd_per_1m` | numeric | 입력 토큰 100만 개당 USD |
| `output_usd_per_1m` | numeric | |
| `cache_read_multiplier` | numeric | 예: 0.1 — [COST_MODEL.md](COST_MODEL.md) §2 |
| `cache_write_multiplier` | numeric | 예: 1.25 또는 1.0 |
| `effective_from` | timestamptz | 단가 변경 이력 |

값은 사용자가 수동 입력한다. ⏸ 보류(웹 리서치 필요): 사용할 모델의 현재 단가.

### 3-6. `request_ledger` (비용 원장)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `id` | bigserial PK | |
| `tenant_id` | text FK | |
| `request_id` | text | `X-Request-ID` |
| `trace_id` | text | OTel trace id — Langfuse 화면과 연결 |
| `agent_id` | text null | |
| `model` | text | |
| `started_at`, `finished_at` | timestamptz | |
| `latency_ms` | integer | |
| `status` | integer | HTTP 상태 |
| `input_tokens` | integer | 캐시되지 않은 입력 |
| `cache_read_tokens` | integer | |
| `cache_write_tokens` | integer | |
| `output_tokens` | integer | |
| `price_snapshot` | jsonb | 적용 단가 사본 (단가 변경 후에도 재계산 가능) |
| `cost_usd` | numeric(18,8) | 토큰 비용 |
| `stream` | boolean | |

### 3-7. `audit_log` (감사 로그, 해시 체인)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `id` | bigserial PK | 단조 증가 |
| `tenant_id` | text null | 관리 사건은 null 가능 |
| `occurred_at` | timestamptz | |
| `event_type` | text | `auth.fail` · `auth.mismatch` · `replay.reject` · `budget.reject` · `tool.allow` · `tool.deny` · `llm.request` · `admin.*` · `energy.ingest` |
| `actor` | text | 키 접두사·관리자·서비스 이름 |
| `request_id` | text null | |
| `detail` | jsonb | **가림 처리된** 상세 |
| `prev_hash` | text | 직전 레코드의 `record_hash` (첫 레코드는 고정값) |
| `record_hash` | text | `hash(prev_hash ‖ 정규화된 레코드 내용)` |

체인을 테넌트별로 둘지 전체 하나로 둘지는 ADR로 정한다 **(추론 — 테넌트별 체인이 격리·검증 범위에 유리하나 동시성 처리가 늘어남)**. ⏸ 보류(웹 리서치 필요): 해시 알고리즘 선택(SHA-256 등)과 JSON 정규화 방식(키 순서·공백) 권고 확인.

### 3-8. `nonces` (재전송 방지)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `tenant_id` | text | |
| `request_id` | text | |
| `seen_at` | timestamptz | |
| PK | (`tenant_id`, `request_id`) | 중복 INSERT 실패 = 재전송 |

허용 창(`S2_REPLAY_WINDOW_SEC`)이 지난 행은 주기적으로 지운다. 창 밖 요청은 시각 검사로 먼저 거부되므로 지운 뒤에도 재전송이 통과하지 않는다 **(추론)**.

### 3-9. `energy_ledger` (연동 단계)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `source` | text | 예: `A1-SharedGPU` |
| `tenant_id` | text FK | |
| `window_start`, `window_end` | timestamptz | |
| `energy_joules` | double precision | |
| `tokens` | bigint | A1이 같은 창에서 센 토큰 |
| `method` | text | A1 귀속 방법 |
| PK | (`source`, `tenant_id`, `window_start`) | 중복 수신 방지 |

### 3-10. `energy_params` (연동 단계)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `effective_from` | timestamptz PK | |
| `electricity_price_per_kwh` | numeric | 전기요금 (통화 단위 함께 저장) |
| `currency` | text | `KRW` 등 |
| `fx_to_usd` | numeric | 환율 |
| `gpu_purchase_price` | numeric | 감가상각 계산용 |
| `gpu_lifetime_hours` | numeric | |

값은 모두 사용자 입력 — [COST_MODEL.md](COST_MODEL.md) §3.

## 4. 보존 기간

| 테이블 | 보존 | 비고 |
|---|---|---|
| `audit_log` | 삭제하지 않음 (데모 기간) | 무결성 검증 대상 |
| `request_ledger` | 데모 기간 전체 | |
| `nonces` | 재전송 창 + 여유 | |

실서비스 수준의 보존 정책은 범위 밖이다.

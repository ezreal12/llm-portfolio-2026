# API 명세

| 항목 | 내용 |
|---|---|
| 문서명 | API_SPEC — 게이트웨이 HTTP API |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `ARCHITECTURE.md` · `REQUIREMENTS.md` FR-01~FR-06, FR-12, FR-13 · `../integration/INTEGRATION_CONTRACT.md` |

---

## 1. 개요

| 항목 | 값 |
|---|---|
| 기본 주소 | `http://127.0.0.1:8000` (외부 바인딩 없음, NFR-10) |
| 데이터 API | OpenAI 호환 `/v1/*` — 클라이언트는 `LLM_BASE_URL=http://localhost:8000/v1` 로 설정 |
| 관리 API | `/admin/*` — 관리 키 필요 |
| 관측 | `/metrics` (Prometheus), OTLP 내보내기 (4317/4318) |
| 인증 | 데이터 API: `Authorization: Bearer <LLM_API_KEY>` · 관리 API: `X-Admin-Key: <키>` |

## 2. 공통 헤더 (통합 계약 v0)

| 헤더 | 방향 | 필수 | 설명 |
|---|---|---|---|
| `X-Tenant-ID` | 요청 | 예 | 테넌트 식별자. 예: `tenant-a`. 등록된 값만 허용 |
| `X-Request-ID` | 요청/응답 | 아니오 | 없으면 게이트웨이가 생성해 응답 헤더로 돌려준다. 트레이스 속성 `request.id` |
| `X-Queue-Wait-Ms` | 응답 | — | 입장 제어 대기 시간(ms) |
| `X-Engine-ID` | 응답 | — | 요청을 처리한 엔진 인스턴스 ID (예: `engine-a`) |

## 3. 데이터 API (OpenAI 호환)

게이트웨이는 아래 엔드포인트를 엔진으로 중계한다. 요청·응답 본문은 OpenAI 호환 형식을 그대로 따른다. 게이트웨이가 추가로 검사하는 것은 테넌트 예산(`max_tokens` 상한)뿐이다.

| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/v1/chat/completions` | 채팅 완성. `stream: true` 지원 (SSE로 토큰 단위 중계) |
| POST | `/v1/completions` | 텍스트 완성. `stream: true` 지원 |
| GET | `/v1/models` | 요청 테넌트가 쓸 수 있는 모델 이름 목록 |

### 3-1. 요청 예

```http
POST /v1/chat/completions HTTP/1.1
Host: 127.0.0.1:8000
Authorization: Bearer <LLM_API_KEY>
X-Tenant-ID: tenant-a
Content-Type: application/json

{"model": "<LLM_MODEL>", "messages": [{"role": "user", "content": "..."}], "max_tokens": 256, "stream": true}
```

### 3-2. 게이트웨이 처리 순서

1. `X-Tenant-ID` 검사 → 미등록이면 403
2. 테넌트 예산 검사 (동시 요청 수, 분당 토큰, `max_tokens` 상한) → 초과 시 정책에 따라 429 또는 대기
3. 엔진별 세마포어 획득 (입장 제어) → 대기열 상한 초과 시 503
4. 엔진으로 중계, 스트림 전달, 첫 토큰 시각 기록
5. 클라이언트 연결 종료 시 엔진에 중단 요청 (§5)
6. 완료 후 토큰 수·지연·상태를 지표와 트레이스에 기록

## 4. 관리 API

| 메서드 | 경로 | 설명 | 관련 |
|---|---|---|---|
| GET | `/admin/tenants` | 테넌트 목록, 라우팅 대상, 예산 | FR-13 |
| GET | `/admin/tenants/{tenant_id}` | 단일 테넌트 상세 + 현재 동시 요청 수·분당 토큰 사용량 | FR-13 |
| PUT | `/admin/tenants/{tenant_id}/budget` | 예산 변경 (연동 단계에서 S2가 호출 — IR-03) | FR-05 |
| GET | `/admin/engines` | 엔진 인스턴스 상태, 세마포어 크기, 대기열 길이 | FR-04 |
| PUT | `/admin/engines/{engine_id}/admission` | 세마포어 크기 변경 (실험 하네스가 셀마다 호출) | FR-04, FR-09 |
| GET | `/admin/health` | 게이트웨이·엔진 헬스 | — |

### 4-1. 예산 객체

```json
{
  "tenant_id": "tenant-a",
  "engine_id": "engine-a",
  "lora_name": null,
  "max_concurrent_requests": 8,
  "tokens_per_minute": 60000,
  "max_tokens_per_request": 1024,
  "over_budget_policy": "reject"
}
```

| 필드 | 형식 | 설명 |
|---|---|---|
| `engine_id` | string | 공유 방식 ①에서 테넌트 전용 엔진 |
| `lora_name` | string \| null | 공유 방식 ②에서 사용할 LoRA 어댑터 이름 |
| `over_budget_policy` | `reject` \| `queue` | 초과 시 429 거부 또는 대기 |

위 숫자는 형식 예시이며 측정값이 아니다.

### 4-2. 입장 제어 객체

```json
{"engine_id": "engine-a", "max_engine_concurrency": null, "semaphore_size": 0, "queue_limit": 256}
```

- `max_engine_concurrency`: 엔진 기동 로그에서 읽은 최대 동시성(`kv_cache_tokens / max_model_len`). 수동 기입, 미기입이면 `null`
- `semaphore_size`: 기본값 = `max_engine_concurrency`의 25~50% (`INTEGRATION_MAP.md` §8, CwC). 실험에서는 25%·50%·100%를 비교

## 5. 취소 의미론

| 상황 | 게이트웨이 동작 | 기록 |
|---|---|---|
| 스트리밍 중 클라이언트 연결 종료 | 엔진 쪽 요청 중단 요청, 세마포어 즉시 반환 | `cancel_requested_at`, `slot_released_at` |
| 대기열에서 대기 중 연결 종료 | 대기열에서 제거 | `cancelled_in_queue` 카운터 |
| 엔진 오류 | 502 반환, 세마포어 반환 | 오류 카운터 |

> ⏸ 보류(웹 리서치 필요): H-07 — vLLM·SGLang·llama.cpp 각각에서 HTTP 연결 종료만으로 엔진 내부 요청이 중단되는지, 별도 abort API가 있는지. 리서치에는 *"엔진 측 `abort(request_id)`까지 호출해야 슬롯이 실제로 회수됨"*이라는 서술이 있다(`PORTFOLIO_PROJECTS.md` v1 StreamGate 근거, P5 리서치). 실측 대조 실험(전파 있음/없음)은 `EXPERIMENT_PLAN.md` M5.

## 6. 관측

### 6-1. Prometheus 지표 (`/metrics`)

| 지표 | 종류 | 라벨 | 단위 |
|---|---|---|---|
| `a1_requests_total` | counter | `tenant_id`, `engine_id`, `status` | 건 |
| `a1_ttft_ms` | histogram | `tenant_id`, `engine_id` | ms |
| `a1_itl_ms` | histogram | `tenant_id`, `engine_id` | ms |
| `a1_queue_wait_ms` | histogram | `tenant_id`, `engine_id` | ms |
| `a1_tokens_total` | counter | `tenant_id`, `engine_id`, `kind`(`input`/`output`) | 토큰 |
| `a1_inflight_requests` | gauge | `tenant_id`, `engine_id` | 건 |
| `a1_budget_rejections_total` | counter | `tenant_id`, `reason` | 건 |
| `a1_cancel_to_release_ms` | histogram | `engine_id` | ms |
| `a1_energy_joules_total` | counter | `tenant_id` | J (귀속 계산 후 갱신) |
| `a1_cost_usd_total` | counter | `tenant_id` | USD (귀속 계산 후 갱신) |

- ITL(Inter-Token Latency) = 스트림 청크 사이 간격. TPOT(Time Per Output Token) = `(e2e − TTFT) / (output_tokens − 1)`. 둘을 분리해 보고한다 (`PORTFOLIO_PROJECTS.md` §7-2).
- 지표 이름 접두사 `a1_`는 이 프로젝트의 자체 지표다. 엔진 고유 지표(vLLM `vllm:*` 등)는 엔진 `/metrics`에서 별도 수집한다.

### 6-2. 트레이스 속성 (OTLP)

| 속성 | 값 |
|---|---|
| `tenant.id` | `X-Tenant-ID` 값 |
| `request.id` | `X-Request-ID` 값 |
| `gen_ai.*` | 모델 이름, 입력/출력 토큰 수 등 |
| `energy.joules` | 요청에 배분된 에너지 (귀속 계산 후, 배치 갱신) |
| `cost.usd` | 요청에 배분된 비용 (귀속 계산 후, 배치 갱신) |

> ⏸ 보류(웹 리서치 필요): H-09 — OpenTelemetry GenAI semantic conventions의 정확한 속성 이름(모델, 입력/출력 토큰 수). 리서치에는 `gen_ai.invoke_agent.duration`, `gen_ai.execute_tool.duration` 등 에이전트 지표만 있다(`PORTFOLIO_PROJECTS.md` S2 근거).

## 7. 오류 코드

| 상태 | `error.code` | 조건 |
|---|---|---|
| 400 | `invalid_request` | 본문 형식 오류, `max_tokens`가 테넌트 상한 초과 |
| 401 | `unauthorized` | `Authorization` 또는 `X-Admin-Key` 불일치 |
| 403 | `unknown_tenant` | `X-Tenant-ID` 없음 또는 미등록 |
| 429 | `tenant_budget_exceeded` | 테넌트 예산 초과 (`over_budget_policy=reject`) |
| 502 | `engine_error` | 엔진 오류 응답 또는 연결 실패 |
| 503 | `admission_queue_full` | 엔진 대기열 상한 초과 |
| 504 | `engine_timeout` | 엔진 응답 시간 초과 |

오류 본문은 OpenAI 호환 형식 `{"error": {"message": "...", "type": "...", "code": "..."}}`을 따른다.

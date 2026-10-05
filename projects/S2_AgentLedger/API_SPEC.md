# API 명세 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | API_SPEC.md (API·인터페이스 명세) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [DATA_MODEL.md](DATA_MODEL.md) · `../integration/` (연동 계약 v0) |

기본 주소: `http://localhost:8100` (연동 계약 v0의 S2 포트)

---

## 1. 공통 규칙

### 1-1. 헤더

| 헤더 | 필수 | 의미 | 근거 |
|---|---|---|---|
| `Authorization: Bearer <키>` | 예 | 테넌트 키(LLM·조회 API) 또는 관리 키(관리 API) | FR-02 |
| `X-Tenant-ID` | 예 (관리 API 제외) | 테넌트 식별자. 키 소유 테넌트와 같아야 함 | 연동 계약 v0, FR-02, FR-07 |
| `X-Request-ID` | 예 (LLM·가드 API) | 요청마다 새로 만드는 고유값(UUID 권장). 재사용 시 409 | 연동 계약 v0, FR-06 |
| `X-Request-Timestamp` | 예 (LLM·가드 API) | 요청 생성 시각(Unix 초). 허용 범위 밖이면 거부 | FR-06 |

응답 헤더: `X-Request-ID`(그대로 반환), `X-S2-Cost-USD`(LLM 호출의 이번 요청 비용, 소수).

### 1-2. 오류 형식

```json
{ "error": { "code": "budget_exceeded", "message": "…", "request_id": "…", "audit_id": 123 } }
```

| HTTP | `code` | 상황 | 요구사항 |
|---|---|---|---|
| 401 | `unauthenticated` | 키 없음·무효 | FR-02 |
| 403 | `tenant_mismatch` | 키 소유 테넌트 ≠ `X-Tenant-ID` | FR-02, FR-07 |
| 403 | `tool_not_permitted` | 툴 scope 밖 | FR-04 |
| 409 | `replayed_request` | `X-Request-ID` 재사용 | FR-06 |
| 400 | `stale_request` | 요청 시각이 허용 범위 밖 | FR-06 |
| 429 | `budget_exceeded` | 토큰·USD 예산 초과 | FR-08 |
| 502 | `upstream_error` | 상위 LLM 오류 | FR-01 |

모든 4xx 거부는 감사 로그에 기록되고 응답에 `audit_id`를 포함한다 (FR-05).

### 1-3. 단위 (연동 계약 v0)

비용 `usd`, 토큰당 비용 `usd_per_1k_tokens`, 에너지 J(`energy_joules`), 전력 W, 시간 ms, 메모리 MiB.

---

## 2. LLM 프록시 (OpenAI 호환) — FR-01

| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/v1/chat/completions` | 요청 본문·응답 본문은 OpenAI 호환 형식 그대로. `stream: true` 지원 |
| POST | `/v1/completions` | 동일 |
| GET | `/v1/models` | 상위 LLM의 모델 목록 전달 |

- 에이전트는 `LLM_BASE_URL=http://localhost:8100/v1`, `LLM_API_KEY=<테넌트 키>`로 설정한다.
- 프록시는 상위로 보낼 때 테넌트 키를 `S2_UPSTREAM_API_KEY`로 바꾼다. 테넌트 키는 상위로 나가지 않는다.
- 요청 본문은 수정하지 않는다. 단 예산 사전 검사에 `max_tokens`(또는 동등 필드)를 읽는다.

> ⏸ 보류(웹 리서치 필요): 현행 OpenAI API에서 최대 출력 토큰 필드 이름(`max_tokens` / `max_completion_tokens` 등)과 사용량 응답의 캐시 토큰 필드 이름. 리서치(`P5_streaming/research_v2_openai_prompt_cache_websocket.json`, CURRENT)에는 캐시 단가 배수만 있고 응답 필드 이름은 확인되지 않음.

## 3. 툴 가드 — FR-04, FR-05

### `POST /guard/tool-call`

요청:

```json
{
  "agent_id": "researcher",
  "tool": "web_fetch",
  "args_digest": "sha256:…",
  "args_redacted": "{\"url\": \"https://…\"}"
}
```

응답 200:

```json
{ "decision": "allow", "audit_id": 456 }
```

거부 시 403 `tool_not_permitted` + `audit_id`. SDK는 거부를 `ToolDenied` 예외로 바꿔 에이전트에 전달한다.

## 4. 관리 API (관리 키 필요) — FR-02, FR-04, FR-07, FR-08

| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/admin/tenants` | 테넌트 생성 `{tenant_id, display_name}` |
| POST | `/admin/tenants/{tenant_id}/keys` | 테넌트 키 발급 — 원문은 이 응답에서 한 번만 반환, 저장은 해시 |
| DELETE | `/admin/tenants/{tenant_id}/keys/{key_id}` | 키 폐기 |
| PUT | `/admin/tenants/{tenant_id}/tool-scopes` | 허용 툴 목록 교체 `[{agent_id, tool}]` |
| PUT | `/admin/tenants/{tenant_id}/budget` | 예산 설정 `{period: "day"|"month", token_limit, usd_limit}` |
| PUT | `/admin/prices` | 모델별 단가 입력 `[{model, input_usd_per_1m, output_usd_per_1m, cache_read_multiplier, cache_write_multiplier}]` |
| PUT | `/admin/energy-params` | (연동 단계) 전기요금·감가상각 입력 — [COST_MODEL.md](COST_MODEL.md) §3 |

관리 작업은 모두 감사 레코드(`event_type = admin.*`)를 남긴다.

## 5. 조회 API (테넌트 키 — 자기 테넌트만) — FR-07, FR-10, FR-13, FR-14, FR-15

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/tenants/{tenant_id}/budget` | 현재 기간 한도·소진량 |
| GET | `/tenants/{tenant_id}/costs?from=&to=&group_by=day` | 기간별 토큰·비용·`usd_per_1k_tokens`·캐시 히트율 |
| GET | `/tenants/{tenant_id}/audit?from=&to=&event_type=` | 감사 레코드 조회 (가림 처리된 값만) |
| GET | `/tenants/{tenant_id}/audit/verify?from=&to=` | 해시 체인 검증 → `{ok: bool, first_broken_id: int|null}` |

`{tenant_id}`가 키 소유 테넌트와 다르면 403 `tenant_mismatch`.

`/costs` 응답 예 (형식만, 값은 예시가 아니라 필드 설명용 0):

```json
{
  "tenant_id": "tenant-a",
  "rows": [
    {
      "date": "2026-10-20",
      "input_tokens": 0, "output_tokens": 0,
      "cache_read_tokens": 0, "cache_write_tokens": 0,
      "token_cost_usd": 0, "gpu_energy_joules": null, "gpu_cost_usd": null,
      "total_cost_usd": 0, "usd_per_1k_tokens": 0, "cache_hit_rate": 0
    }
  ]
}
```

`gpu_*` 필드는 연동 단계 전에는 `null`이다.

## 6. 에너지 수신 (연동 단계) — FR-11

### `POST /ingest/energy` (A1 → S2, 연동용 서비스 키)

```json
{
  "source": "A1-SharedGPU",
  "windows": [
    {
      "tenant_id": "tenant-a",
      "window_start": "2026-11-01T00:00:00Z",
      "window_end": "2026-11-01T00:01:00Z",
      "energy_joules": 0,
      "tokens": 0,
      "method": "power_draw_integration_token_share"
    }
  ]
}
```

- 같은 `(source, tenant_id, window_start)`는 한 번만 받는다 (재전송 시 409).
- `method`는 A1이 귀속에 쓴 방법을 적는다 (A1 `ATTRIBUTION.md`가 정의).

## 7. 운영 지표·상태

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/metrics` | Prometheus 형식 지표 — [TELEMETRY_SPEC.md](TELEMETRY_SPEC.md) §4 |
| GET | `/healthz` | 기동 상태 (SLO 계산 대상 아님) |

## 8. SDK 인터페이스 (s2-sdk, Python)

```python
from s2_sdk import init, guarded_tool

init(service_name="my-agent", tenant_id="tenant-a")   # OTel 계측 + 헤더 부착 설정

@guarded_tool(agent_id="researcher", tool="web_fetch")
def web_fetch(url: str) -> str:
    ...
```

- `init`은 OpenAI 호환 클라이언트 호출에 `X-Tenant-ID`·`X-Request-ID`·`X-Request-Timestamp`를 자동으로 붙인다.
- ⏸ 보류(웹 리서치 필요): OpenLLMetry(Traceloop SDK) 최신 버전에서 LangGraph 자동 계측 활성화 방법과, Langfuse v4 `@observe`와 같은 프로세스에서 함께 쓸 때 스팬 중복 여부. 리서치에는 OpenLLMetry 0.62.4(Apache-2.0, 2026-09-29) 존재만 확인 (`P6_integration/research_v3_quantconfig_karpenter_ebpf.json`, CURRENT).

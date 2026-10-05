# 원격 측정 명세 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | TELEMETRY_SPEC.md (추적·지표 형식 + SLO·알림 규칙) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) FR-09, FR-12, FR-13, FR-15 · [ARCHITECTURE.md](ARCHITECTURE.md) · [ADR-0002](ADR/ADR-0002-otel-genai-semconv.md) · `../integration/` (연동 계약 v0) |

용어:
- **trace(추적)**: 한 사용자 요청이 여러 구성요소를 거치는 전체 경로. **span(스팬)**은 그 안의 단위 작업 하나.
- **지표(metric)**: 시간에 따라 집계되는 수치(카운터·히스토그램 등).
- **SLO**: 서비스가 지켜야 할 목표 수준. **SLI**: SLO를 재는 실제 측정값. **에러 예산**: SLO가 허용하는 실패량.

---

## 1. 수집 경로

| 출처 | 형식 | 도착지 |
|---|---|---|
| 에이전트 프로세스 (s2-sdk 계측) | OTLP (gRPC 4317 / HTTP 4318) | OTel Collector → Langfuse(추적), Prometheus(지표) |
| S2 프록시 | OTLP + Prometheus `/metrics` | 위와 같음 |
| PostgreSQL 원장·감사 | SQL | Grafana 데이터 소스 |

모든 포트·단위는 연동 계약 v0을 따른다.

## 2. 공통 속성 (모든 스팬·지표)

| 속성 | 의미 | 출처 |
|---|---|---|
| `tenant.id` | 테넌트 식별자 (`X-Tenant-ID` 값) | 연동 계약 v0 (사용자 정의 속성) |
| `request.id` | `X-Request-ID` 값 | 연동 계약 v0 (사용자 정의 속성) |
| `service.name` | `s2-proxy`, 에이전트 서비스 이름 등 | OTel 표준 리소스 속성 |

## 3. GenAI 표준 속성·지표 (OTel GenAI semconv)

아래 이름은 저장소 리서치 `P4_mlops/research_observability.json` (PARTIALLY_SUPERSEDED — 해당 항목은 대체 목록에 없음)에 기록된 것이다.

| 구분 | 이름 | S2에서의 용도 |
|---|---|---|
| 스팬 속성 | `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 원장 기록·대조 |
| 스팬 속성 | `gen_ai.usage.cache_read.input_tokens`, `gen_ai.usage.cache_write.input_tokens` | 캐시 히트율 (FR-15) |

> ⏸ 보류(웹 리서치 필요, H-02): `gen_ai.usage.cache_write.input_tokens`는 저장소 리서치에 없는 이름이다(`cache_read`만 `P4_mlops/research_observability.json`에 있음). 현행 명세로 확인 전까지 잠정 이름.

| 지표 | `gen_ai.client.operation.duration`, `gen_ai.client.operation.time_to_first_chunk` | LLM 호출 지연 |
| 지표 | `gen_ai.client.inference.usage.input_tokens`, `…output_tokens` (카운터) | 테넌트별 토큰 처리량 |
| 지표 | `gen_ai.invoke_workflow.duration`, `gen_ai.invoke_agent.duration`, `gen_ai.invoke_agent.inference_calls`, `gen_ai.invoke_agent.tool_calls`, `gen_ai.execute_tool.duration` | 에이전트·툴 단위 관측 |

> ⏸ 보류(웹 리서치 필요): 위 이름들의 현행 OTel GenAI semconv 안정화 상태와 정확한 철자(특히 캐시 토큰 속성, `gen_ai.request.model` 같은 요청 속성 이름), 그리고 OpenLLMetry·Langfuse v4가 실제로 내보내는 속성 이름과의 일치 여부.

## 4. S2 고유 지표 (Prometheus, `/metrics`)

이름 접두사 `s2_`. 모든 지표에 `tenant` 라벨.

| 지표 | 종류 | 라벨 | 의미 | 요구사항 |
|---|---|---|---|---|
| `s2_proxy_requests_total` | counter | `tenant`, `model`, `status` | 프록시 요청 수 (SLI 분모·분자) | FR-12 |
| `s2_proxy_latency_ms` | histogram | `tenant`, `model` | 프록시 전체 지연 | NFR-01 |
| `s2_proxy_overhead_ms` | histogram | `tenant` | 상위 LLM 시간을 뺀 S2 자체 지연 | NFR-01 |
| `s2_tokens_total` | counter | `tenant`, `model`, `kind`(input/output/cache_read/cache_write) | 토큰 | FR-10, FR-15 |
| `s2_cost_usd_total` | counter | `tenant`, `model` | 토큰 비용 누계 | FR-10 |
| `s2_budget_remaining_ratio` | gauge | `tenant`, `period` | 남은 예산 비율 | FR-08 |
| `s2_policy_decisions_total` | counter | `tenant`, `type`(auth/replay/budget/tool), `decision` | 정책 판정 수 | FR-02~FR-08 |
| `s2_redactions_total` | counter | `tenant`, `category` | 가림 처리 건수 | FR-03 |
| `s2_audit_write_failures_total` | counter | — | 감사 쓰기 실패 (0이어야 함) | FR-05 |
| `s2_energy_joules_total` | counter | `tenant`, `source` | (연동 단계) 수신 에너지 | FR-11 |

S2가 OTel 속성으로 붙이는 사용자 정의 값: `cost.usd`(LLM 호출 스팬), `energy.joules`(연동 단계 집계 스팬) — 연동 계약 v0.

## 5. 대시보드 (FR-13)

| 패널 | 데이터 |
|---|---|
| 테넌트별 `usd_per_1k_tokens` (일별) | PostgreSQL `request_ledger` (+ 연동 단계 `energy_ledger`) |
| 캐시 히트율 | `s2_tokens_total{kind=cache_read}` / 입력 토큰 합 |
| 예산 소진 | `s2_budget_remaining_ratio` |
| 정책 판정 (허용·거부) | `s2_policy_decisions_total` |
| 감사 사건 목록 | PostgreSQL `audit_log` |
| SLO 상태·에러 예산 잔량·번레이트 | §6 규칙 |
| LLM 추적 | Langfuse 화면 링크 (`trace_id`) |

---

## 6. SLO·알림 규칙 (S2가 제공하는 기능)

S2 프록시의 가용성을 대상으로 SLO와 번레이트 알림을 **기능으로 구현**한다 (FR-12). 운영 절차 문서가 아니라, S2가 내보내는 규칙·대시보드의 명세다.

### 6-1. SLI·SLO

| 항목 | 정의 |
|---|---|
| SLI (가용성) | 성공 요청 비율 = (`s2_proxy_requests_total` 중 5xx가 아닌 것) / 전체. 정책 거부(401·403·409·429)는 정상 동작이므로 성공으로 센다 **(설계 결정)** |
| SLO | **99.9% / 30일** |
| 에러 예산 | 0.1% — 시간으로 환산하면 30일 중 **43분** |

근거: *"Rate at which the error budget (e.g., 0.1% over 30 days = 43 minutes of unavailability) is consumed."* (`P6_integration/research_load_testing.json`, PARTIALLY_SUPERSEDED — 해당 항목은 대체 목록에 없음). 계산: 30일 × 24시간 × 60분 × 0.001 = 43.2분.

### 6-2. 번레이트

**번레이트(burn rate)**: 에러 예산이 소모되는 속도. 1x는 30일에 걸쳐 예산을 정확히 다 쓰는 속도, 14.4x는 그 14.4배.

| 규칙 | 조건 | 의미 |
|---|---|---|
| 빠른 소진 알림 | 1시간 창 번레이트 > **14.4x** 그리고 5분 창 번레이트 > **6x** | 리서치 원문 그대로: *"1h burn at 14.4x budget + 5min burn at 6x = fast burn; longer windows for slow burn"*, *"page on >14.4x"* (`P6_integration/research_load_testing.json`) |
| 느린 소진 알림 | 더 긴 창 조합 | 리서치는 "longer windows for slow burn"만 언급 — 구체 창·배율은 ⏸ 보류 |

> ⏸ 보류(웹 리서치 필요): Google SRE Workbook의 다중 창·다중 번레이트 알림 원문 확인. 리서치 파일의 "1h@14.4x + 5m@6x" 조합이 원문과 같은지 검증 필요 — 널리 알려진 형태는 "긴 창과 짧은 창(1h·5m)에 같은 배율 14.4x, 6h·30m에 6x"이다 (리서치 밖 일반지식, 미검증). 확인 후 규칙 값을 확정한다.

번레이트 계산식: `burn_rate(창) = (창 안의 실패 비율) / (1 − SLO)` = 실패 비율 / 0.001.

### 6-3. Prometheus 규칙 형식 (초안)

```yaml
# 값과 창 조합은 §6-2 보류 해소 후 확정
groups:
  - name: s2-slo
    rules:
      - record: s2:error_ratio:rate5m
        expr: sum(rate(s2_proxy_requests_total{status=~"5.."}[5m])) / sum(rate(s2_proxy_requests_total[5m]))
      - record: s2:error_ratio:rate1h
        expr: sum(rate(s2_proxy_requests_total{status=~"5.."}[1h])) / sum(rate(s2_proxy_requests_total[1h]))
      - alert: S2ErrorBudgetFastBurn
        expr: (s2:error_ratio:rate1h / 0.001) > 14.4 and (s2:error_ratio:rate5m / 0.001) > 6
        labels: { severity: page }
```

### 6-4. 알림 정확도 측정 (KPI)

상위 LLM 주소를 일부러 실패하는 주소로 바꾸는 등 장애를 주입해, 알림이 발생해야 하는 구간에서 발생했는지(놓침)와 발생하지 않아야 하는 구간에서 발생했는지(오탐)를 센다. 결과는 [RESULTS.md](RESULTS.md).

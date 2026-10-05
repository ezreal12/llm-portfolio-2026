# 비용 모델 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | COST_MODEL.md (토큰·GPU 비용 계산식) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) FR-08, FR-10, FR-11, FR-15 · [DATA_MODEL.md](DATA_MODEL.md) · [ADR-0003](ADR/ADR-0003-power-via-nvidia-smi.md) · `../A1_SharedGPU/` (연동 단계 에너지 출처) |

이 문서의 모든 단가·요금·가격 **값**은 사용자 입력 또는 보류다. 계산식만 확정한다.

---

## 1. 비용 구성

```
테넌트 t, 기간 w의 총비용
  = 토큰 비용(t, w)                       ← 독립 개발 단계부터
  + GPU 에너지 비용(t, w)                 ← 연동 단계에서만
  + GPU 감가상각 배분(t, w)               ← 연동 단계에서만

usd_per_1k_tokens(t, w) = 총비용(t, w) / (총토큰(t, w) / 1000)
총토큰 = 입력(캐시 안 됨) + 캐시 읽기 + 캐시 쓰기 + 출력
```

**GPU 에너지·감가상각 항은 연동 단계에서만 더한다** (`../../PORTFOLIO_PROJECTS.md` §5-2). 독립 개발 중 상위 LLM이 로컬 엔진이면 토큰 단가가 0이므로 총비용이 0으로 나온다. 이 경우 대시보드에 "GPU 비용 미연동"을 표시한다.

## 2. 토큰 비용

### 2-1. 식

단가는 100만 토큰당 USD (`price_table`).

```
토큰 비용 = ( input_tokens        × p_in
            + cache_read_tokens   × p_in × m_read
            + cache_write_tokens  × p_in × m_write
            + output_tokens       × p_out ) / 1,000,000
```

| 기호 | 의미 | 값 |
|---|---|---|
| `p_in`, `p_out` | 입력·출력 단가 | 사용자 입력. ⏸ 보류(웹 리서치 필요): 사용할 모델의 현재 단가 |
| `m_read` | 캐시 읽기 배수 | GPT-5.6 이후 모델: **0.1** |
| `m_write` | 캐시 쓰기 배수 | GPT-5.6 이후 모델: **1.25** / 이전 모델: 추가 요금 없음(1.0) |

근거: `P5_streaming/research_v2_openai_prompt_cache_websocket.json` (CURRENT) — *"cache_read_multiplier_gpt5_6_plus": "0.1x the uncached input-token rate"*, *"cache_write_multiplier_gpt5_6_plus": "1.25x the standard uncached input-token rate"*, *"cache_write_multiplier_earlier_models": "No additional cache-write charge"*.

> ⏸ 보류(웹 리서치 필요): OpenAI 외 제공자(Anthropic, Google 등)의 캐시 단가 배수. 리서치에는 OpenAI 값만 있음. `price_table`에 모델별로 입력.

### 2-2. 프롬프트 캐싱 비용 서사 (면접 소재)

같은 접두(시스템 프롬프트·루브릭)를 반복해서 보낼 때, 접두 부분의 입력 비용을 캐시 없는 1회 비용 대비 배수로 계산한다 (`m_write = 1.25`, `m_read = 0.1`).

| 호출 횟수 | 캐시 없음 | 캐시 사용 (첫 회 쓰기 + 나머지 읽기) |
|---|---|---|
| 2회 | 2.0x | 1.25 + 0.1 = **1.35x** |
| 10회 | 10.0x | 1.25 + 9 × 0.1 = **2.15x** |
| n회 | n | 1.25 + (n − 1) × 0.1 |

n이 커지면 접두 비용은 최대 90% 줄어든다 (읽기 배수 0.1).

같은 리서치 파일의 기록: LLM-as-judge에서 *"Fixed rubric + labeled few-shot examples precede a breakpoint; the interaction being evaluated comes after the breakpoint and is NOT written to cache. A documented deployment reported a ~70% token cache-hit rate."* — 연동 단계에서 S1의 채점 호출을 S2가 관측해 이 히트율을 직접 측정할 수 있다 (`../../PORTFOLIO_PROJECTS.md` §5-2).

### 2-3. 캐시 히트율 (FR-15)

```
캐시 히트율(t, w) = cache_read_tokens / (input_tokens + cache_read_tokens + cache_write_tokens)
```

## 3. GPU 비용 (연동 단계)

### 3-1. 에너지 출처

A1 SharedGPU가 집계 창마다 테넌트별 에너지(J)를 계산해 `POST /ingest/energy`로 보낸다. 테넌트별로 나누는 방법(귀속)은 A1의 책임이며 A1 `ATTRIBUTION.md`가 정의한다. 리서치·실측 근거:

- 데이터센터 레시피: *"Metered: integrate DCGM_FI_DEV_POWER_USAGE over time per GPU UUID, then attribute to workload via pod/namespace labels"*, *"Join with pod-level request counts to compute $/1k tokens"* (`P4_mlops/research_observability.json`, PARTIALLY_SUPERSEDED — 해당 항목은 대체 목록에 없음)
- 이 PC에서는 DCGM 대신 `nvidia-smi --query-gpu=power.draw`를 쓴다 (동작 확인, idle 21W) — [ADR-0003](ADR/ADR-0003-power-via-nvidia-smi.md)
- WDDM에서 NVML 프로세스별 메모리는 `Not available` (실측) — 전력도 GPU 전체 값만 얻을 수 있으므로 테넌트 배분은 A1이 토큰 비율 등으로 한다

### 3-2. 식

```
에너지(kWh)          = energy_joules / 3,600,000
GPU 에너지 비용(USD) = 에너지(kWh) × 전기요금(통화/kWh) × 환율(USD/통화)
감가상각 배분(USD)   = (GPU 구매가 / GPU 수명 시간) × 테넌트 GPU 사용 시간 비율 × 창 길이(시간) × 환율
```

| 입력 | 값 |
|---|---|
| 전기요금 | 사용자 입력 (`energy_params`). ⏸ 보류(웹 리서치 필요): 적용할 전기요금 단가(가정용·산업용, 누진 여부) |
| 환율 | 사용자 입력 |
| GPU 구매가·수명 시간 | 사용자 입력. 수명 가정은 추론값이며 결과 보고 시 가정임을 명시 |
| 테넌트 GPU 사용 시간 비율 | A1이 보내는 값에서 계산 — 기본은 토큰 비율 **(추론 — A1 `ATTRIBUTION.md` 확정 후 갱신)** |

### 3-3. 대조용 클라우드 단가

결과 해석 시 "같은 일을 클라우드 GPU로 했으면"의 기준선으로만 쓴다: RunPod RTX 4090 24GB $0.34/hr, RTX 5090 $0.69/hr (`P4_mlops/research_v2_serverless_gpu_modal_replicate.json`, CURRENT). RTX 5060 Ti 단가는 리서치 없음.

## 4. 예산 판정 (FR-08)

```
추정 토큰   = 입력 토큰 수(요청 본문 토큰화) + 요청의 최대 출력 토큰
추정 비용   = 위 식을 출력 = 최대 출력으로 계산 (캐시 할인 미적용 = 상한)
허용 조건   = tokens_used + 추정 토큰 ≤ token_limit  그리고  usd_used + 추정 비용 ≤ usd_limit
```

입력 토큰 수를 셀 토크나이저는 상위 모델에 맞춘다. ⏸ 보류(웹 리서치 필요): 사용할 API 모델의 공식 토크나이저 라이브러리. 로컬 엔진은 엔진이 제공하는 토큰화 엔드포인트 사용 여부 확인 필요.

## 5. 보고 형식

| 항목 | 단위 | 비고 |
|---|---|---|
| 테넌트·일별 총비용 | USD | 토큰 / GPU 에너지 / 감가상각 분리 표시 |
| `usd_per_1k_tokens` | USD / 1k tokens | 연동 계약 v0 단위 |
| 캐시 히트율 | % | |
| 에너지 | J (표시는 kWh 병기) | |
| 가정 | — | 전기요금·환율·수명 값을 결과와 함께 표기 |

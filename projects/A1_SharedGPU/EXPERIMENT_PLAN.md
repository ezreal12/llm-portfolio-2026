# 실험 계획

| 항목 | 내용 |
|---|---|
| 문서명 | EXPERIMENT_PLAN — (가)(나)(다) 가설·실험 매트릭스·측정 방법 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` · `ATTRIBUTION.md` · `BASELINE.md` · `RESULTS.md` · `ENV_CHECK.md` |

---

## 1. 가설

| ID | 주장 | 가설 | 반증 조건 |
|---|---|---|---|
| H-A | (가) 밀도 | 실가용 ~13GB에서 8B급 모델을 FP16으로는 0개, INT4로는 2개 올릴 수 있고, 2개 동시 서빙의 집계 처리량은 1개 서빙보다 높다 | INT4 2개 동시 기동 실패, 또는 집계 처리량이 1개 이하 |
| H-B | (나) 격리 | 완화책 없이 공격 테넌트가 고부하일 때 프로브 테넌트의 TTFT p95는 2배 이상 늘어나고, 입장 제어·테넌트 예산을 켜면 2배 미만으로 내려간다 | 완화 전에도 열화 <2× (간섭이 작음), 또는 완화 후에도 ≥2× |
| H-C | (다) 귀속 | 테넌트 = 프로세스 매핑 + 토큰 비율 배분으로 계산한 테넌트별 에너지는 단독 실행 측정값과 ±X% 안에서 일치한다 (X는 BASELINE 측정 후 정함) | 단독 실행 대비 오차가 커서 순위가 뒤바뀜 |

H-A의 메모리 근거 (리서치값, 실측 아님):

| 7–8B 모델 | 가중치 VRAM | 실가용 ~13GB에 올라가는 수 (KV 포함) | 출처 |
|---|---|---|---|
| FP16 | ~14GB | **0개** | `P1_quantization/research_practical_workflows.json` (PS) |
| FP8 | ~8–8.5GB | 1개 | 같은 파일 · `P6_integration/INTEGRATION_MAP.md` (CwC) |
| AWQ INT4 / GGUF Q4_K_M | ~4.4–6GB | **2개** | 같은 파일 |
| NVFP4 | ~4.5GB | 2개 (sm_120 실동작은 ENV_CHECK P-4) | `INTEGRATION_MAP.md` (CwC) |

"올라가는 수"는 가중치 + KV 캐시 여유를 고려한 (추론)이다. 실제 수는 ENV_CHECK M-1과 본 실험 D1에서 확정한다.
3–4B급 비교축("FP16 1개 vs INT4 3~4개")은 리서치 수치가 없어(리서치 없음) 직접 측정한다.

## 2. 용어

| 용어 | 뜻 |
|---|---|
| 공격 테넌트 | 높은 부하를 계속 보내는 테넌트 |
| 프로브 테넌트 | 일정한 낮은 속도로 요청을 보내 지연 변화를 재는 테넌트 |
| 열화 배율 | (공격 부하가 있을 때 프로브 TTFT p95) ÷ (공격 부하 없이 단독일 때 프로브 TTFT p95) |
| burstiness | 요청 도착 간격의 불규칙성. 리서치 기준 CV(변동계수) = 1/√burstiness — 0.1이면 CV 3.16(몰림), 1.0이면 포아송 도착, 5.0이면 0.45(균일) (`P6_integration/research_load_testing.json`, PS) |
| 셀 | 실험 매트릭스의 한 조합 (공유 방식 SM × 정밀도 Q × 부하 L × 완화책 M) |

## 3. 실험 매트릭스

### 3-1. 축

| 축 | 수준 | 비고 |
|---|---|---|
| 공유 방식 SM | SM-1: 별도 프로세스 2개(메모리 분할, 기본 시분할) · SM-2: 단일 프로세스 + multi-LoRA · SM-3: 단일 프로세스 단일 모델 + 테넌트 라우팅 | MPS는 이 PC에 없어 제외 (`ADR-0003`). SM-1은 ENV_CHECK M-1, SM-2는 L-1 통과 시 |
| 정밀도 Q | FP8 · AWQ INT4 · GGUF Q4_K_M · NVFP4(ENV_CHECK P-4 통과 시) | FP16 8B는 "0개"를 기동 실패로 기록하는 셀로만 포함 |
| 부하 L | 공격 테넌트 burstiness 0.1(스트레스) · 1.0(포아송) × 요청률 단계 | 요청률 단계는 BASELINE 단독 처리량의 50%·80%·100%·120% |
| 완화책 M | M0 없음 · M1 입장 제어 세마포어 25% · M2 세마포어 50% · M3 테넌트 예산(동시성·분당 토큰) · M4 M1+M3 · M5 취소 전파 대조(있음/없음) | 세마포어 기준값 = 엔진 기동 로그의 최대 동시성 (`INTEGRATION_MAP.md` §8, CwC) |

> ⏸ 보류(웹 리서치 필요): H-08 multi-LoRA 옵션 / H-10 NVFP4 경로 / H-14 vLLM 요청 우선순위 스케줄링 현재 지원 여부 — 지원되면 M6(우선순위)으로 추가. 리서치는 *"per-request priority is a roadmap item"*으로만 기재(`P5_streaming/research_token_streaming_opt.json`, PS).

### 3-2. 실험 묶음

| 묶음 | 목적 | 셀 구성 | 주장 |
|---|---|---|---|
| D1 밀도 | 정밀도별 탑재 가능 수와 집계 처리량 | Q × 테넌트 수(1, 2, 가능하면 3) × L(포아송, 요청률 단계) · M0 | (가) |
| D2 품질 | 정밀도별 품질 손실 | Q × 평가 태스크 (단일 테넌트, 부하 없음) | (가) |
| I1 간섭 | 완화 전 열화 배율 | SM × Q(대표 2개) × L(2 burstiness × 요청률 단계) · M0 | (나) |
| I2 완화 | 완화책별 열화 배율 | I1에서 열화가 가장 큰 3개 조합 × M1~M4 | (나) |
| I3 취소 | 취소 전파의 슬롯 회수 효과 | 대표 1개 조합 × M5(전파 있음/없음) × 취소율 단계 | (나) |
| AT1 귀속 | 귀속 오차 | 테넌트별 단독 실행 vs 동시 실행 비교 (`ATTRIBUTION.md` §7) | (다) |

셀 수가 많으므로 실행 순서는 D1 → I1 → I2 → D2 → AT1 → I3으로 두고, 각 묶음 결과로 다음 묶음의 대표 조합을 고른다.

## 4. 부하 생성과 측정 도구

| 용도 | 도구 | 근거 / 상태 |
|---|---|---|
| 서빙 부하 | `vllm bench serve` — `--burstiness`, `--ramp-up-strategy {linear\|exponential}`, `--probe-request-rate`, `--dataset-name burstgpt` | 리서치(`research_load_testing.json`, PS · `PORTFOLIO_PROJECTS.md` v1 A1 근거). > ⏸ 보류(웹 리서치 필요): H-05 현행 버전 플래그 존재 여부 |
| 처리량 한계 탐색 | GuideLLM `sweep` | 리서치(PS). 버전 보류 |
| 실 트레이스 | BurstGPT (Azure OpenAI 실트레이스 10.31M건 / 213일) | 리서치(PS) |
| 쓰지 않는 것 | wrk · Locust · k6 · JMeter · Vegeta | *"SSE 토큰 레벨 메트릭을 못 낸다"* (리서치, PS) |
| 프로브 | 하네스 내장 프로브 클라이언트 (고정 짧은 프롬프트, 고정 `max_tokens`, 고정 요청률) | 엔진 독립적으로 같은 프로브를 쓰기 위해 자체 구현 |

엔진이 vLLM이 아니면 `vllm bench serve` 대신 하네스 내장 부하기를 쓴다(OpenAI 호환 API 대상이므로 동작 방식은 같다).

## 5. 측정 항목

| 항목 | 정의 | 수집 위치 |
|---|---|---|
| TTFT p50/p95/p99 | 요청 → 첫 토큰 | 게이트웨이 `a1_ttft_ms`, 클라이언트 측 측정 병행 |
| ITL p50/p95/p99 | 스트림 청크 간격 | 게이트웨이 `a1_itl_ms` |
| TPOT | `(e2e − TTFT) / (output_tokens − 1)` — ITL과 분리 보고 | 하네스 계산 |
| 집계 처리량 | 셀 구간 전체 출력 토큰 / 구간 길이 (tok/s) | 게이트웨이 `a1_tokens_total` |
| 열화 배율 | §2 정의 | 하네스 계산 |
| 대기 시간 | 입장 제어 대기 | `a1_queue_wait_ms` |
| preemption rate | 엔진 선점 비율 | 엔진 지표 (엔진별 이름 상이, H-06) |
| KV 캐시 사용률 | 엔진 지표 | 엔진 `/metrics` (H-06) |
| 취소 → 슬롯 반환 | `slot_released_at − cancel_requested_at` | `a1_cancel_to_release_ms` |
| 품질 | per-task 정확도 + Correctness Agreement (양자화 전후 답의 일치) | D2 |
| 에너지·비용 | `ATTRIBUTION.md` | 전력 샘플러 + 귀속 계산기 |

품질 측정 원칙 (`PORTFOLIO_PROJECTS.md` §7-2): PPL만 쓰지 않고 per-task 정확도를 함께 보고한다. 리서치에 따르면 *"PPL/정확도가 보존되어도 결정 수준 드리프트가 발생"*(arXiv 2607.08734, `P1_quantization/research_quantization_metrics.json`, PS) — Correctness Agreement로 이를 측정한다.
> ⏸ 보류(웹 리서치 필요): H-11 Correctness Agreement 정확한 정의 / H-17 lm-evaluation-harness 태스크 이름.

참고 수치 (재현 대상, 실측 아님): 5060 Ti 16GB llama.cpp 7B — Q4_K_M ~79 / Q5_K_M ~70 / Q6_K ~59 / Q8_0 ~50 tok/s, Q8_0 대비 출력 유사도 *"Q4_K_M 56.6%, Q2_K 21.5%"* (`research_quantization_techniques.json`, PS).

## 6. 실행 규칙

| 규칙 | 내용 |
|---|---|
| 웜업 | 각 셀 시작 후 초기 구간 결과 폐기. 리서치: *"초기 10~30초 JIT/autotune 결과 폐기"* (PS) |
| prefix cache 오염 방지 | 동일 프롬프트 반복으로 처리량이 부풀지 않게 seed 변경 또는 서버 재시작 (리서치: vLLM 문서 경고 인용, PS) |
| coordinated omission 방지 | 응답을 기다린 뒤 다음 요청을 보내는 폐루프 대신 도착률 기반 개루프 부하 사용 |
| 반복 | 셀당 seed 3개 이상, 신뢰구간 보고 (NFR-05, NFR-06) |
| 환경 기록 | 셀마다 데스크톱 점유 VRAM, GPU 온도, 엔진 버전·설정 기록 (`BASELINE.md` 양식) |
| 무인 실행 | 셀 단위 저장, 재시작 시 완료 셀 건너뜀, 중단 신호 시 현재 셀 정리 후 종료 (FR-09, NFR-09) |
| 업무시간 | 사용자가 중단. 재개 시 마지막 미완료 셀부터 |

## 7. 판정 기준

| 가설 | 지지 | 기각 |
|---|---|---|
| H-A | INT4 2개 동시 기동 성공 + 집계 처리량 > 단일 기준값 (95% CI 기준) | 위 조건 중 하나라도 불충족 |
| H-B | M0 열화 ≥2× 이고 M1~M4 중 하나 이상에서 <2× | M0 열화 <2× 또는 모든 완화책에서 ≥2× |
| H-C | `ATTRIBUTION.md` §7 오차 기준 충족 | 기준 초과 |

결과가 가설을 기각해도 그대로 보고한다. 기각 결과도 리서치 공백(간섭 실측 0건)을 메우는 데이터다.

## 8. 연동 단계 추가 실험 (개발 중에는 하지 않음)

| ID | 내용 |
|---|---|
| X-1 | S1의 대량 채점 배치를 공격 테넌트로, 대화형 프로브를 프로브 테넌트로 두고 I1·I2 재실행 (`PORTFOLIO_PROJECTS.md` §5-2) |
| X-2 | S2가 받은 테넌트별 $/1k tokens와 A1 귀속 계산값의 일치 확인 |

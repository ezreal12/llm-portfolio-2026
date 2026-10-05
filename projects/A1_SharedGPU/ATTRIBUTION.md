# 귀속 방법론

| 항목 | 내용 |
|---|---|
| 문서명 | ATTRIBUTION — 공유 GPU에서 테넌트별 사용량·에너지·비용을 나누는 방법과 한계 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` FR-10~FR-12 · `EXPERIMENT_PLAN.md` AT1 · `../../INVESTIGATION_2026-10-05.md` §1-1, §5 · `../integration/INTEGRATION_CONTRACT.md` |

---

## 1. 문제

GPU 하나를 여러 테넌트가 나눠 쓰면 "누가 얼마나 썼는가"를 나눠야 비용을 청구하거나 예산을 집행할 수 있다. 데이터센터 환경의 표준 방법은 DCGM(NVIDIA Data Center GPU Manager)의 지표를 쿠버네티스 pod 라벨에 붙이는 것이지만, 이 PC와 GPU 공유 조건에서는 그 경로가 막혀 있다.

## 2. 왜 표준 도구로 안 되는가

### 2-1. 리서치에 있는 제약

- *"DCGM-Exporter cannot attribute metrics to containers when time-slicing is active"* (`P4_mlops/research_kubernetes_gpu.json`, PS) — time-slicing(여러 프로세스가 GPU 시간을 번갈아 쓰는 방식)을 켜면 컨테이너별 귀속이 안 된다.
- *"First-class GPU profiling (CUDA kernel attribution) is not yet native … teams still bridge to Nsight / DCGM"* (`P6_integration/research_v2_continuous_profiling.json`, C)
- 리서치가 제시하는 비용 레시피: *"integrate DCGM_FI_DEV_POWER_USAGE over time per GPU UUID, then attribute to workload via pod/namespace labels … Join with pod-level request counts to compute $/1k tokens"* (`P4_mlops/research_observability.json`, PS) — **우회법·PromQL·실측값은 없음** (`INVESTIGATION_2026-10-05.md` §5)
- DCGM·GPU Operator의 WSL2/WDDM 동작: (리서치 없음)

### 2-2. 이 PC 실측 (2026-10-05)

| 확인 | 결과 |
|---|---|
| NVML 프로세스별 GPU 메모리 (`nvidia-smi --query-compute-apps`, `nvidia-smi -q`) | `Used GPU Memory : Not available in WDDM driver model` — Windows·WSL 모두 |
| Windows 성능 카운터 `\GPU Process Memory(*)\Dedicated Usage` | 프로세스별 값은 나오지만 합계가 nvidia-smi 전체 사용량(2,838 MiB)과 불일치. Photos 프로세스 하나가 9,960 MB로 표시 |
| MPS | WSL에 바이너리 없음 → MPS의 프로세스별 자원 제한도 사용 불가 |
| `nvidia-smi --query-gpu=power.draw` | 동작 (idle 21W) — GPU 전체 단위 값 |

결론: **프로세스(=테넌트)별 GPU 메모리·연산 사용량을 직접 읽는 표준 경로가 없다.** GPU 전체 전력만 읽을 수 있다.

## 3. 우회 설계

### 3-1. 원칙

1. **테넌트 = 엔진 프로세스(또는 라우팅 키) 1:1 매핑** — 공유 방식 ①(별도 프로세스)에서는 엔진 인스턴스가 곧 테넌트다. ②③(단일 프로세스)에서는 게이트웨이의 `X-Tenant-ID`가 귀속 키다.
2. **GPU 전체 에너지를 측정하고, 테넌트별 "작업량"으로 배분한다.** 작업량은 게이트웨이가 테넌트별로 확실히 셀 수 있는 값(토큰 수, 요청 처리 시간)을 쓴다.
3. **메모리 점유는 엔진 설정값과 엔진 자체 지표로 대체한다.** 프로세스별 VRAM을 OS에서 못 읽으므로, 엔진에 할당한 메모리 비율과 엔진이 보고하는 KV 캐시 사용률을 쓴다.

### 3-2. 계산식

구간 [t0, t1]에 대해:

```
E_total = Σ_k P_k · Δt_k                        (J; P = power.draw [W], Δt = 샘플 간격 [s])
E_idle  = P_idle · (t1 − t0)                     (J; 부하 없는 상태의 평균 전력, BASELINE에서 측정)
E_active = E_total − E_idle

테넌트 i의 작업량 w_i (기본: 출력 토큰 + α·입력 토큰)
E_i = E_active · w_i / Σ_j w_j  +  E_idle · m_i / Σ_j m_j
      (m_i = 테넌트 i의 메모리 할당 비율 — 유휴 전력은 자원을 점유한 비율로 배분)

cost_i [USD] = E_i [J] / 3,600,000 × 전기요금 [USD/kWh]  +  감가 배분
usd_per_1k_tokens_i = cost_i / (tokens_i / 1000)
```

| 기호 | 정의 | 출처 |
|---|---|---|
| `power.draw` | `nvidia-smi --query-gpu=power.draw` 값 (W) | 실측 |
| α | 입력 토큰 가중치. 프리필(입력 처리)과 디코드(출력 생성)의 비용 차이를 반영 | BASELINE에서 단독 실행으로 추정 (기본값은 측정 전 미정) |
| 전기요금 | 사용자 지역 단가 | 사용자 입력 (작성 전) |
| 감가 배분 | GPU 구매가 ÷ 사용 기간을 테넌트 사용 시간 비율로 배분 | 사용자 입력 (작성 전) |

비교 기준: 클라우드 대여 단가 *"RTX 4090 24GB $0.34"*, *"RTX 5090 $0.69"*/hr (`P4_mlops/research_v2_serverless_gpu_modal_replicate.json`, C) — 자가 호스팅 비용과 비교하는 참고값으로만 쓴다.

### 3-3. 대안 작업량 지표 (실험으로 비교)

| 지표 | 장점 | 단점 |
|---|---|---|
| W1: 출력 토큰 + α·입력 토큰 | 게이트웨이에서 정확히 셈 | α 추정 필요 |
| W2: 요청 처리 시간 합 (엔진 진입 ~ 완료) | 긴 생성의 실제 점유 반영 | 동시 처리 중 시간이 겹침 |
| W3: 엔진 KV 캐시 사용률 × 시간 (공유 방식 ①에서 엔진별) | 메모리 점유 반영 | 엔진 지표 이름·정밀도 의존 (H-06) |

AT1 실험에서 W1~W3의 오차를 비교하고 기본 지표를 정한다.

## 4. 수집 경로

| 데이터 | 수집 방법 | 주기 |
|---|---|---|
| power.draw | 전력 샘플러 (WSL2 또는 컨테이너 안 `nvidia-smi`, ENV_CHECK C-3) | 1초 (H-13 확인 후 조정) |
| 테넌트별 토큰 | 게이트웨이 `a1_tokens_total{tenant_id, kind}` | 요청 완료 시 |
| 테넌트별 처리 시간 | 게이트웨이 트레이스 | 요청 완료 시 |
| 엔진 KV 캐시 사용률 | 엔진 `/metrics` → Prometheus | 스크레이프 주기 |
| 데스크톱 점유 VRAM | `nvidia-smi` 전체 사용량 (셀 시작·종료) | 셀마다 |

> ⏸ 보류(웹 리서치 필요): H-06 엔진 지표 이름 / H-13 power.draw 갱신 주기·평균 구간.

## 5. 측정 정확도 한계

| 한계 | 영향 | 대응 |
|---|---|---|
| power.draw가 순간값인지 평균값인지 미확인 | 짧은 구간 적분 오차 | 구간을 충분히 길게 잡고, 샘플 수를 결과에 함께 기록 |
| 데스크톱 앱의 GPU 사용 | E_total에 테넌트와 무관한 에너지가 섞임 | 셀 전후 idle 측정, 측정 중 다른 GPU 사용 프로그램 종료 권장 |
| 동시 처리 시 프리필·디코드 겹침 | W1의 α가 부하 패턴에 따라 달라짐 | α를 부하 수준별로 추정, 오차를 범위로 보고 |
| 단일 프로세스(②③)에서 엔진 지표는 테넌트를 구분하지 않음 | W3 사용 불가 | ②③은 W1·W2만 사용 |

## 6. 노출 (통합 계약 v0)

| 경로 | 내용 |
|---|---|
| `/metrics` | `a1_energy_joules_total{tenant_id}`, `a1_cost_usd_total{tenant_id}` |
| OTLP 트레이스 | 요청 span 속성 `tenant.id`, `request.id`, `energy.joules`, `cost.usd` (귀속 배치 계산 후 별도 이벤트로 기록) |
| 결과 파일 | 셀 JSON의 `attribution` 블록: 테넌트별 `energy_j`, `tokens`, `usd_per_1k_tokens`, 사용 지표(W1/W2/W3), α, 샘플 수 |

단위: 에너지 J, 전력 W, 시간 ms, 메모리 MiB, 비용 USD (`usd_per_1k_tokens`).
> ⏸ 보류(웹 리서치 필요): H-09 GenAI semconv 속성 이름.

## 7. 귀속 오차 검증 (EXPERIMENT_PLAN AT1)

| 단계 | 방법 |
|---|---|
| 1 | 테넌트 A만 단독 실행 → 측정 에너지 E_A_solo, 토큰 T_A |
| 2 | 테넌트 B만 단독 실행 → E_B_solo, T_B |
| 3 | A·B 동시 실행(같은 요청 집합) → 귀속 계산으로 E_A_attr, E_B_attr |
| 4 | 오차 = (E_i_attr − E_i_solo·보정) / E_i_solo. 보정은 동시 실행의 공유 idle 전력 차이를 반영 |
| 5 | 지표 W1~W3별 오차 비교, 허용 범위 X%는 BASELINE의 반복 측정 분산을 보고 정한다 |

결과는 `RESULTS.md` §4에 기록한다. 현재 값: 미측정.

## 8. 연동 단계 (`PORTFOLIO_PROJECTS.md` §5-2)

S2 AgentLedger는 `tenant.id`별 `energy.joules`·토큰 수를 받아 API 토큰 비용과 합산한다. A1은 개발 중 S2 없이 자체 결과 파일·`/metrics`로 모든 값을 검증한다.

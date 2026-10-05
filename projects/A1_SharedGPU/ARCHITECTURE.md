# 아키텍처 설계서

| 항목 | 내용 |
|---|---|
| 문서명 | ARCHITECTURE — 구성요소·데이터 흐름·배치 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` · `API_SPEC.md` · `ATTRIBUTION.md` · `EXPERIMENT_PLAN.md` · `ADR/` · `../integration/INTEGRATION_CONTRACT.md` |

---

## 1. 설계 원칙

| 원칙 | 근거 |
|---|---|
| 모델 호출은 OpenAI 호환 API 하나로 통일 | 엔진 교체·S1/S2 연동을 설정 변경으로 끝내기 위해 (NFR-07, `ADR-0005`) |
| 테넌트 경계는 게이트웨이에서 정한다 | 엔진(vLLM 등)에는 테넌트 개념이 없다. 입장 제어·예산·귀속 키를 한 곳에서 다룬다 (FR-02, FR-04, FR-05) |
| 측정 경로와 서빙 경로를 분리 | 하네스·샘플러가 멈춰도 서빙은 계속되고, 서빙 설정 변경 없이 측정 구성을 바꿀 수 있게 한다 |
| 귀속은 "프로세스 = 테넌트" 매핑을 기본으로 | NVML이 프로세스별 VRAM을 주지 않으므로(WDDM 실측) 엔진 단위 지표로 대체한다 (`ATTRIBUTION.md`) |

## 2. 구성도

```mermaid
flowchart LR
    subgraph Clients["클라이언트 (WSL2 / Windows)"]
        H[실험 하네스<br/>bench runner]
        P[프로브 클라이언트]
        X[외부 클라이언트<br/>연동 단계: S1·S2]
    end

    subgraph GW["게이트웨이 :8000 (FastAPI)"]
        R[라우터<br/>X-Tenant-ID → 엔진]
        AD[입장 제어<br/>엔진별 세마포어]
        B[테넌트 예산<br/>동시성·분당 토큰]
        C[취소 전파<br/>disconnect → abort]
        M[관리 API /admin]
        T[텔레메트리<br/>OTel + /metrics]
    end

    subgraph GPU["RTX 5060 Ti 16GB (실가용 ~13GB)"]
        E1[엔진 인스턴스 :8001<br/>tenant-a]
        E2[엔진 인스턴스 :8002<br/>tenant-b]
        EN[... :8009]
    end

    S[전력 샘플러<br/>nvidia-smi power.draw]
    AT[귀속 계산기]
    O[(OTLP 수집기 :4317/4318)]
    PR[(Prometheus :9090)]
    RS[(결과 저장소<br/>셀별 JSON)]

    H --> R
    P --> R
    X --> R
    R --> B --> AD --> E1 & E2 & EN
    C -. abort .-> E1 & E2
    T --> O
    T --> PR
    E1 & E2 -- 엔진 /metrics --> PR
    S --> RS
    H --> RS
    PR --> AT
    RS --> AT
    AT --> RS
```

공유 방식 ②(단일 프로세스 + multi-LoRA)와 ③(단일 프로세스 + 테넌트 라우팅)에서는 엔진 인스턴스가 1개이고, 라우터가 테넌트를 LoRA 어댑터 이름 또는 동일 모델로 매핑한다 (FR-08).

## 3. 구성요소

| 구성요소 | 역할 | 관련 요구사항 |
|---|---|---|
| 라우터 | `X-Tenant-ID` → 엔진 주소(또는 LoRA 이름) 매핑. 미등록 테넌트 거부. `X-Request-ID` 생성·전파 | FR-01, FR-02, FR-03 |
| 테넌트 예산 | 테넌트별 동시 요청 수, 분당 토큰 수, 최대 `max_tokens` 상한. 초과 시 거부/대기 정책 | FR-05 |
| 입장 제어 | 엔진별 비동기 세마포어. 기본값 = 엔진 기동 로그의 최대 동시성(`kv_cache_tokens / max_model_len`)의 25~50%. 대기열 길이·대기 시간 기록 | FR-04 |
| 취소 전파 | 클라이언트 연결 종료를 감지해 엔진에 중단 요청을 보내고, 슬롯 반환 시각을 기록 | FR-06 |
| 텔레메트리 | 요청 단위 트레이스(OTLP) + Prometheus 지표. 속성 `tenant.id`, `request.id`, 토큰 수, `energy.joules`(귀속 후), `cost.usd`(귀속 후) | FR-12 |
| 관리 API | 테넌트·예산 조회/변경, 엔진 상태, 대기열 | FR-13 |
| 엔진 인스턴스 | OpenAI 호환 서버. 후보: vLLM → SGLang → llama.cpp server (순서는 `ADR-0001`, 확정은 `ENV_CHECK.md`) | FR-07, FR-08, NFR-07 |
| 실험 하네스 | `EXPERIMENT_PLAN.md` 매트릭스를 셀 단위로 실행, 재시작 시 이어서 실행, 중단 신호 처리 | FR-09, NFR-09 |
| 전력 샘플러 | `nvidia-smi --query-gpu=power.draw` 주기 샘플링, 타임스탬프 기록 | FR-10 |
| 귀속 계산기 | 구간 에너지 적분 → 토큰 비율 배분 → $/1k tokens | FR-11 |
| 회귀 CI | 기준값 JSON과 비교해 P95 TTFT 회귀 판정 (A1 완성 단계) | FR-14 |

## 4. 데이터 흐름

### 4-1. 요청 처리

```
클라이언트
  │ POST /v1/chat/completions  (X-Tenant-ID: tenant-a, X-Request-ID 선택)
  ▼
라우터 ── 미등록 테넌트 → 403
  │ request.id 생성/전파, 트레이스 시작
  ▼
테넌트 예산 ── 초과 → 429 또는 대기
  ▼
입장 제어(엔진별 세마포어) ── 대기열 진입, 대기 시간 기록
  ▼
엔진 인스턴스 (OpenAI 호환, 스트리밍)
  │ 토큰 스트림
  ▼
게이트웨이 → 클라이언트 (스트림 중계, 첫 토큰 시각 = TTFT 기록)
  │ 연결 종료 감지 시 → 엔진 abort → 슬롯 반환 시각 기록
  ▼
완료: 입력/출력 토큰 수, 지연, 상태를 지표·트레이스에 기록
```

### 4-2. 측정·귀속

```
하네스: 셀 시작 시각 t0 기록 → 부하 생성(공격 테넌트 + 프로브 테넌트) → 셀 종료 t1
전력 샘플러: [t0, t1] 구간 power.draw(W) 시계열
Prometheus: 엔진별/테넌트별 토큰 카운터 [t0, t1] 증분
귀속 계산기: E = ∫ P dt (J) → 테넌트별 토큰 비율로 배분 → $/1k tokens
결과 저장소: 셀 JSON = {환경, 설정, seed, TTFT/ITL 분포, 집계 tok/s, 품질 지표, 테넌트별 J·$}
```

엔진 지표 이름(토큰 카운터, KV 캐시 사용률)은 리서치에 `vllm:num_requests_running`, `vllm:num_requests_waiting`, `vllm:gpu_cache_usage_perc`/`vllm:kv_cache_usage_perc`, `vllm:time_to_first_token_seconds`, `vllm:inter_token_latency_seconds` 등이 등장한다(`P6_integration/research_load_testing.json`, PS).
> ⏸ 보류(웹 리서치 필요): H-06 — 현행 vLLM의 정식 지표 이름(두 KV 캐시 이름 중 어느 것인지)과 프롬프트/생성 토큰 카운터 이름. SGLang·llama.cpp는 지표 이름이 다르므로 엔진 확정 후 매핑 표를 작성한다.

## 5. 핵심 설계 결정

| 주제 | 결정 | 근거 / 상태 |
|---|---|---|
| 서빙 엔진 | vLLM 우선, 실패 시 SGLang, 그다음 llama.cpp server | 리서치: SGLang은 SM120 이미지 명시(`P4_mlops/research_v2_sglang_v0520.json`, C), llama.cpp는 5060 Ti 실측(`research_quantization_techniques.json`, PS), vLLM은 sm_120 언급 없음. **확정은 ENV_CHECK** (`ADR-0001`) |
| 배치 | Docker Compose (WSL2) | `ADR-0002`. 사용자 결정 대기 항목이지만 권고안으로 설계 |
| 공유 방식 | MPS 없이 ①별도 프로세스 ②multi-LoRA ③단일 모델 라우팅 | `ADR-0003` |
| 입장 제어 기본값 | 최대 동시성의 25~50% | *"게이트웨이 세마포어는 이 값의 25~50%로 둔다. 100%로 두면 vLLM이 선점(preemption)에 들어가 ITL p99가 무너진다"* (`INTEGRATION_MAP.md` §8, CwC) |
| 취소 | 클라이언트 연결 종료 → 엔진 abort | v1 StreamGate L6 설계를 흡수. > ⏸ 보류(웹 리서치 필요): H-07 — 엔진별 abort 방식 |
| 인터페이스 | OpenAI 호환 + 통합 계약 v0 | `ADR-0005` |

## 6. 배치 (Docker Compose, 로컬)

| 서비스 | 포트 | 비고 |
|---|---|---|
| `gateway` | 8000 | `127.0.0.1` 바인딩 (NFR-10) |
| `engine-a` … `engine-n` | 8001~8009 | 공유 방식 ①에서 테넌트당 1개. ②③에서는 1개 |
| `otel-collector` | 4317 (gRPC) / 4318 (HTTP) | 연동 단계에서 S2와 공유 가능 |
| `prometheus` | 9090 | 게이트웨이·엔진 `/metrics` 수집 |
| `power-sampler` | — | WSL2에서 `nvidia-smi` 실행 (컨테이너 안/밖은 ENV_CHECK에서 결정) |
| `harness` | — | 실험 실행 시에만 기동 |

환경 변수 (통합 계약 v0):

| 변수 | 사용처 | 예 |
|---|---|---|
| `LLM_BASE_URL` | 하네스·외부 클라이언트가 게이트웨이를 가리킬 때 | `http://localhost:8000/v1` |
| `LLM_API_KEY` | 게이트웨이 호출 키 | 로컬 값 |
| `LLM_MODEL` | 요청 모델 이름 | 엔진 확정 후 결정 |

## 7. 메모리 예산 계산 방식

```
가용 VRAM = 16,311 MiB − (측정 시점 데스크톱 점유, 실측 2,838 MiB 예)
엔진 i 메모리 = 가중치 + KV 캐시 + 런타임 오버헤드
Σ 엔진 메모리 ≤ 가용 VRAM (NFR-01)
```

- 7–8B 가중치 참고값 (리서치, 대부분 RTX 4090 맥락): FP16 ~14GB · FP8 ~8–8.5GB · AWQ INT4 ~5–6GB · GGUF Q4_K_M 4.4–5.5GB · NVFP4 ~4.5GB (`P1_quantization/research_practical_workflows.json` PS, `P6_integration/INTEGRATION_MAP.md` CwC)
- KV 캐시 참고값: *"Llama-3.1-8B Q4_K_M = 4.6 GB weights + 0.5 GB KV cache at 4K"* (`research_quantization_techniques.json`, PS)
- 최대 동시성: `max_concurrency = kv_cache_tokens / max_model_len` — 엔진 기동 로그의 숫자를 읽는다(추측 금지, `INTEGRATION_MAP.md` §8)
- 여러 vLLM 인스턴스 사이 `gpu_memory_utilization` 분할 사례: (리서치 없음) → ENV_CHECK §5에서 실험으로 확인

## 8. 연동 단계 접점 (`PORTFOLIO_PROJECTS.md` §5-2)

| 접점 | A1 쪽 준비물 |
|---|---|
| S1 → A1 | 테넌트 `tenant-eval`(예) 등록, 배치 성격에 맞는 예산 프로파일 |
| S2 → A1 | `/metrics`·OTLP의 `tenant.id`·`energy.joules`, 관리 API(`/admin/tenants/{id}/budget`)로 예산 변경 수신 |

개발 중에는 S1·S2 없이 하네스·프로브 클라이언트만으로 모든 기능을 검증한다.

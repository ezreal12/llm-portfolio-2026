# 환경 검증 (0주차)

| 항목 | 내용 |
|---|---|
| 문서명 | ENV_CHECK — 착수 전 환경 검증 체크리스트 (결과 기입용 템플릿) |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) — **결과 미기입** |
| 관련 문서 | `ADR/ADR-0001`(엔진 선택) · `ADR/ADR-0002`(Compose) · `ADR/ADR-0003`(공유 방식) · `REQUIREMENTS.md` AS-01~AS-05 · `../../INVESTIGATION_2026-10-05.md` §1, §4 |

---

## 1. 목적

리서치로 판단할 수 없는 항목(`INVESTIGATION_2026-10-05.md` §4-8 "리서치로 판단 불가")을 2~3일 안에 실제로 확인하고, 결과로 **서빙 엔진·공유 방식·정밀도 범위**를 확정한다. 이 문서의 결과가 `ADR-0001`의 상태를 "보류"에서 "확정"으로 바꾼다.

## 2. 이미 확인된 사실 (2026-10-05 실측)

| 항목 | 값 |
|---|---|
| GPU | RTX 5060 Ti 16GB (16,311 MiB), compute capability 12.0 (sm_120), 180W |
| 드라이버 | 596.49, CUDA 13.2, WDDM |
| 데스크톱 상시 점유 | 2,838 MiB (측정 시점) |
| WSL2 | Ubuntu-24.04, 커널 6.6.114.1, `.wslconfig` memory=16GB / swap=4GB / networkingMode=mirrored |
| WSL 안 GPU 인식 | `nvidia-smi` 정상 |
| MPS | `/usr/lib/wsl/lib`에 `nvidia-cuda-mps-control` 없음 |
| NVML 프로세스별 VRAM | `Not available in WDDM driver model` (Windows·WSL) |
| 전력 | `nvidia-smi --query-gpu=power.draw` 동작 (idle 21W) |
| 미설치 | Docker, CUDA Toolkit(`nvcc`) |

## 3. 검증 항목

각 항목에 결과를 기입한다. 판정: ✅ 통과 / ⚠ 조건부 / ❌ 실패 / ⏭ 생략.

### 3-1. 컨테이너 런타임

| # | 확인 | 방법 | 결과 | 판정 |
|---|---|---|---|---|
| C-1 | WSL2 안에 Docker Engine 설치 | 패키지 설치 후 `docker run hello-world` | 작성 전 | |
| C-2 | NVIDIA Container Toolkit 설치 및 GPU 컨테이너 실행 | 컨테이너 안에서 `nvidia-smi` | 작성 전 | |
| C-3 | 컨테이너 안에서 power.draw 조회 가능 여부 | 컨테이너 안 `nvidia-smi --query-gpu=power.draw --format=csv` | 작성 전 | |

> ⏸ 보류(웹 리서치 필요): H-04 — NVIDIA Container Toolkit의 WSL2 지원 범위와 설치 절차. H-15 — WSL 내부 Docker Engine과 Docker Desktop 중 어느 구성을 쓸지.
> C-2 실패 시: 컨테이너 없이 WSL2 네이티브 Python 환경에서 엔진을 실행한다 (Compose는 게이트웨이·Prometheus·수집기에만 사용).

### 3-2. 서빙 엔진 (시도 순서 = `ADR-0001`)

| # | 엔진 | 확인 | 결과 | 판정 |
|---|---|---|---|---|
| E-1 | vLLM | 설치, 8B급 AWQ 또는 FP8 모델 기동, `/v1/chat/completions` 스트리밍 응답, 기동 로그의 KV 캐시 토큰 수·최대 동시성 기록 | 작성 전 | |
| E-2 | SGLang | E-1 실패 시 동일 항목 | 작성 전 | |
| E-3 | llama.cpp server | E-2 실패 시 동일 항목. GGUF Q4_K_M | 작성 전 | |

리서치 근거:
- vLLM: v0.30 릴리스 항목은 SM100/103 대상만 언급, v1 파일의 GGUF·BitsAndBytes 지원표에 Blackwell 없음 (`P4_mlops/research_v2_vllm_v030.json` C, `P2_gpu_optimization/research_vllm_sglang.json` PS) → **sm_120 동작은 리서치로 확인 불가**
- SGLang: *"publishes images for CUDA (Blackwell SM100/SM103/SM120…)"* (`P4_mlops/research_v2_sglang_v0520.json`, C)
- llama.cpp: *"On Blackwell consumer (RTX 5060 Ti 16 GB) with CUDA backend, Q4_K_M delivers ~79 tok/s … Q8_0 ~50 tok/s for Qwen2.5-Coder-7B-Instruct"* (`P1_quantization/research_quantization_techniques.json`, PS, 제3자 블로그)

> ⏸ 보류(웹 리서치 필요): H-01 vLLM 현행 버전의 sm_120 지원·설치 방법 / H-02 SGLang 현행 SM120 이미지 태그 / H-03 llama.cpp 현행 빌드의 CUDA 13·sm_120 지원과 서버 동시 슬롯 옵션.

### 3-3. 동시 기동과 메모리 분할 (공유 방식 ①의 전제)

| # | 확인 | 방법 | 결과 | 판정 |
|---|---|---|---|---|
| M-1 | 같은 GPU에 엔진 프로세스 2개 동시 기동 | 각 엔진 메모리 비율을 가용 VRAM 기준으로 나눠 설정 후 동시 기동 | 작성 전 | |
| M-2 | 메모리 비율 설정이 데스크톱 점유분을 반영하는가 | 기동 직후 `nvidia-smi` 전체 사용량 vs 설정값 비교 | 작성 전 | |
| M-3 | 두 프로세스 동시 부하 시 오류(OOM 등) 여부 | 두 엔진에 동시에 부하 1분 | 작성 전 | |

여러 인스턴스 간 `gpu_memory_utilization` 분할 사례: (리서치 없음). 실험으로만 확인한다.

### 3-4. 공유 방식 ②·③의 전제

| # | 확인 | 결과 | 판정 |
|---|---|---|---|
| L-1 | 확정 엔진에서 multi-LoRA 서빙(LoRA 2개 이상 동시) 동작 | 작성 전 | |
| L-2 | 단일 모델 1개에 테넌트 2개 라우팅 (게이트웨이만으로) | 작성 전 | |

> ⏸ 보류(웹 리서치 필요): H-08 — multi-LoRA 옵션의 현행 이름과 sm_120 동작.

### 3-5. 정밀도 범위

| # | 정밀도 | 확인 | 결과 | 판정 |
|---|---|---|---|---|
| P-1 | FP8 | 확정 엔진에서 FP8 모델 기동·응답 | 작성 전 | |
| P-2 | AWQ INT4 | 동일 | 작성 전 | |
| P-3 | GGUF Q4_K_M | llama.cpp 경로 | 작성 전 | |
| P-4 | NVFP4 | 기동·응답 (실패 시 실험 범위에서 제외) | 작성 전 | |

리서치: *"Blackwell consumer (RTX 5090/5060 Ti) → FP8 dynamic quantization (MXFP4/NVFP4 also supported via FP-Quant + QuTLASS)"* (`research_quantization_techniques.json`, PS). FlashInfer v0.7.0 *"SM120 gains … an optimized NVFP4 attention path"* (`P2_gpu_optimization/research_v2_flashinfer_cutlass.json`, C). 5060 Ti 실측은 없음.
> ⏸ 보류(웹 리서치 필요): H-10 — NVFP4의 sm_120 실행 경로와 체크포인트 가용성. H-12 — 실험 모델·체크포인트·라이선스.

### 3-6. 측정 도구

| # | 확인 | 결과 | 판정 |
|---|---|---|---|
| T-1 | `power.draw` 1초 주기 샘플링 10분 연속 기록 | 작성 전 | |
| T-2 | 엔진 `/metrics`에서 토큰 카운터·KV 캐시 사용률 확인 | 작성 전 | |
| T-3 | 부하 생성 도구(`vllm bench serve` 또는 대체) 동작, 프로브 옵션 존재 | 작성 전 | |
| T-4 | NVML 프로세스별 VRAM 재확인 (엔진 기동 상태에서) | 작성 전 | |

> ⏸ 보류(웹 리서치 필요): H-05 (bench 플래그), H-06 (지표 이름), H-13 (power.draw 갱신 주기).

## 4. 판정 규칙

| 결과 | 결정 |
|---|---|
| E-1 ✅ | 엔진 = vLLM, 공유 방식 ①②③ 모두 진행 |
| E-1 ❌, E-2 ✅ | 엔진 = SGLang. multi-LoRA는 L-1 결과에 따름 |
| E-1·E-2 ❌, E-3 ✅ | 엔진 = llama.cpp server. 정밀도는 GGUF 중심, 처리량 비교 축 축소 |
| M-1 ❌ | 공유 방식 ① 제외 (`REQUIREMENTS.md` AS-02) |
| P-4 ❌ | NVFP4 제외 |
| C-2 ❌ | 엔진은 WSL2 네이티브 실행 |

## 5. 결과 요약 (작성 전)

| 항목 | 확정값 |
|---|---|
| 서빙 엔진 | 미정 |
| 엔진 버전 | 미정 |
| 컨테이너 사용 여부 | 미정 |
| 공유 방식 | 미정 |
| 정밀도 범위 | 미정 |
| 엔진 기동 로그의 최대 동시성 (8B, 정밀도별) | 미측정 |
| 데스크톱 점유 VRAM (검증일) | 미측정 |

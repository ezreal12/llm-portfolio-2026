# 조사 보고서 — 2026-10-05

**목적**: 2026-10-05 세션에서 수행한 조사의 **방법·결과·근거**를 한곳에 남긴다. 판정 결과(프로젝트 목록)는 `PORTFOLIO_PROJECTS.md` v2, 작업 과정은 `WORKLOG.md`, 대화 흐름은 `HANDOFF_2026-10-05.md`에 있다.
**원칙**: 웹 조사 0회. 근거는 이 PC 실측 + 저장소 안의 파일뿐이다(사용자 지시: "리서치를 새로 할 생각은 없습니다. 기존 파일만 열람"). 리서치에 없으면 **(리서치 없음)**, 추론이면 **(추론)**.
**신뢰 등급 표기**: C = CURRENT (v2/v3 리서치, 또는 DATA_INDEX가 VERIFIED_CURRENT로 매긴 v1) · PS = PARTIALLY_SUPERSEDED (v1, 인용 항목이 `_staleness` 대체 목록에 없음을 확인) · CwC = CURRENT_WITH_CAVEATS (`INTEGRATION_MAP.md`)

---

## 목차

1. 이 PC 하드웨어 실측
2. 채용 수요 재조사 — "GPU·추론 분야 요구가 정말 0건인가"
3. 채용 집계 파이프라인 결함과 교정
4. 리서치 기반 실행 가능성 — 이 PC(sm_120·WSL2)에서 되는 것과 안 되는 것
5. 리서치 공백 — 단일 GPU 멀티테넌트 서빙
6. v1 포트폴리오 문서의 JD 인용 섹션 전수 대조
7. 이 조사로 확정된 결론

---

## 1. 이 PC 하드웨어 실측

**방법**: PowerShell `Get-CimInstance`(Win32_VideoController / Processor / PhysicalMemory / BaseBoard / OperatingSystem) · `Get-PhysicalDisk` · `Get-Volume` · `nvidia-smi`(Windows·WSL 양쪽) · `wsl --status / -l -v / --version` · `.wslconfig` · Windows 성능 카운터. 관리자 권한은 필요 없었다.

| 항목 | 값 |
|---|---|
| GPU | NVIDIA GeForce **RTX 5060 Ti 16GB** (16,311 MiB) · compute capability **12.0 (sm_120, Blackwell 소비자)** · 전력 한도 180W · 최대 SM 3,090MHz · 메모리 14,001MHz · PCIe 최대 Gen5 x8 |
| 드라이버 | 596.49 · CUDA 13.2 · **WDDM** 모드 (Windows가 화면 출력에 쓰는 드라이버 모드) |
| 상시 점유 | 모니터가 이 GPU에 연결됨. 측정 시점 **2,838 MiB** 사용(브라우저·Slack·VS Code 등) → **실가용 ~13GB** |
| CPU | Intel Core i5-13400F (10코어 / 16스레드) |
| RAM | Samsung DDR5-4800 **32GB 1개** (싱글채널). Windows 인식 31.8GB |
| 메인보드 | MSI PRO H610M-C EX (MS-7D56) — PCIe 4.0 슬롯으로 추정 **(추론)** |
| 저장장치 | Samsung SSD 970 EVO Plus 2TB (NVMe), C: 여유 974GB |
| OS | Windows 11 Pro 10.0.26200 |
| WSL | WSL 2.7.3.0 · Ubuntu-24.04 실행 중 · 커널 6.6.114.1 · `.wslconfig`: `memory=16GB`, `swap=4GB`, `networkingMode=mirrored`, `autoMemoryReclaim=gradual` |
| WSL 안 GPU | `nvidia-smi`가 RTX 5060 Ti 16GB 인식 · WSL 메모리 15GiB · nproc 16 · Python 3.12.3 |
| 미설치 | Docker(Windows·WSL 모두) · CUDA Toolkit(`nvcc`) · Windows Python 3.12.10은 설치됨 |

### 1-1. GPU 공유·관측에 관한 실측 사실

| 확인 | 결과 | 의미 |
|---|---|---|
| WSL 드라이버 라이브러리(`/usr/lib/wsl/lib`)에 MPS 제어 프로그램 | `nvidia-cuda-mps-control` **없음** | MPS(여러 프로세스가 GPU 연산을 동시에 나눠 쓰는 NVIDIA 기능)를 WSL에서 쓸 수 없을 가능성이 큼 |
| NVML 프로세스별 GPU 메모리 (`nvidia-smi --query-compute-apps`, `nvidia-smi -q`) | `Used GPU Memory : Not available in WDDM driver model` — **Windows·WSL 모두** | 프로세스(=테넌트)별 VRAM 사용량을 표준 도구로 알 수 없음 |
| Windows 성능 카운터 `\GPU Process Memory(*)\Dedicated Usage` | 프로세스별 값이 나오지만 **합계가 nvidia-smi 사용량(2.8GB)과 불일치** — Photos 프로세스 하나가 9,960MB로 표시 | 이 카운터를 그대로 귀속 근거로 쓸 수 없음 |
| MIG 모드 / Accounting 모드 | MIG 항목 없음(소비자 GPU) · Accounting Disabled | MIG 불가 확인 |
| `nvidia-smi --query-gpu=power.draw` | 동작 (idle 21W) | 전력 적분으로 비용 계산 가능 |

---

## 2. 채용 수요 재조사 — "GPU·추론 분야 요구가 정말 0건인가"

**계기**: 내가 질문 C(목적)를 설명하며 "GPU 분야는 채용공고 자격요건에서 직접 요구한 건이 0건"이라고 말했다. 사용자가 *"정말 이 분야 혹은 관련 분야 요구가 1건도 없었나요? 면밀하게 다시 조사하세요. 특히, git 로그나 관련 파일등으로 지금까지 조사 내역을 재확인해주세요"*라고 지시했다.

**방법**:
1. `01_build_corpus.py`로 공고 76건의 정규화 코퍼스를 재생성.
2. 공고별 섹션(자격요건 / 우대 / 주요업무 / 기술스택)에서 6개 키워드군을 전수 검색 — GPU/CUDA, 추론 엔진(vLLM·SGLang·TensorRT·TGI·llama.cpp·ONNX·KV cache 등), 추론 최적화(경량화·양자화·증류), 서빙(model serving·추론 서버·모델 배포), 성능(latency·throughput·TTFT·비용 최적화), 인프라(Kubernetes·MLOps·온프레미스·폐쇄망·분산). → **29건**에서 매치.
3. 핵심 문장은 원본 `jd_backups/*.json`의 **어느 필드에 있는지**까지 확인.
4. 저장소 안의 기존 주장과 대조 (README · WORKLOG · PORTFOLIO 문서 · `gap_analysis.json` · `INTEGRATED_INSIGHTS.json`).

### 2-1. 저장소 안의 모순 발견

| 문서 | 주장 |
|---|---|
| README · WORKLOG §8-3 · PORTFOLIO_PROJECTS_EXPLAINED | GPU 자격요건 **0건** |
| CORRECTIONS §7 · INTEGRATED_INSIGHTS · portfolio_insights · HANDOFF §4-2 | GPU 자격요건 **3건** (에너자이·다겸·복스에이아이) |

원문 확인 결과 그 3건은 전부 **우대사항**이었다. "3건"은 `03_score.py`가 사이트의 **기술스택 태그를 자격요건 구역에 합산**해서 생긴 숫자다(§3 결함 1). 즉 "0건"이 맞았다 — **CUDA/Triton/TensorRT 커널 최적화**라는 좁은 정의에서는.

### 2-2. 그러나 "관련 분야"로 넓히면 수요가 있다

사용자가 고른 주장 (라)는 커널 작성이 아니라 **LLM 추론 서빙과 GPU 자원 운영**에 속한다. 그 기준으로 원문을 다시 보면:

| 회사 / 직무 | 섹션 (원본 필드) | 원문 | 사용자 게이트 |
|---|---|---|---|
| 넥스트증권 / ML엔지니어(NLP·LLM) | **자격요건** (서술형 문장, `responsibilities` 필드에 섞여 있음) | *"…임베딩 모델 또는 소형 언어 모델의 파인튜닝·평가 경험, **모델 서빙 및 추론 성능·비용 최적화 경험**, SQL 및 대용량 텍스트 데이터 처리 경험, AWS 등 퍼블릭 클라우드 환경 활용 능력도 필수 조건에 포함된다."* | ⛔ *"4년 이상의 ML 엔지니어 경력(NLP 또는 LLM 응용 중심)이 필수"* |
| 〃 | 우대 | *"LLMOps 경험, **여러 서비스가 공유하는 AI 엔진의 플랫폼 형태 운영 경험**, … **GPU 프로파일링 및 추론 최적화 경험**, AI 코딩 에이전트 활용 경험 또는 관심, AI Harness 설계·구성 경험이 있는 지원자는 우대받을 수 있다."* | |
| 세종분석연구원 / Senior AI Engineer | **자격요건** (`qualifications`) | *"GPU 기반 학습 또는 추론 환경 운영 경험자"* | ⛔ *"AI/ML 또는 데이터 분석 경력 5년 이상"* |
| 〃 | 주요업무 / 우대 | *"GPU 학습·추론 환경 운영"* / *"GPU 서버 운영 경험자"* | |
| 모레 / LLM Platform Engineer | **자격요건** (택1) | *"API Gateway, 분산 시스템, Kubernetes controller/operator, **ML/LLM serving** 중 하나 이상의 영역에서 소프트웨어를 개발한 경험"* | ⛔ *"Rust 또는 Go 중 하나 이상"* |
| 〃 | 주요업무 | *"Performance Gateway 개발 - LLM API 호환성, 요청 라우팅, fallback/retry, backpressure와 부하 분산"*, *"Disaggregated Inference, Prefix-cache-aware routing"* | |
| 스페이스에이아이 / 데이터·멀티모달/GPU 인프라 | **자격요건** (`qualifications`) | *"GPU workload 또는 batch system 운영 경험"* | 없음 (신입~시니어) |
| 〃 | 주요업무 | *"GPU cluster 자원 scheduling·monitoring"* | |
| 복스에이아이 / Agent Infrastructure Engineer | 우대 (`preferred`) | *"vLLM, Triton 등 LLM 추론 서빙 인프라 운영 경험"* | 없음 (전 연차, 코테 없음) |
| 〃 | 주요업무 | *"…GPU 추론 클러스터, 멀티 리전 라우팅, Observability 스택까지"*, *"텔레포니와 실시간 미디어 스택의 안정성과 지연 시간을 최적화"* | |
| 에너자이 / AI 최적화 Researcher | 주요업무 / 우대 | *"SLM 추론 최적화 연구"*, *"Kubernetes를 이용한 Multi-device 자원 관리"* / *"CUDA, NEON 등을 이용하여 커널을 직접 구현"* | ⛔ 코딩테스트 명시 |
| 에너자이 / ML Engineer | 주요업무 / 우대 | *"ultra-low-bit 양자화 연구 (QAT/PTQ…)"* / *"2bit 이하 양자화"* | ⛔ 코딩테스트 |
| 다겸 / 비전 AI (병역특례) | 우대 | *"TensorRT, ONNX 또는 Pruning, Quantization 등을 활용한 모델 경량화 및 최적화 경험"* | ⛔ 석사 + 전문연구요원 |

**결론**: "GPU·추론 분야 요구 0건"은 틀렸다. 추론 서빙 **자격요건 3건 + GPU 인프라 자격요건 1건**이 있다. 다만 **서빙 자격요건 3건은 모두 사용자에게 게이트**가 걸리고, 게이트 없이 지원 가능한 직접 타깃은 **복스에이아이 Infra(우대)와 스페이스에이아이 GPU 인프라(자격요건)**다.

### 2-3. 데이터의 한계 (이 결론의 신뢰 범위)

- **원티드 13건은 우대사항 미수집** — 페이지가 "상세 정보 더 보기"로 접혀 있었다.
- **잡코리아 12건 + 인크루트 NHN 1건은 이미지 공고**라 요건 원문이 없다 (예: NHN "LLM 기술 개발").
- **수집 검색어 기록이 저장소 어디에도 없다.** 공고 구성이 에이전트·LLM 응용 쪽에 몰려 있어 인프라 직군이 과소 표집됐을 가능성이 있다 **(추론, 미검증)**.

---

## 3. 채용 집계 파이프라인 결함과 교정

**사전 확인**: `scripts/_baseline/`(gitignore 대상)이 이 PC에 없어 베이스라인 커밋 `bf71f92`에서 4개 파일을 복원했다. 10-03 판 스크립트를 그대로 재실행 → 커밋된 산출물과 **동일하게 재현**됨(차이는 동점 키워드 정렬 순서 1곳). 이 확인 뒤에 수정했다.

| # | 결함 (`03_score.py`) | 증상 | 교정 |
|---|---|---|---|
| 1 | LinkedIn 외 사이트의 `tech_stack` 태그를 자격요건에 합산 | GPU 자격요건 0 → 3, Evaluation·Production Deploy·Claude 등 과대 | 전 사이트 `tech_stack` → 본문 구역 (가중 0.30) |
| 2 | 우대 fallback이 본문 어디든 '우대' 한 단어 뒤 1,800자를 우대로 처리 | 원티드 UI `우대 언어 / 영어` 뒤 **회사 소개 전체**가 우대사항 (다키클라우드 → AIRGAP 우대 오집계) | 우대 섹션 **제목 줄**만 인정 |
| 3 | 서술형 공고의 필수/우대 문장 미판정 | 넥스트증권 필수 조건 전체가 본문 처리 | 섹션 제목이 없으면 문장 단위 판정 |
| 4 | 자격요건 필드 안에 섞인 우대 항목·우대 블록·업무 섹션·기술스택 블록을 자격요건으로 처리 | 케인앤클루 `8) MCP 서버 구축·운영 경험 … 있으신 분 우대` 등이 자격요건 → MCP·Harness 과대. 인크루트 파서가 자격요건 필드에 `2. 부여업무`·`15) 기술 스택`까지 넣어 둠 | 자격요건 필드를 재분할: 우대 → 우대 구역, 업무·기술스택 → 본문 구역 |

**렉시콘(`02_profile.py`)**: `LLM 서빙/추론 최적화`·`GPU 인프라 운영` 신설, `GPU 최적화`는 커널만, `MLOps`에서 서빙 패턴 이동, `LLM 평가`에 `평가하는 체계`·`출력 평가`·`grader` 보강.

**검증**: 결함 4와 평가 렉시콘 보강은 §6의 수동 대조와 자동 집계를 맞춰 보다가 발견했다. 최종적으로 **Evaluation 8/3/6, MCP 자격 1이 수동 대조와 일치**한다. `07_validate.py`에 기대값을 고정했고 ALL CHECKS PASSED.

**결과 수치**: `job_market_analysis/CORRECTIONS_2026-10-03.md` §0. 커밋 `46b013c`, `0bf02f6`.

---

## 4. 리서치 기반 실행 가능성 — 이 PC(sm_120·WSL2)

**방법**: 읽기 전용 서브에이전트가 P1~P6 리서치를 검색(sm_120 · 5090 · 5060 · Blackwell · WSL · MPS · time-slicing · DCGM · NVFP4 · FP8 · FlashAttention · vLLM · SGLang · llama.cpp · KV cache · Prometheus 2 등). `archive/`와 자기모순 확정 파일은 제외. 리서치 전체에 5060 Ti를 직접 다룬 항목은 거의 없고 대부분 "RTX 5090(SM120)" 기준이라, **같은 sm_120 계열** 범위에서만 옮겨 적용한다.

### 4-1. 추론 엔진의 sm_120 지원

| 엔진 | 리서치 내용 | 출처 (등급) |
|---|---|---|
| TensorRT-LLM | **공식 지원** — *"sm120 (RTX 50 series Blackwell consumer, e.g. RTX 5090)"*, 양자화 NVFP4·MXFP4·FP8. 단 어텐션 백엔드 *"TRTLLM (SM100/103 only)"*, *"FA4 (SM90 only)"* → sm_120에선 VANILLA(FlashAttention)만으로 읽힘 **(추론)** | `P2/research_tensorrt_llm.json` (C) |
| SGLang v0.5.20 | *"publishes images for CUDA (Blackwell SM100/SM103/SM120…)"* | `P4/research_v2_sglang_v0520.json` (C) |
| vLLM v0.30 | **sm_120 전용 언급 없음** — 릴리스 항목은 SM100/103 대상. v1 파일의 GGUF·BitsAndBytes 지원표에 Blackwell 없음 | `P4/research_v2_vllm_v030.json` (C), `P2/research_vllm_sglang.json` (PS) |
| llama.cpp | **5060 Ti 16GB 실측 있음** — *"Q4_K_M delivers ~79 tok/s … Q8_0 ~50 tok/s for Qwen2.5-Coder-7B-Instruct"* (제3자 블로그) | `P1/research_quantization_techniques.json` (PS) |
| FlashAttention-3 | *"Hopper (sm_90) 전용 … RTX 5090 (sm_120)도 불가"* | v2 공통 `_hardware_reality` (C) |
| FlashAttention-4 | *"targets Hopper and Blackwell GPUs (H100, B200)"* — sm_120 여부 **(리서치 없음)** | `P6/research_v3_quantconfig_karpenter_ebpf.json` (C) |
| FlashInfer v0.7.0 | *"fmha_v2 (SM120)"*, *"SM120 gains … an optimized NVFP4 attention path"* — 단 성능 수치는 SM100/103 기준 | `P2/research_v2_flashinfer_cutlass.json` (C) |

### 4-2. 정밀도 지원

- *"Blackwell consumer (RTX 5090/5060 Ti) → FP8 dynamic quantization (MXFP4/NVFP4 also supported via FP-Quant + QuTLASS)"* (`research_quantization_techniques.json`, PS)
- *"NVIDIA Blackwell (B200, B100, RTX 50-series). Required for NVFP4 recipes"* (`P1/research_v2_deepseek_v4_quantization.json`, C) → **"5090이어야 NVFP4" 서술은 없음. 기준은 아키텍처.** v1 PORTFOLIO의 "5090이면 NVFP4까지 / 4090이면 FP8까지"는 이 PC(Blackwell)에 대해 NVFP4 가능 쪽으로 읽힌다. 실동작은 미확인.
- ⚠ `research_v2_mistral_nvfp4.json`(C)은 *"Blackwell (SM_120, B100/B200/B300/GB200 NVL72)"*로 데이터센터 칩을 SM_120으로 오기 — **소비자 GPU 근거로 쓰지 말 것**.

### 4-3. 13GB에 들어가는 것 (리서치 수치, 대부분 4090 맥락)

| 모델 | 포맷 | VRAM | 출처 |
|---|---|---|---|
| 7–8B | FP16 | 14GB | `research_practical_workflows.json` (PS) |
| 7–8B | FP8 | ~8–8.5GB | 〃, INTEGRATION_MAP (CwC) |
| 7–8B | AWQ INT4 | ~5–6GB | 〃 |
| 7–8B | GGUF Q4_K_M | 4.4–5.5GB | 〃 |
| 7–8B | NVFP4 | ~4.5GB | INTEGRATION_MAP (CwC) |
| 13–14B | AWQ + FP8 KV | ~10–12GB | `research_practical_workflows.json` (PS) |
| 13–14B | GGUF Q4_K_M | ~8.5GB | 〃 |
| Phi-4 14B | Q4_K_M + 4K 컨텍스트 | ~10.2GB | `research_open_source_models.json` (PS) |
| 3B급 | — | **(리서치 없음)** | |

KV 캐시: *"FP16 KV cache at 16k context consumes ~4 GB for a 14B model; FP8 KV cache halves this"* · *"Llama-3.1-8B Q4_K_M = 4.6 GB weights + 0.5 GB KV cache at 4K"* · 동시성 공식 `max_concurrency = kv_cache_tokens / max_model_len`.
여러 vLLM 인스턴스 간 `gpu_memory_utilization` 분할 사례: **(리서치 없음)**.

### 4-4. GPU 공유

- MIG: *"A100, H100, H200, B200 … not on consumer GPUs"* (`P4/research_kubernetes_gpu.json`, PS)
- Time-slicing: *"All NVIDIA GPUs (incl. legacy/consumer)"*, *"no memory or fault isolation"*. **DCGM 제약 원문**: *"DCGM-Exporter cannot attribute metrics to containers when time-slicing is active"* (같은 파일)
- MPS: *"All NVIDIA GPUs"*, k8s에서는 *"Not yet a first-class GPU Operator mode (manual setup)"*. CUDA 13.4 *"mps_v3 … SM partition controls, cgroup-integrated GPU memory limits"* (`P2/research_v2_cuda_tile_ir.json`, C) — **단 이 PC의 WSL에는 MPS 바이너리가 없음(실측)**
- CUDA green contexts: **(리서치 없음)**

### 4-5. WSL2 / Windows

WSL2·WDDM 환경의 GPU 공유·DCGM·GPU Operator·k3s/kind·Cilium/eBPF·Docker GPU — **전부 (리서치 없음)**. "GPU Operator/DCGM은 네이티브 Linux가 필요하다"는 명시도 리서치에 없다.

### 4-6. 평가 모델·전력

- Prometheus 2 7B: *"7B fits on 16GB consumer GPU"* (정밀도 미기재) — 실가용 13GB엔 그대로 적용 불가. 7B FP16 가중치만 ~14GB → **양자화 필수 (추론)**. M-Prometheus 3B, HHEM-2.1(CPU 가능) 대안 (`P3/research_llm_as_judge.json`, `research_ragas.json`, PS)
- 전력 귀속: *"integrate DCGM_FI_DEV_POWER_USAGE over time per GPU UUID, then attribute to workload via pod/namespace labels … Join with pod-level request counts to compute $/1k tokens"* (`P4/research_observability.json`, PS). nvidia-smi `power.draw` 비교: **(리서치 없음)** — 이 PC에서 동작은 실측 확인.

### 4-7. 소비자 GPU 실측 수치 존재 여부

v1의 "4090/5090 단일 GPU 벤치 레퍼런스 데이터 전무"는 **과장**이었다. 단일 스트림 수치가 있다: RTX 4090 Qwen2.5-14B AWQ-Marlin *"135 tok/s b=1, 720 agg b=16"* · RTX 5090 RWKV-7 7.2B fp16 *"145+ tok/s"* · **RTX 5060 Ti llama.cpp 7B 79/70/59/50 tok/s**. 커널 단위(TFLOPS) 수치는 H100/B200 기준뿐이라는 주장은 유지.

### 4-8. 요약

| 막힘 | 가능 | 리서치로 판단 불가 |
|---|---|---|
| MIG · FA-3 · 멀티 GPU 전용 기능 · TensorRT-LLM의 TRTLLM/FA4 백엔드 · Prometheus 2 7B FP16 · time-slicing 하 DCGM 컨테이너 귀속 · (실측) WSL MPS · (실측) NVML 프로세스별 VRAM | llama.cpp GGUF 7B · 7–8B Q4/AWQ/FP8, 14B Q4/AWQ · FP8 · NVFP4/MXFP4(FP-Quant 경로) · SGLang sm_120 이미지 · TensorRT-LLM sm120(Linux) · HHEM CPU · 3B 심판 · time-slicing | WSL2의 Docker GPU·k3s·Cilium·DCGM·GPU Operator · vLLM v0.30 sm_120 경로 · FA4 sm_120 · 양자화 Prometheus VRAM · 다중 인스턴스 메모리 분할 · power.draw vs DCGM · green context · 5060 Ti의 vLLM/SGLang 처리량 |

---

## 5. 리서치 공백 — 단일 GPU 멀티테넌트 서빙 (A1 SharedGPU의 기준 ②)

| 주제 | 있는 것 (재현 영역) | 없는 것 (기여 영역) |
|---|---|---|
| 한 GPU 위 여러 모델·테넌트 | 선점·KV 블록 예산 개념, `kv_cache_utilization`·`preemption_count` 지표 (`P5/research_token_streaming_opt.json`, PS) · 게이트웨이 세마포어 = 엔진 최대 동시성(`kv_cache_tokens / max_model_len`)의 25~50% 규칙 (INTEGRATION_MAP §8, CwC) · multi-LoRA 개념 (`P4/research_ray_bentoml.json`, PS) · Kueue AdmissionFairSharing(작업 단위) (C) · 예측 지연 스케줄링 TTFT/ITL 40% 감소(데이터센터) (C) | punica · S-LoRA · VTC 공정 스케줄러 · `max-loras` · **0건** · `gpu_memory_utilization` 분할 다중 프로세스 사례 0건 · 테넌트별 KV 예산 0건 · 우선순위 스케줄링은 *"roadmap item"*으로만 (구버전 가능성) |
| 함께 올린 워크로드의 간섭 | `--probe-request-rate` 도구 (`P6/research_load_testing.json`) · 목표 *"프로브 TTFT p95 열화 <2×"* (INTEGRATION_MAP §N-2, 설계값) | **간섭 열화 실측값 0건 (어떤 GPU 기준으로도)** · 완화책 전후 비교 0건 · time-slicing vs MPS 간섭 비교 0건 |
| 소비자 GPU 양자화 트레이드오프 | 5060 Ti llama.cpp tok/s · Q8_0 대비 출력 유사도 *"Q4_K_M 56.6%, Q2_K 21.5%"* · 4090 AWQ/FP8 tok/s · GGUF ΔPPL | Correctness Agreement 공개 구현 0건 · 5060 Ti에서 vLLM 동시 요청 NVFP4/FP8/AWQ 비교 0건 · **여러 모델 동시 탑재 상태의 밀도·품질 곡선 0건** |
| 테넌트별 GPU 귀속 | DCGM time-slicing 귀속 불가 제약 · vLLM 지표 목록(`vllm:num_requests_running`, `vllm:gpu_cache_usage_perc`/`kv_cache_usage_perc` — 이름 확인 필요) · eBPF `cuLaunchKernel` 추적 · *"GPU profiling … not yet native … bridge to Nsight / DCGM"* | **우회법 0건** (리서치가 제약만 지적) · vLLM 지표에 테넌트 라벨 없음 · cgroup 기반 귀속 0건 |
| 비용 귀속 | DCGM 전력 적분 레시피 · RunPod RTX 4090 $0.34/hr, 5090 $0.69/hr | PromQL·실측값 0건 · 공유 GPU 테넌트 간 배분 규칙 0건 |

**가장 강한 기여 각도**: ① 간섭 매트릭스 + 완화책 전후 비교 ② 귀속 불가 재현 + 우회(테넌트=프로세스 매핑 + vLLM 지표 + 전력 토큰 비율 배분) → 테넌트별 $/1k tokens ③ 16GB 밀도·품질 프런티어 + Correctness Agreement.
**합치기**: v1 A1 ConsumerBench 전체 + A2의 GPU 비용 부분 + A3의 L2 admission → 하나의 프로젝트(= v2 A1 SharedGPU).

---

## 6. v1 포트폴리오 문서의 JD 인용 섹션 전수 대조

**방법**: 읽기 전용 서브에이전트가 v1 `PORTFOLIO_PROJECTS.md` §2~4·§6의 JD 인용 전부를 원본에서 찾아 실제 섹션을 확인. 집계는 유효 59건, JD 1건은 가장 높은 섹션 한 곳에만 계수(자격 > 우대 > 주요업무 > 본문 > tech_stack).

### 6-1. 섹션 표기가 틀린 인용

| 프로젝트 | 회사 | 인용 | v1 표기 | 실제 |
|---|---|---|---|---|
| S1 | 케인앤클루 | "평가 하네스 구축: 골든 테스트 셋 설계, LLM-as-a-judge, 회귀 테스트" | 자격요건 5번 | **주요업무(2. 부여업무)**. 실제 자격요건 5)는 *"LLM 출력 품질을 평가해 본 경험 (평가 지표·테스트 셋을 직접 설계…)"*. 경력 10~20년 |
| S3·B2 | 퀀텀에이아이 | "기술 제안서(RFP 대응) 작성 주도" | 자격요건 | **주요업무 2)** |
| S3·B2 | 퀀텀에이아이 | "C-Level 대상 기술 프리젠테이션(PT)" | 자격요건 | **주요업무 3)** |
| B1 | 다키클라우드 | "팀에 정착시키고 … 기술 리더십" | 자격요건 | **주요업무** |
| A3 | OpenAI AAE·Architect | "실시간 시스템 direct 요구 2건" | 자격요건 | **원문에 없음** (real-time·streaming·SSE 단어 없음, latency만) |
| S3 | 애자일소다 | "AgentX팀은 온프레미스·폐쇄망…" | (strong) | **팀소개(본문)** + 주요업무. 자격요건에 폐쇄망 없음 |
| B2 | OpenAI | "Success is measured by production systems…" | FDE 근거 | **Applied AI Engineer** 공고의 본문 |

### 6-2. 집계 주장 검증

| v1 주장 | 검증 결과 (자격 / 우대 / 주요업무 / 본문) |
|---|---|
| S1 평가 18건, 자격 8건+ | 18건 = **8 / 3 / 6 / 1** (건수는 맞지만 구성이 다름: 넥스트증권·복스에이아이 FDE가 새로 자격요건, 누리미디어·딥파인·Mistral은 학위 게이트) |
| S1 "★ 등급 자체가 없음" | 부분 사실 — 사용자 목록엔 없지만 `02_profile.py`가 ★★로 추론 |
| S2 MCP 6건 | 7건 = **1 / 2 / 4 / 0** — 자격요건은 연합인포맥스(신입·수습) 1건. 케인앤클루 "11회"는 본문 3회 |
| S3 온프레·폐쇄망 8건 | **5건 = 1 / 1 / 2 / 1** — "관련 3"은 원문 근거 없음 |
| S3 K8s 11건 | 11건 = 4 / 3 / 2 / 1 + tech 1 (자격: 모레⛔·micro1(계약직)·다키⛔·베스핀) |
| S3 MLOps 10건 | 용어 기준 **5건 = 0 / 4 / 0 / 1** — 자격요건 0 |
| Observability 10건 | 16건 = 5 / 2 / 8 / 1 — LLM 관측 도구 직접 요구는 우대 2건(케인앤클루·복스 FDE) |
| A2 Guardrail·거버넌스·감사로그 14건 | 13건 = 6 / 3 / 4 / 0 (자격 중 한국쓰리엠은 노이즈 후보). 직접 재확인한 강한 근거: 오토메타 *"audit logging, … tenant 격리"*, OpenAI *"governance"*, [주요SI] *"보안·접근 제어"* |
| A3 실시간 direct 3 + 관련 7 | 자격 **2** (오토메타 SSE/queue, 다키⛔) / 우대 3 / 업무 4 — OpenAI 0 |
| B1 AI 코딩 자격요건 13건 | **자격 9 JD(8개사)** / 우대 3 — 비AI 직무·게이트 다수 |
| B1 리더십 6건 | **자격 0** / 우대 5 / 업무 1 |
| B2 FDE 13건(20%) | 제목 기준 13건(22%) ✓ |
| B2 고객대면 15건 | 21건 = 11 / 0 / 7 / 3, 엄격 기준 자격 8건 |
| 포지셔닝 Agent 30 + RAG 19 + FDE 15 | Agent 28, RAG 19, FDE 어휘 12 — **중복 합산**. 합집합 **35건(자격 수준 24건)** |

### 6-3. 게이트 주석이 빠졌던 곳

케인앤클루(경력 10년↑) · 다키클라우드(Go + 7년↑) — `HARD_GATES` 미등록 · 연합인포맥스(신입·수습 6개월) · imweb(과제 테스트) · 더블유매치(유료 과제 + 라이브 과제) · BJAK(영어·온라인 평가) · 넥스트증권(ML 4년↑) · 세종분석연구원(5년↑).

---

## 7. 이 조사로 확정된 결론

1. **GPU 커널 최적화·양자화**는 자격요건 0건 — v1의 기각 판정은 유지.
2. **LLM 추론 서빙**은 자격요건 3건이 실재하지만 전부 사용자 게이트. 이 분야 프로젝트(A1 SharedGPU)는 **Tier A** — 게이트 없는 직접 타깃은 복스에이아이 Infra·스페이스에이아이.
3. **평가**가 사용자 대상 영역 중 수요 최강(자격 8). S1 최우선 유지.
4. **관측·보안·감사**는 자격요건에 반복 등장 → AgentLedger를 거버넌스로 넓혀 **Tier S**로 승격.
5. **MCP·폐쇄망**은 자격요건이 약하고(각 1건), **최상위 매칭 기업의 주요업무**에 있다 → Tier A.
6. **이 PC**는 MPS 없음·NVML 프로세스별 VRAM 불가·실가용 13GB. 이 제약 자체가 A1의 (다) 귀속 문제의 출발점이 된다.
7. WSL2에서의 GPU Operator·DCGM·Cilium·vLLM sm_120 동작은 리서치로 판단할 수 없다 → **A1 착수 전 2~3일 환경 검증**이 필요하다.

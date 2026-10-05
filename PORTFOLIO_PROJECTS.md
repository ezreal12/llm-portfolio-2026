# 포트폴리오 프로젝트안 v2 — 근거 기반 재판정

**작성**: 2026-10-05 (v1: 2026-10-03, git `31403be`) · **근거**: 채용공고 유효 59건 원문 섹션 대조 + 기술 리서치 P1~P6 + 이 PC 실측
**대상**: 풀스택 4년 + AI 에이전트 2년 / 학사 / 코테 회피 / 연봉 중심 / 한국 거주 / 재직 중(주 10~15h, 장시간 벤치는 업무시간 외)
**장비 (2026-10-05 실측)**: RTX 5060 Ti 16GB (Blackwell sm_120, 데스크톱이 상시 ~2.8GB 점유 → **실가용 ~13GB**) · Windows 11 + WSL2 Ubuntu 24.04 · i5-13400F · RAM 32GB(싱글채널, WSL 16GB 배정) · NVMe 2TB

> 모든 JD 인용은 `job_market_analysis/jd_backups/` 원문의 **실제 섹션**(자격요건 / 우대 / 주요업무 / 본문)을 확인한 것입니다.
> 리서치 인용은 `DATA_INDEX.json` 신뢰 등급을 따릅니다. 리서치에 없는 내용은 **(리서치 없음)**, 추론은 **(추론)** 으로 표기합니다.

---

## 변경 요약 — v1에서 무엇이 왜 바뀌었나

v1은 세 가지 잘못된 전제 위에 있었습니다.

1. **채용 수요 숫자에 집계 결함이 있었습니다.** 기술스택 태그·자격요건 필드 안의 우대 항목이 자격요건으로 세어졌고, 서술형 공고의 필수 문장은 놓쳤습니다. 교정 내역은 `job_market_analysis/CORRECTIONS_2026-10-03.md` §0.
2. **JD 인용의 섹션 표기가 상당수 틀렸습니다.** 예: 퀀텀에이아이 RFP·PT는 자격요건이 아니라 주요업무, OpenAI "실시간 direct 2건"은 원문에 없음, 케인앤클루 "MCP 11회"는 본문 3회.
3. **장비 전제가 RTX 4090 24GB였습니다.** 실제는 5060 Ti 16GB(실가용 ~13GB) + WSL2입니다. WSL2에는 MPS 바이너리가 없고, NVML은 프로세스별 GPU 메모리를 `Not available in WDDM driver model`로 반환합니다(실측).

| v1 | v2 | 이유 |
|---|---|---|
| S1 K-AgentEval | **S1 유지 · 최우선** | 평가 자격요건 8건으로 사용자 대상 영역 중 최강. 넥스트증권·복스에이아이 필수 문장이 새로 확인됨 |
| A2 AgentLedger | **S2로 승격 + 범위 확장** | 관측(자격 5) + 보안·감사·테넌트 격리(자격 3~4)가 확인됨. 비용 대시보드 → **에이전트 거버넌스** |
| 기각 5 MIG + A1 ConsumerBench | **A1 SharedGPU 신설** (A1 흡수) | 사용자 결정(2026-10-05: 핵심 주장 (라) 셋 다). 추론 서빙 자격요건 3건 확인 — 단 **3건 모두 사용자에게 게이트가 걸림** |
| S2 MCP-Gate | **A2로 강등** | MCP 자격요건은 신입 공고 1건뿐. 다만 점수 1·3위 기업(알프레드·마드라스체크)의 **주요업무**에 있음 |
| S3 AirgapStack | **A3로 강등 + 재설계** | 폐쇄망 자격요건 1건. GPU Operator·DCGM·Cilium의 WSL2 동작은 리서치 없음 → GPU 경로 분리 |
| A3 StreamGate | **B3로 강등 (흡수 권고)** | 실시간 자격요건 2건(1건 게이트). 핵심 부품이 S2·A1·A2와 겹침 |
| B1 HarnessOps · B2 DemoKit | 유지 (근거 수정) | 리더십 자격요건 0건(우대 5건) 등 숫자 정정 |

---

## 0. 판정 기준

| 기준 | v2 정의 |
|---|---|
| **① 시장 수요** | 원문 섹션별로 셉니다. **자격요건**(지원 조건) > **주요업무**(입사 후 하는 일 — 포트폴리오가 직접 증명하는 대상) > **우대**. v1은 자격요건만 셌지만, 주요업무에 반복 등장하는 일도 포트폴리오 가치가 크므로 함께 봅니다. **사용자에게 걸리는 게이트**(경력 연수·석사·코테·미보유 언어)를 반드시 같이 적습니다 |
| **② 리서치 공백** | 리서치에 공개 데이터가 있으면 재현, 없으면 기여 |
| **③ 이 PC + 재직 중 실행 가능** | 5060 Ti 16GB(실가용 ~13GB) · WSL2 · 주 10~15h. 장시간 벤치는 업무시간 외 무인 실행 |
| **④ 기존 자산 재활용** | ★★★ 자산(하네스·MCP·AIRGAP·FDE·LangGraph·FastAPI)에서 출발하는가 |

### 0-1. 주제별 수요표 (유효 59건, 원문 섹션 대조, 2026-10-05)

| 주제 | 자격 / 우대 / 주요업무 | 자격요건 기업 (⛔ = 사용자 게이트) |
|---|---|---|
| **LLM 평가** | **8 / 3 / 6** | 넥스트증권(⛔ML 4년↑) · 케인앤클루(⛔경력 10년↑) · OpenAI Applied AI Engineer · 복스에이아이 FDE · BJAK · Anthropic · OpenAI Architect(약함) · 딥파인(⛔석사) |
| **관측(Observability)** | **5 / 2 / 8** | OpenAI AAE · imweb · 복스에이아이 Infra · 어쎈드 · 케인앤클루(⛔) |
| **보안·감사·거버넌스** | **3~4 / 4 / 4** | 오토메타 *(audit logging, tenant 격리)* · OpenAI AAE *(governance)* · [주요SI업체] *(보안·접근 제어)* · (더블유매치 *인증·권한* — 일반 백엔드) |
| FDE / 고객대면 | 6 / 0 / 7 (FDE 직함 13건) | OpenAI · Anthropic · Mistral(⛔석사) · 데이원 · 복스에이아이 |
| **LLM 서빙 / 추론 최적화** | **3 / 2 / 4** | 넥스트증권(⛔ML 4년↑) · 세종분석연구원(⛔AI/ML·데이터 5년↑) · 모레(⛔Rust/Go, 택1 조건) |
| GPU 인프라 운영 | 1 / 2 / (본문 6) | 스페이스에이아이 GPU 인프라 *(GPU workload 또는 batch system 운영 경험)* |
| MCP | **1 / 2 / 4** | 연합인포맥스(⛔신입·수습 6개월) — 우대: 케인앤클루(⛔), TVING(⛔Kotlin/Java) — **주요업무: 알프레드(95.0) · 마드라스체크(94.4)** · Enhans · 누리미디어(⛔) |
| AIRGAP / 폐쇄망 | **1 / 1 / 2** | [주요SI업체] — 우대: 퀀텀에이아이 — 주요업무: **애자일소다(91.6)** · 핀커스(on-prem) |
| 실시간 / 스트리밍 | 2 / 3 / 4 | 오토메타 *(SSE/queue 이해)* · 다키클라우드(⛔Go·7년↑) |
| AI 코딩 도구 활용 | 9 JD / 3 / 0 | KRAFTON · Enhans · imweb(비AI) · 더블유매치 ×2 · 파인우드(분석가) · 연합(⛔) · TVING(⛔) · 다키(⛔) |
| 리더십 | **0** / 5 / 1 | 자격요건 요구 없음 |
| 양자화 | 0 / 4 / — | 우대: 에너자이(⛔코테) · 다겸(⛔석사) |
| GPU 커널 최적화 | 0 / 3 / — | 우대: 에너자이(⛔) · 다겸(⛔) |

주의: **원티드 13건은 우대사항이 수집되지 않았습니다**(페이지 접힘). 알프레드·오토메타·마드라스체크·애자일소다 등의 "우대 0"은 "모름"입니다. 잡코리아 12건과 인크루트 NHN은 이미지 공고라 요건 원문이 없습니다.

### 0-2. 포지셔닝 (모든 프로젝트의 상위 서사)

```
❌ "LangChain / LangGraph / MCP 전문가"           → LangChain/LangGraph 자격 3건, MCP 자격 1건(신입)
✅ "프로덕션 Agent 시스템을 설계·배포·평가·운영하는  → Agent·RAG·FDE 합집합 35건 (자격요건 수준 24건)
    엔지니어 (폐쇄망 포함)"
```

v1의 "Agent 30 + RAG 19 + FDE 15"는 같은 공고를 중복 합산한 숫자였습니다.

---

## 1. 기각 — 근거와 함께

| 기각 아이디어 | 기각 근거 (v2) |
|---|---|
| **양자화 파이프라인 단독** | 자격요건 0건, 우대 4건(전부 게이트 기업). Qwen2.5-7B 하나에 커뮤니티 GGUF 변종 427개 → 재현 가치 없음. **양자화는 A1의 수단으로만** 씀 |
| **CUDA/Triton 커널 최적화 단독** | 자격요건 0건, 우대 3건(전부 게이트). FlashAttention-3는 sm_90 전용이라 이 PC(sm_120) 불가. 커널 단위 수치는 리서치 전체가 H100/B200 기준 |
| **대규모 파인튜닝 (DPO/RLHF)** | 파인튜닝 자격요건 2건(넥스트증권 "임베딩·소형 언어모델 파인튜닝·평가", 케인앤클루) — 둘 다 사용자 게이트. ★★★ 자산이지만 헤드라인이 아니라 서브 불릿 |
| **Ray Serve / Triton Inference Server 운영 단독** | 해당 도구를 지정한 공고는 복스에이아이 우대 1건. 서빙 수요 자체는 **A1에서 vLLM 기반으로** 다룸 |
| **멀티노드 EP / MegaMoE / WideEP** | 8×B200급 필요. **2026-10-03 사용자 지시로 최종 제외** |
| **Istio 전체 서비스메시** | GPU pod 사이드카는 KV 캐시 메모리를 뺏는 2026 안티패턴. Cilium(사이드카 0) |
| **자체 SaaS / 서비스 런칭** | 완성·수익이 불확실해 제출 시점을 통제할 수 없음 |
| **평가 플랫폼을 처음부터 자작** | DeepEval + RAGAS + Langfuse 조합으로 충분. 바퀴 재발명은 감점 |
| ~~MIG GPU 파티셔닝~~ | **기각 해제 → A1 SharedGPU로 재구성.** 진짜 MIG는 여전히 소비자 GPU 불가 |

---

## 2. Tier S — 간판 프로젝트 2개

### S1. `K-AgentEval` — 한국어 에이전트 평가 하네스 ⭐ 관심 항목

> **한 줄**: 에이전트 출력을 판정하는 심판을, 먼저 평가해서 신뢰도를 숫자로 증명하는 한국어 평가 하네스.

**① 시장 — 사용자 대상 영역 중 자격요건 최다 (8 / 3 / 6)**

| 기업 (매칭) | 섹션 | JD 원문 |
|---|---|---|
| **넥스트증권** (75.9) | **자격요건** | *"LLM 산출물의 품질을 정량적으로 평가하는 체계를 직접 구축해본 경험"* ⛔ ML 경력 4년↑ |
| **복스에이아이 FDE** (89.6) | **자격요건** | *"LLM 프롬프팅과 출력 평가에 대한 본인만의 노하우가 있으신 분"* — 전 연차 오픈, 코테 없음 |
| **OpenAI Applied AI Engineer** (80.5) | **자격요건** | *"evaluate AI systems systematically using representative data, graders, production signals, and human judgment"* / 주요업무 *"evaluation harnesses"* |
| **케인앤클루** (79.0) | **자격요건 5)** | *"LLM 출력 품질을 평가해 본 경험 (평가 지표·테스트 셋을 직접 설계…)"* / 주요업무 *"평가 하네스 구축: 골든 테스트 셋 설계, LLM-as-a-judge, 회귀 테스트"* ⛔ 경력 10년↑ |
| **KRAFTON** (94.8) | 우대 / 주요업무 | 우대 *"Agent Benchmark 공략 혹은 구축 경험"* / 주요업무 *"Agent의 성능과 한계를 체계적으로 측정하기 위한 Benchmark를 설계·구축"* |
| 스페이스에이아이 Benchmark (80.1) | 우대 | *"ML benchmark · evaluation framework · leaderboard"* |
| 하이텔레서비스 (81.1) | 우대 / 주요업무 | *"LLM Evaluation 체계 구축"* (기획 직무, 5년↑) |
| 알프레드 (95.0) · 오토메타 (86.5) | 주요업무 | *"에이전트 응답 품질과 신뢰성을 정량적으로 평가(Evaluation)하는 체계 구축"* / *"unit / integration / golden trace / e2e 테스트"* |

v1이 "자격요건 5번"으로 적은 케인앤클루 *"평가 하네스 구축…"* 문장은 실제로는 **주요업무**입니다. 자격요건 5)는 위 표의 문장입니다.
사용자 등급: 제공 목록에는 없고, `02_profile.py`가 "자체 하네스 ★★★"에서 **★★로 추론**했습니다.

**② 리서치 공백 — 공개 데이터 0건**

1. **한국어 LLM-as-judge 정렬 데이터 0건** — KoBEST/KMMLU에 심판 정렬을 측정한 공개 데이터가 없음. M-Prometheus는 다국어지만 한국어 구체 수치 없음
2. **Ko-IFEval / 한국어 추론 스위트가 "개발 중"으로만 언급**
3. **`Correctness Agreement` 메트릭의 공개 구현 레퍼런스 없음** (arXiv 2607.08734 — PPL/정확도가 보존되어도 결정 수준 드리프트 발생)

**구현할 것 — "심판을 믿기 전에 심판을 평가했다"**

| 구성 | 근거 |
|---|---|
| swap-and-vote + position consistency 측정 | Shi et al.(AACL-IJCNLP 2025) 15개 심판 × 150,000+ 평가. 품질 격차가 position bias의 최강 조절변수 |
| Cohen's κ / Krippendorff α 로 인간 정렬 | Langfuse human-vs-AI confusion matrix, TruLens `alignment_report` |
| logprob weighted scoring | `top_logprobs=5`로 '1'~'5' 토큰 확률 가중합 → 정수 bias 제거 + ~10x 안정 |
| PoLL 소형 심판 패널 | Verga et al. 2024 — 소형 다양 심판 패널 > 단일 GPT-4, 7x 저렴 |
| 티어드 캐스케이드 | 로컬 소형 심판 1차 → 임계값 ±0.2만 프런티어 승급 = 70~85% 절감 |
| 통계 유의성 | 3 seed + bootstrap 95% CI + paired McNemar |

측정 축: KMMLU(35,030문항, 원본 한국어 시험) · KoBEST(KB-HellaSwag 4지선다 재구성판) · KMMLU-Pro · KoBALT · Ko-LongBench · KoMT-Bench.
하지 말 것: 평가 플랫폼 자작 / Arize Phoenix(Elastic License 2.0) / `ragas.metrics.X` 레거시 API / 프로덕션 메트릭 5개 초과.

**③ 이 PC — 가능 (로컬 심판은 양자화 필수)**

- 리서치의 "Prometheus 2 7B fits on 16GB consumer GPU"는 실가용 ~13GB인 이 PC에 그대로 적용되지 않습니다. 7–8B FP16 가중치만 ~14GB입니다(`research_practical_workflows.json`).
- → 로컬 심판은 **7B Q4/AWQ(~4.4–6GB)** 또는 **M-Prometheus 3B**. HHEM-2.1은 CPU로 실행 가능.
- 로컬 추론 경로는 **llama.cpp**가 확실합니다(5060 Ti 16GB 실측 있음: 7B Q4_K_M ~79 tok/s). vLLM의 sm_120 경로는 리서치로 확인되지 않음.
- API 심판: `gemini-2.5-flash-lite` $0.02~0.08 / 1k judgments.

**KPI**: 심판-인간 일치 κ 0.6+ · position consistency 측정값 보고 · 캐스케이드 비용 절감 70~85% · 한국어 벤치 3종 lm-eval 커스텀 태스크 등록
**비용·기간**: ~$0 (+API 소액) · **2~3주**
**커버**: 복스에이아이 FDE · OpenAI · BJAK · 넥스트증권 · KRAFTON · 알프레드 · 오토메타 · 스페이스에이아이 · 하이텔레서비스

---

### S2. `AgentLedger` — 에이전트 거버넌스·관측·비용 ⭐ 관심 항목 (v1 A2에서 승격)

> **한 줄**: 에이전트 실행을 추적하고(관측), 권한·감사·테넌트 격리를 강제하고(거버넌스), 토큰·GPU 비용을 $/1k tokens로 계산한다.

**① 시장 — v1이 본 것보다 강함**

v1은 "비용 대시보드"로 설계해 근거가 우대 1건(케인앤클루)뿐이었습니다. 원문 대조 결과 **관측과 보안·감사가 자격요건에 반복 등장**합니다.

| 기업 (매칭) | 섹션 | JD 원문 |
|---|---|---|
| **오토메타** (86.5, 3-10년 ✓) | **자격요건** | *"보안 기본기 (secret redaction, 최소 권한, audit logging, replay protection, tenant 격리)"* / 주요업무 *"agent 실행 로그, tool-call telemetry, 실패 패턴, 비용·token budget, 품질 지표 수집 및 개선"* |
| **OpenAI Applied AI Engineer** (80.5) | **자격요건** | *"…reliability, observability, latency, cost, safety, security, and governance"* |
| **복스에이아이 Infra** (80.5, 전 연차) | **자격요건** | *"메트릭·로그·트레이스 기반의 Observability 스택 구축 경험"* / 주요업무 *"SLO, 에러 버짓, 알림 체계"* |
| **[주요SI업체]** (85.7) | **자격요건** | *"보안·접근 제어 기술"*, *"데이터 보안, 품질, 계보 관리"* |
| 복스에이아이 FDE (89.6) | 우대 | *"Langfuse 등 LLM 관측성 도구로 프로덕션 LLM 시스템을 운영해 본 경험"* |
| 케인앤클루 (79.0) | 우대 10) | *"LLM 옵저버빌리티·LLMOps 도구 실무 경험 (Langfuse, LangSmith 등 트레이싱·비용 추적·프롬프트 레지스트리)"* |
| 넥스트증권 (75.9) | 우대 | *"LLMOps 경험"*, *"금융 콘텐츠 생성 시 규제·컴플라이언스 제약을 고려한 시스템 설계 경험"* |

**② 리서치 공백**

1. **에이전트 비용 귀속의 구체 쿼리·수치 없음** — 리서치에는 "DCGM 전력 적분 → pod 라벨 귀속 → $/1k tokens" 레시피만 있고 PromQL·실측값이 없음 (`research_observability.json`)
2. **한 GPU를 여러 테넌트가 나눠 쓸 때의 비용 배분 규칙 없음** → A1이 만들고, 연동 단계에서 S2에 합산 (§5-2)
3. **OTel GenAI semconv 기반 에이전트 거버넌스(권한·감사) 레퍼런스 구현 없음** (추론 — 리서치에 semconv 메트릭 정의는 있으나 거버넌스 결합 예제 없음)

**구현할 것**

| 계층 | 내용 |
|---|---|
| 관측 | 기존 멀티에이전트+LangGraph(★★★)에 `Traceloop.init()` + Langfuse v4 `@observe` → OTel GenAI semconv (`gen_ai.invoke_agent.duration` / `.tool_calls` / `gen_ai.execute_tool.duration`) |
| 거버넌스 | **오토메타 자격요건 5개 항목을 그대로 구현**: secret redaction(로그·트레이스 마스킹) · 최소 권한(툴별 scope) · audit logging(불변 감사로그) · replay protection(요청 nonce) · tenant 격리(테넌트별 키·예산·데이터 경계) |
| 비용 | 토큰 비용(API 단가·캐시 할인) + 로컬 GPU 비용(전력 적분 + 감가) → **테넌트별 $/1k tokens** |
| SLO | 에러 예산(99.9%/30일 = 43분) · multi-window 번레이트 알림(1h@14.4x + 5m@6x) |

비용 서사(면접 소재): 프롬프트 캐싱 cache read 0.1x / write 1.25x → 1 write + 1 read = 1.35x (vs 2.0x). LLM-as-judge에서 고정 루브릭을 breakpoint 앞에 두어 캐시 히트율 ~70% → **S1과 직접 연결**.

**③ 이 PC — 가능 (DCGM 대신 nvidia-smi)**

- DCGM의 WSL2/WDDM 동작은 리서치 없음. 대신 `nvidia-smi --query-gpu=power.draw`가 이 PC에서 동작함을 확인했습니다(실측 21W idle).
- 전력 샘플링 → 적분은 직접 구현합니다. 이 차이 자체가 "데이터센터 레시피를 소비자 환경에 이식했다"는 서사가 됩니다.

**KPI**: 테넌트별 $/1k tokens · 캐시 히트율 · 토큰 예산 초과 차단율 · 감사로그 누락 0건(장애 주입 테스트) · secret 유출 0건(fuzz) · 번레이트 알림 정확도
**비용·기간**: $0 · **2주** (S1과 독립 개발, 연동은 §5-2)
**커버**: 오토메타 · OpenAI · 복스에이아이 ×2 · [주요SI업체] · 케인앤클루 · 넥스트증권

---

## 3. Tier A — 보강 프로젝트 3개

### A1. `SharedGPU` — 16GB 한 장을 여러 테넌트가 나눠 쓸 때의 밀도·간섭·귀속 ⭐ 관심 항목 (기각 5 재구성 + v1 A1 흡수)

> **한 줄**: MIG가 없는 소비자 GPU에서 "한 장을 여러 서비스가 독립적으로 나눠 쓰기"를 양자화·스케줄링·관측으로 구현하고, 그 대가를 숫자로 보고한다.

**사용자 결정 (2026-10-05)**: 핵심 주장 **(라) — 아래 셋을 하나로**. 이 PC 사용, 업무시간 외 무인 벤치 가능, WSL2 사용 가능.

| 주장 | 내용 |
|---|---|
| (가) 밀도 | 양자화가 소비자 GPU의 MIG 대체물이다 — 몇 개를 올리고, 처리량·품질을 얼마나 잃는가 |
| (나) 격리 | 한 테넌트의 부하가 다른 테넌트의 TTFT/ITL을 얼마나 망가뜨리고, 무엇으로 막는가 |
| (다) 귀속 | 공유 GPU에서 테넌트별 사용량·비용을 어떻게 나누는가 (DCGM이 못 하는 것) |

**① 시장 — 수요는 실재하지만 자격요건 3건 모두 사용자에게 게이트가 걸림**

| 기업 (매칭) | 섹션 | JD 원문 | 사용자 게이트 |
|---|---|---|---|
| **넥스트증권** (75.9) | **자격요건** | *"모델 서빙 및 추론 성능·비용 최적화 경험"* / 우대 *"GPU 프로파일링 및 추론 최적화 경험"*, ***"여러 서비스가 공유하는 AI 엔진의 플랫폼 형태 운영 경험"*** ← (나)(다)와 정확히 일치 | ⛔ ML 엔지니어 경력 4년↑ 필수 |
| **세종분석연구원** (73.9) | **자격요건** | *"GPU 기반 학습 또는 추론 환경 운영 경험자"* / 주요업무 *"GPU 학습·추론 환경 운영"* / 우대 *"GPU 서버 운영 경험자"* | ⛔ AI/ML·데이터 경력 5년↑ |
| 모레 (43.8) | 자격요건(택1) | *"API Gateway, 분산 시스템, Kubernetes controller/operator, ML/LLM serving 중 하나 이상"* / 주요업무 Performance Gateway·backpressure·Observability | ⛔ Rust 또는 Go 필수 |
| **복스에이아이 Infra** (80.5) | 우대 | *"vLLM, Triton 등 LLM 추론 서빙 인프라 운영 경험"* / 주요업무 *"GPU 추론 클러스터"*, 지연 시간 최적화 | 없음 (전 연차 오픈, 코테 없음) |
| **스페이스에이아이 GPU 인프라** (73.6) | 자격요건 | *"GPU workload 또는 batch system 운영 경험"* / 주요업무 *"GPU cluster 자원 scheduling·monitoring"* | 없음 (신입~시니어). 단 Physical AI 학습 인프라 |

→ **지원 가능한 직접 타깃은 복스에이아이 Infra·스페이스에이아이**이고, 넥스트증권·세종분석연구원은 경력 요건을 이 프로젝트 + AI 2년으로 설득해야 하는 도전 지원입니다. "GPU 분야 수요 0건"은 틀렸지만, **"이 분야로 지금 바로 뚫을 자격요건 좌석이 많다"도 아닙니다.** 그래서 Tier S가 아니라 Tier A입니다.

**② 리서치 공백 — 이 프로젝트의 가장 큰 강점**

| 축 | 리서치에 있는 것 (재현) | 없는 것 (기여) |
|---|---|---|
| (가) 밀도 | 단일 스트림 tok/s — **5060 Ti 16GB llama.cpp 7B: Q4_K_M ~79 / Q5_K_M ~70 / Q8_0 ~50 tok/s**, 4090 AWQ-Marlin 14B 135 tok/s | **여러 모델을 함께 올린 상태의 집계 처리량·SLO 곡선 0건** · 5060 Ti에서 NVFP4 vs AWQ vs FP8 동시 요청 비교 0건 · Correctness Agreement 공개 구현 0건 |
| (나) 격리 | 도구: `vllm bench serve --probe-request-rate`, 목표 "프로브 TTFT p95 열화 <2×"(INTEGRATION_MAP 설계값) | **간섭 열화 실측값 0건 (어떤 GPU 기준으로도)** · 완화책 전후 비교 0건 · 테넌트별 KV 예산 방법 0건 |
| (다) 귀속 | *"DCGM-Exporter cannot attribute metrics to containers when time-slicing is active"* (`research_kubernetes_gpu.json`) | **우회법 0건** — 리서치가 제약만 지적. vLLM 지표엔 테넌트 라벨 없음 |

v1 A1의 "4090/5090 벤치 레퍼런스 전무"는 **과장이었습니다** — 단일 스트림 수치는 존재합니다. 기여는 "함께 올렸을 때"에 있습니다.

**16GB 기준 명제 재산정** (v1·WORKLOG의 "24GB: FP16 8B 1개 vs INT4 3~4개"는 4090 기준)

| 7–8B 모델 | 가중치 VRAM (리서치) | 실가용 ~13GB에 올라가는 수 (KV 포함, 추론) |
|---|---|---|
| FP16 | ~14GB | **0개** |
| FP8 | ~8–8.5GB | 1개 |
| AWQ INT4 / GGUF Q4_K_M | ~4.4–6GB | **2개** |
| NVFP4 | ~4.5GB | 2개 (sm_120 실동작은 착수 시 확인) |

→ 명제: **"FP16으로는 한 개도 못 올리는 8B를, INT4로 두 테넌트에 나눠 준다"**. 3–4B급으로 "FP16 1개 vs INT4 3~4개" 비교축을 추가할 수 있으나 3B 수치는 리서치 없음 → 직접 측정.

**설계 — 실험 매트릭스**

| 축 | 수준 |
|---|---|
| 공유 방식 | ① 별도 프로세스 2개(`gpu_memory_utilization` 분할, 기본 time-slicing) ② 단일 프로세스 + multi-LoRA ③ 단일 프로세스 단일 모델 + 테넌트 라우팅 · (MPS는 WSL2에 바이너리 없음 — 실측) |
| 정밀도 | FP8 / AWQ INT4 / GGUF Q4_K_M / NVFP4(가능 시) |
| 부하 | burstiness 0.1(스트레스) · 1.0(Poisson), 공격 테넌트 vs 프로브 테넌트 |
| 완화책 | 게이트웨이 admission 세마포어(엔진 최대 동시성 `kv_cache_tokens / max_model_len`의 25~50%, INTEGRATION_MAP §8) · 테넌트별 `max_num_seqs`/`max_model_len` 예산 · 취소 → `abort(request_id)` → 슬롯 회수 (← v1 A3의 L2·L6) |
| 측정 | 집계 tok/s · 프로브 TTFT/ITL p95 열화 배율 · 품질(per-task 정확도 + Correctness Agreement) · 테넌트별 VRAM·전력·$/1k tokens |

**(다) 귀속 — 이미 재현된 출발점 (2026-10-05 실측)**

- NVML 프로세스별 메모리: `Used GPU Memory : Not available in WDDM driver model` (Windows·WSL 양쪽)
- Windows 성능 카운터 `GPU Process Memory(*)\Dedicated Usage`: 프로세스별 값은 나오나 **합계가 nvidia-smi 사용량(2.8GB)과 불일치** (한 프로세스가 9.9GB로 표시)
- 우회 설계: 테넌트 = 프로세스 1:1 매핑 + 각 vLLM 프로세스의 Prometheus 지표(KV 캐시 사용률·처리 토큰) + `nvidia-smi power.draw` 적분을 토큰 비율로 배분 → **연동 단계에서** S2 AgentLedger 비용 계산에 합산 (§5-2)

**③ 이 PC — 조건부. 착수 전 환경 검증(2~3일) 필수**

| 확인 항목 | 리서치 상태 | 막히면 |
|---|---|---|
| WSL2 + Docker + NVIDIA Container Toolkit | 리서치 없음 | WSL2 네이티브 Python 환경으로 진행 |
| **vLLM의 sm_120(5060 Ti) 동작** | **리서치 없음** — v0.30 항목은 SM100/103 대상, GGUF·BnB 지원표에 Blackwell 없음 | SGLang(SM120 이미지 제공 명시) 또는 llama.cpp server(5060 Ti 실측 있음) |
| NVFP4 on sm_120 | "Blackwell 소비자 지원" 서술은 있으나 5060 Ti 실측 없음 | FP8 / AWQ만으로 진행 |
| 프로세스 2개 동시 기동 | 리서치 없음 | 단일 프로세스 multi-LoRA로 축소 |
| `nvidia-smi power.draw` 샘플링 | 이 PC에서 동작 확인 | — |

선택 범위 (사용자 결정 대기):
- **진짜 MIG 대조군**: RunPod A100 PCIe 80GB $1.19/hr × 8h ≈ **$10**. "MIG vs 소비자 대체물" 직접 비교가 생기면 설득력이 크게 오름
- **CUDA green context**: 리서치 0건. 포함하면 웹 조사 선행 필요 → 현재 "리서치 새로 안 함" 방침과 충돌하므로 **제외 권고**
- Kubernetes: WSL2에서의 GPU Operator·device plugin 동작은 리서치 없음 → **Docker Compose 권고**

**④ 자산**: AIRGAP 오프라인 로컬 LLM 호스팅(★★★)에 서빙 경험 내포 — 단 사용 엔진·동시성 규모는 프로필에 없어 `02_profile.py`가 ★로 보수 산정. **사용자 확인 필요.**

**KPI**: 16GB 밀도 곡선(정밀도 × 테넌트 수 → 집계 tok/s·SLO 충족) · 프로브 TTFT p95 열화 배율(완화 전 → 후, 목표 <2×) · 테넌트별 $/1k tokens · 취소 → 슬롯 회수 시간 · 회귀 CI(P95 TTFT 회귀 >5% fail)
**비용·기간**: $0 (+선택 $10) · **4~5주** (벤치는 업무시간 외 무인 실행)
**커버**: 복스에이아이 Infra · 스페이스에이아이 GPU · 넥스트증권(도전) · 세종분석연구원(도전) · 모레(Go 학습 시)

---

### A2. `MCP-Gate` — MCP Streamable HTTP 프로덕션 게이트웨이 (v1 S2에서 강등)

> **한 줄**: stdio 토이 서버가 아니라, 세션·재개·인증·관측을 갖춘 프로덕션 MCP 전송 계층.

**① 시장 — 자격요건은 약하지만 최상위 매칭 기업의 "하는 일"**

| 기업 (매칭) | 섹션 | JD 원문 |
|---|---|---|
| **알프레드** (95.0, 1위) | 주요업무 | *"MCP 기반의 툴/데이터 연동 레이어 및 A2A(Agent-to-Agent) 협업 프로토콜 설계"* |
| **마드라스체크** (94.4) | 주요업무 + **자격요건** | 주요업무 *"MCP 도구 서버 및 검색 연동"*, *"flow Data API 및 MCP 서버 개발"* / 자격요건 *"인증·권한 체계(OAuth 등)에 대한 이해"* |
| Enhans (84.5) | 주요업무 | *"MCP·외부 툴 연동"* |
| 케인앤클루 (79.0) | 우대 8) | *"MCP 서버 구축·운영 경험"* ⛔ 경력 10년↑ |
| 연합인포맥스 (51.7) | 자격요건 / 우대 | *"에이전트·LLM 시스템 감각 (MCP·Function Calling·RAG)"* / *"자체 에이전트·MCP 서버 설계·운영 경험"* ⛔ 신입·수습 6개월 |
| TVING (42.0) | 우대 / 주요업무 | *"백오피스 MCP 서버 개발"* ⛔ Kotlin/Java·Spring |

v1의 "6건 전부 고연봉 · 케인앤클루 11회 언급 · 하나만 고른다면 S2"는 철회합니다. 자격요건 1건은 신입 공고, 연봉 명시는 케인앤클루 1곳, MCP 언급은 본문 3회입니다.
그래도 A로 남기는 이유: **점수 1·3위 기업의 주요업무에 MCP 서버 개발이 있고**, Figma MCP 서버(★★★)를 이미 만든 자산이 있어 투자 대비 효율이 높습니다.

**② 리서치 공백** (v1과 동일, 유효): ① 서버측 per-stream resumability 구현 코드 없음 ② 🇰🇷 한국어가 SSE 청크 경계에서 깨지는 문제 0건 ③ 🇰🇷 PII 마스킹이 청크 경계에 걸칠 때의 누출 미조사

**구현 범위**: 단일 `/mcp` 엔드포인트(POST+GET SSE) · `Mcp-Session-Id` 라이프사이클 · `MCP-Protocol-Version` 네고 · per-stream Last-Event-ID 리플레이(Redis TTL) · **OAuth 2.1 + Dynamic Client Registration**(마드라스체크 자격요건과 연결) · Origin 검증 · 취소 의미론(disconnect ≠ 취소) · 🇰🇷 한글 안전 청킹 · 🇰🇷 PII 경계 마스킹 · 관측(OpenLLMetry MCP 자동 계측). v1 B3(StreamGate)의 SSE·취소 부품이 여기로 들어옵니다.
하지 말 것: `sse_starlette`(FastAPI 0.135+ 네이티브 존재) · `anyio.sleep(0)` 누락 · "Granian RSGI 도입" 주장.

**③ 이 PC**: GPU 불필요. 가능.
**KPI**: resume 성공률 100%(강제 끊김 주입) · 🇰🇷 한글 깨짐 0건(경계 fuzz 1,000회) · 🇰🇷 PII 경계 누출 0건 + 추가 지연 실측 · 동시 SSE 256~512
**비용·기간**: $0 · **3주**
**커버**: 알프레드 · 마드라스체크 · Enhans · (케인앤클루 · 연합인포맥스 · TVING — 게이트)

---

### A3. `AirgapStack` — 에어갭 LLM 플랫폼 오프라인 번들 (v1 S3에서 강등 + 재설계)

> **한 줄**: 인터넷 없는 환경에 LLM 에이전트 플랫폼을 설치·서명검증·관측까지 끝내는 오프라인 번들 + 제안서.

**① 시장 — 자격요건 1건, 그러나 희소 자산과 정확히 맞물림**

| 기업 (매칭) | 섹션 | JD 원문 |
|---|---|---|
| **애자일소다** (91.6) | 팀소개 + **주요업무** | *"AgentX팀은 온프레미스·폐쇄망(air-gapped) 환경에서 AI Agent를 개발하고 안정적으로 운영할 수 있는 플랫폼을 책임지는 팀"* / 주요업무 *"폐쇄망 환경에서 안정적으로 동작하도록 개선"*. 자격요건엔 폐쇄망 없음(Python REST·React·RDBMS·LLM 이해 — 4항목 전부 보유) |
| **[주요SI업체]** (85.7) | **자격요건** | *"팔란티어 apollo를 통해 클라우드·온프레미스·폐쇄망 어디서든 자동 배포·업데이트 가능 역량"* (헤드헌터 대리 공고) |
| 퀀텀에이아이 (82.1) | 우대 2) | *"금융권의 엄격한 보안 컴플라이언스를 충족하는 폐쇄망(On-premise) 시스템 아키텍처 설계 역량"* |
| 핀커스코리아 (76.4) | 주요업무 | *"Cloud 및 On-Premise 환경의 AI 솔루션 배포·구축 및 최적화"* (폐쇄망 단어 없음) |

v1의 "온프레/폐쇄망 8건(strong 3 + adjacent 2 + 관련 3)"에서 "관련 3"은 원문 근거가 없었습니다 → 5건. 퀀텀에이아이의 *"기술 제안서(RFP 대응) 작성 주도"*, *"C-Level 대상 기술 프리젠테이션(PT)"*은 자격요건이 아니라 **주요업무**입니다.

**② 리서치 공백** (유효): air-gap 번들링 구체 절차(Trivy 오프라인 DB, cosign **키 기반** 서명 — keyless는 OIDC=온라인이라 불가, MLflow+MinIO 오프라인 부트스트랩, HF 캐시 사전 적재) · DRA ResourceClaim end-to-end YAML · 한국 클라우드 GPU 가격·가용성

**③ 이 PC — v1 구성 그대로는 위험 → 재설계**

v1의 GPU Operator · DCGM · Cilium(eBPF) · Karpenter 온프레 구성은 **WSL2에서의 동작이 리서치에 없습니다**(관련 언급 0건).

| 재설계 | 내용 |
|---|---|
| 기본 경로 (이 PC) | **Docker Compose 오프라인 번들**: 이미지에 weight 포함 · MLflow(Postgres+MinIO) + DVC · Trivy 오프라인 DB · cosign 키 기반 서명 + SBOM · Langfuse(MIT) + OpenObserve · 서빙은 llama.cpp/vLLM 컨테이너. **네트워크 네임스페이스 차단 상태에서 `exit 0`** 증명 |
| K8s 경로 (선택) | k3s + GPU Operator + Cilium은 네이티브 Linux가 필요할 가능성이 큼 (추론). 클라우드 VM 단기 임대 또는 문서 설계로만 |

**FDE 결합**: 제안서 1부 + C-Level PT 10장 + ROI 계산. 근거는 퀀텀에이아이·핀커스·[주요SI]의 **주요업무**와 FDE 자격요건(OpenAI·Anthropic·복스에이아이)입니다.
**KPI**: 오프라인 설치 `exit 0` · 미서명 이미지 차단 · MLflow alias 롤백 초 단위 · 번들 크기 실측
**비용·기간**: $0 · **2~3주**
**커버**: 애자일소다 · [주요SI업체] · 퀀텀에이아이 · 핀커스코리아

---

## 4. Tier B — 저비용 보강 3개

### B1. `HarnessOps` — AI 코딩 에이전트 팀 도입 사례

**① 시장**: AI 코딩 도구 활용 **자격요건 9건(8개사)** — KRAFTON *"Claude Code, Codex 등 코딩 에이전트 활용 능력"*, Enhans, imweb(비AI 직무·과제 테스트), 더블유매치 ×2(*"AI가 만든 코드를 실서비스에 배포 … PR 링크 제출"*, 라이브 과제), 파인우드리빙(데이터 분석가), 연합인포맥스(⛔신입)·TVING(⛔)·다키클라우드(⛔Go·7년↑). 우대 3건(넥스트증권 *"AI 코딩 에이전트 활용 경험 또는 관심"* 등).
**리더십은 자격요건 0건, 우대 5건**(KRAFTON *"회사 AX 전환 주도 경험"*, Anthropic mentoring, imweb, 더블유매치, 하이텔). v1의 "자격요건 13건 · 리더십 6건(최다 갭)"을 정정합니다. 다키클라우드 *"팀에 정착시키고 … 기술 리더십"*은 주요업무입니다.
**산출물**: 스킬 N개 · 대상 업무 · 사용 인원 · 절감 시간 · 도입 전후 리드타임 + 리뷰·온보딩 문서. 코드가 아니라 문서와 수치.
**비용·기간**: $0 · 상시 (문서화 수일)

### B2. `DemoKit` — FDE 제안서 + 라이브 데모

**① 시장**: FDE 직함 13건(22%), 고객대면 자격요건(엄격) 8건 — OpenAI ×3 · Anthropic · 복스에이아이 FDE · 데이원 · 핀커스 · Mistral(⛔석사). BJAK *"This Role Is Not For: … People who overclaim AI impact without evidence"*(본문, 영어·온라인 평가). 퀀텀에이아이 RFP/PT는 **주요업무**.
**호스팅**: Cloudflare Workers AI 무료 10,000 Neurons/day · Durable Objects WebSocket Hibernation(idle 과금 0).
**산출물**: 30초 데모 영상 + 라이브 URL + ROI 시트 + 제안서 1부 · **비용·기간**: ~$0 · 3~5일

### B3. `StreamGate` — SSE + 백프레셔 ⭐ 관심 항목 (v1 A3에서 강등, **흡수 권고**)

**① 시장 — 약함**: 실시간·스트리밍 자격요건 2건 — 오토메타 *"비동기 워크플로우(SSE/queue) 이해"*, 다키클라우드 *"REST/스트리밍 API"*(⛔Go·7년↑). 우대 3건(Enhans *"Socket / Message 처리 경험"*, 복스에이아이 ×2). v1의 "OpenAI 실시간 direct 2건"은 **원문에 없습니다**(real-time·SSE 단어 없음, latency만 등장).
**권고**: 단독 프로젝트로 두지 말고 부품을 나눠 넣습니다.

| v1 StreamGate 부품 | 가는 곳 |
|---|---|
| SSE · Last-Event-ID · 취소 의미론 · TaskGroup | **A2 MCP-Gate** (MCP Streamable HTTP = SSE + 세션 + 재개) |
| L2 GPU admission 세마포어 · 취소 → `abort()` → 슬롯 회수 대조 실험 | **A1 SharedGPU** (격리 완화책) |
| L1 레이트리밋 · 테넌트별 예산 | **S2 AgentLedger** (거버넌스) |

흡수하면 별도 기간 0. 단독으로 하면 $0 · 1주. **사용자 결정 필요.**

---

## 5. 로드맵 — 재직 중 주 10~15h (2026-10-05 사용자 확정)

**확정 방침**: **S1·S2·A1은 서로 독립적으로 개발**하고, 셋이 모두 완료된 뒤 **연동 단계**에서 연결한다.
순서는 "A1 환경 검증 → A1 서빙 기반 → S1 → S2 → A1 완성"이다. A1을 둘로 나누는 이유는 (1) 이 PC에서 도는 서빙 엔진을 먼저 확정하고 (2) A1의 장시간 측정(밀도·간섭)을 업무시간 외 무인으로 돌리는 동안 S1·S2를 개발하기 위해서다.
사용자가 처음 검토한 "A1 완료 → S2 → S1"은 S1(수요 최대) 완성이 10.5주차로 밀리고, 가장 불확실한 A1이 늦어지면 S1·S2도 함께 밀려서 위 순서로 바꿨다.

| 주차 | 프로젝트 | 산출물 |
|---|---|---|
| **0** (2~3일) | A1 환경 검증 | WSL2 Docker+NVIDIA Toolkit · vLLM/SGLang/llama.cpp sm_120 동작 · 2개 프로세스 동시 기동 · power.draw 샘플링 → **서빙 엔진 확정** |
| **1~2** | A1 서빙 기반 | OpenAI 호환 API로 테넌트 2개 서빙 + 게이트웨이 + 지표 수집 + 측정 하네스. 이후 장시간 벤치는 업무시간 외 무인 실행 |
| **3~5** | 🏆 **S1 K-AgentEval** (독립) | 심판 메타평가 + 한국어 벤치 3종 + 캐스케이드. 로컬 심판은 S1 자체 환경(llama.cpp 등)으로 띄움 |
| **6~7** | 🏆 **S2 AgentLedger** (독립) | 거버넌스 5항목 + 관측 + 토큰 비용. 기존 LangGraph 에이전트를 관측 대상으로 사용 |
| **8~10** | **A1 완성** | 밀도·간섭·귀속 분석 + 보고서 + 회귀 CI |
| **11~12** | **연동 (S1·S2·A1)** | 아래 표 — 1~2주 추정 |
| **13~15** | A2 MCP-Gate | 세션·재개·OAuth·🇰🇷한글 경계·🇰🇷PII 경계 |
| **16~18** | A3 AirgapStack | Compose 오프라인 번들(A1에서 확정된 엔진) + 서명 + 제안서 |
| 상시 | B1 · B2 | 스킬 수치화 · 데모 + ROI |

**총 기간 약 18주(4.5개월)** — 연동 단계 1~2주가 추가됐다 · 총 비용 ~$0 (+선택: MIG 대조군 $10).
연동 단계를 A2 앞에 둔 것은 "S1·S2·A1이 모두 완료되면 연동"이라는 결정에 따른 배치다. A2·A3 뒤로 미룰지는 사용자 확인 사항이다.

### 5-1. 독립 개발을 위한 설계 규칙 (연동 비용을 낮추는 조건)

| 규칙 | 이유 |
|---|---|
| **모델 호출은 OpenAI 호환 API 주소 하나로만** (`base_url` 설정값) | vLLM·SGLang·llama.cpp 모두 OpenAI 호환 API를 제공한다. S1의 로컬 심판과 S2의 관측 대상 에이전트가 주소만 바꾸면 A1의 게이트웨이로 붙는다 |
| **관측은 OpenTelemetry(OTel GenAI semconv)로 통일** | S2가 S1·A1의 추적을 별도 변환 없이 받는다 |
| **테넌트 식별자를 요청 헤더/메타데이터로 전달** | A1의 귀속, S2의 예산·격리 규칙이 같은 키를 쓴다 |
| **비용 단위는 $/1k tokens, 에너지는 J(줄)** | S2 비용 모듈이 A1의 GPU 에너지 값을 그대로 합산한다 |

### 5-2. 연동 단계에서 하는 일

| 연동 | 내용 |
|---|---|
| S1 → A1 | S1의 로컬 심판을 A1의 한 테넌트로 이전. **대량 채점 배치 vs 대화형 요청**의 간섭을 A1 (나) 실험의 실부하로 측정 |
| S2 → A1 | A1의 테넌트별 귀속(다)을 S2 비용 계산에 합산 → GPU 포함 테넌트별 $/1k tokens. S2의 예산·격리 규칙을 A1 게이트웨이에서 집행 |
| S1 → S2 | S1의 채점 호출을 S2가 관측 — 프롬프트 캐싱 히트율·채점 비용 추적 |

### 하나만 고른다면

**S1 K-AgentEval**입니다. 자격요건 8건으로 사용자 대상 영역 중 수요가 가장 크고, 게이트 없는 좌석(복스에이아이 FDE 89.6 · OpenAI · BJAK)에 직접 걸리며, ★★★ 하네스 자산에서 출발하고, 한국어 심판 정렬 데이터라는 명확한 공백이 있습니다.

---

## 6. 기업별 매핑

`●●` = 해당 주제가 **자격요건 또는 우대**에 명시 · `●` = 주요업무·본문에만 있음 · ⛔ = 사용자 게이트
원티드 공고(알프레드·마드라스체크·애자일소다·오토메타 등)는 우대사항 미수집이라 `●`가 실제보다 보수적일 수 있습니다.

| 기업 (매칭) | S1 평가 | S2 거버넌스 | A1 GPU | A2 MCP | A3 Airgap | B1 Harness | B2 FDE |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 알프레드 (95.0) | ● | | | ● | | | |
| KRAFTON (94.8) | ●● | | | | | ●● | |
| 마드라스체크 (94.4) | | ●● (OAuth·권한) | | ● | | | ● |
| 애자일소다 (91.6) | | | | | ● | | |
| 어쎈드 (90.6) | ● | ●● (Obs) | | | | | |
| 복스에이아이 FDE (89.6) | ●● | ●● (Langfuse) | | | | ●● | ●● |
| OpenAI FDE (88.2) | ● | | | | | | ●● |
| 오토메타 (86.5) | ● | ●● (audit·tenant) | | | | | |
| [주요SI업체] (85.7) | | ●● (보안·접근제어) | | | ●● | | ● |
| Enhans (84.5) | | | | ● | | ●● | |
| 퀀텀에이아이 (82.1) | | | | | ●● | | ● |
| OpenAI AAE (80.5) | ●● | ●● | | | | | |
| 복스에이아이 Infra (80.5) | | ●● (Obs) | ●● (vLLM 우대) | | | | |
| 케인앤클루 (79.0) ⛔10년↑ | ●● | ●● | | ●● | | | |
| 넥스트증권 (75.9) ⛔ML 4년↑ | ●● | ●● | ●● | | | ●● | |
| 세종분석연구원 (73.9) ⛔5년↑ | | | ●● | | | | |
| 스페이스에이아이 GPU (73.6) | ● | | ●● | | | | |

---

## 7. 공통 산출물 규격

### 7-1. 베이스라인 측정 프로토콜
반드시 명시: **GPU 모델(RTX 5060 Ti 16GB) · 데스크톱 점유 VRAM · 드라이버/CUDA 버전 · 배치 크기 · 입력/출력 길이 · 반복 횟수 · seed(3개 이상) · 신뢰구간**

### 7-2. 수치 보고 포맷
- 양자화/품질: 유효 bpw · ΔPPL vs F16 · **per-task 정확도** · Correctness Agreement · tok/s · peak VRAM · 캘리브레이션 셋 공개
- 서빙: TTFT(p50/p95/p99) · **ITL과 TPOT 분리** · 처리량 · prefix cache hit · preemption rate
- 통계: `"+0.4pp (95% CI: -0.3 to +1.1, n.s.)"`. <1~2pp 차이는 노이즈

### 7-3. 문서·레포 구성 (2026-10-05 확정 — 착수 전 문서 일체는 `projects/`)

프로젝트별 디렉토리(`projects/A1_SharedGPU/` · `S1_K-AgentEval/` · `S2_AgentLedger/` · `A2_MCP-Gate/` · `A3_AirgapStack/` · `integration/`)에 아래 문서를 둔다. 안내는 `projects/README.md`.

| 구분 | 문서 |
|---|---|
| 공통 | `README` · `REQUIREMENTS`(요구사항 명세, FR/NFR + 수용 기준) · `ARCHITECTURE` · `ADR/` · `BASELINE` · `RESULTS` · `RETROSPECTIVE` |
| A1 | `API_SPEC` · `ENV_CHECK` · `EXPERIMENT_PLAN` · `ATTRIBUTION` · `MIG_COMPARISON`(선택) |
| S2 | `API_SPEC` · `DATA_MODEL` · `GOVERNANCE_POLICY` · `THREAT_MODEL` · `TELEMETRY_SPEC`(SLO·알림 규칙 포함) · `COST_MODEL` |
| S1 | `EVAL_PROTOCOL` · `DATASET_CARD` · `JUDGE_REPORT` · `COST` |
| A2 | `API_SPEC` · `PROTOCOL_COMPLIANCE` · `SECURITY` · `KOREAN_STREAMING` |
| A3 | `SUPPLY_CHAIN` · `PROPOSAL` · `PRESENTATION` · `ROI`(+`ROI_INPUTS.csv`) · 요구사항은 SI 요구사항정의서 형식 |
| 연동 | `INTEGRATION_CONTRACT`(계약 v0) · `INTEGRATION_REPORT` |

**만들지 않는 문서 (사용자 결정 2026-10-05)**: 일정·작업 분해, 위험 관리, 테스트 계획서·결과서, 운영 문서(런북, 설치·운영 매뉴얼).
웹 확인이 필요한 곳은 `⏸ 보류(웹 리서치 필요)`로 표시하고 각 `README.md` 보류 목록에 모았다(웹 리서치는 나중에 일괄 수행).
코드 레포는 문서 디렉토리 아래 `src/ · tests/ · bench/ · .github/workflows/`(회귀 게이트)를 둔다.

### 7-4. 라이선스
EXAONE-4.5-33B는 NC 라이선스(포트폴리오 공개는 가능) · 상업 안전: Qwen3.8-27B/Qwen3.6-27B(Apache-2.0), Phi-4 14B(MIT), K-EXAONE-2.0(Apache-2.0) · Arize Phoenix = Elastic License 2.0 → Opik/Langfuse 권장

### 7-5. 쓰지 말 것
`AutoAWQ` · `AutoGPTQ`(아카이브) · `TensorRT-LLM 0.20+`(현행 1.3.0) · `ragas.metrics.X` 레거시 · `langfuse.trace()`/`.span()` v2 · `karpenter.sh/v1beta1` · `KServe v1beta1 InferenceService` · `Cilium v1.17`(EOL) · `sse_starlette` · `wrk`로 SSE 측정 · `Q2_K`/`IQ2` 양자화 · FlashAttention-3 (sm_120 불가)

---

## 8. 남은 의사결정 (사용자 판단 필요)

| 항목 | 선택지 |
|---|---|
| **B3 StreamGate** | 부품을 A2·A1·S2로 흡수(권고) vs 단독 1주 |
| **A1 선택 범위** | 진짜 MIG 대조군($10) 포함 여부 · green context 제외(권고) · Docker Compose(권고) vs K8s |
| **서빙 경험 등급** | AIRGAP 로컬 LLM 호스팅에서 쓴 엔진(Ollama/vLLM/llama.cpp 등)·동시 사용자 규모 — 현재 ★로 보수 산정 |
| ~~S1·S2 통합 여부~~ | **2026-10-05 결정**: S1·S2·A1은 독립 개발, 모두 완료 후 연동 (§5) |
| **연동 단계 위치** | S1·S2·A1 완료 직후(현재 배치, 11~12주) vs A2·A3까지 끝난 뒤 |
| **영어** | 글로벌 5건(OpenAI·Anthropic·Mistral·BJAK — 연봉 최상단) 추구 여부 |
| **도메인 특정** | 금융 / 제조 / 공공 중 하나 — 금융이 JD 수요 1위(넥스트증권·퀀텀에이아이·현대카드). S1·S2의 평가 코퍼스를 그 도메인으로 |
| **Go 학습** | 모레·다키클라우드(연봉상위 2~5%) 진입 경로. A1과 결합하면 모레 Performance Gateway 직무에 근접 |
| **한국쓰리엠 노이즈 승격** | 승격 시 유효 JD 59 → 58 |

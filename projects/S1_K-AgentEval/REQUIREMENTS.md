# 요구사항 명세서

| 항목 | 내용 |
|---|---|
| 문서명 | REQUIREMENTS (요구사항 명세) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `ARCHITECTURE.md`, `EVAL_PROTOCOL.md`, `DATASET_CARD.md`, `COST.md`, `../../PORTFOLIO_PROJECTS.md` §2 S1, `../integration/INTEGRATION_CONTRACT.md` |

표기: **(추론)** = 근거에서 논리적으로 도출, **(리서치 없음)** = 저장소 리서치에 근거 없음, `⏸ 보류` = 웹 리서치가 필요해 착수 시 확인.

---

## 1. 목적

1. 에이전트·LLM 출력을 채점하는 **LLM 심판의 신뢰도를 먼저 측정**하고, 신뢰할 수 있는 조건에서만 그 점수를 쓰는 한국어 평가 하네스를 만든다.
2. 채용공고가 자격요건으로 요구하는 "LLM 출력 품질을 정량적으로 평가하는 체계를 직접 구축한 경험"을 재현 가능한 코드·수치로 증명한다.
3. 한국어 LLM-as-judge 정렬 데이터라는 공개 공백을 메우는 결과물(측정값·코드)을 남긴다.

## 2. 배경과 근거

### 2-1. 시장 수요 (원문 섹션 대조, 유효 공고 59건, 2026-10-05)

평가 주제: **자격요건 8 / 우대 3 / 주요업무 6** (`job_market_analysis/CORRECTIONS_2026-10-03.md` §0, `INVESTIGATION_2026-10-05.md` §6).

### 2-2. 리서치 공백

| 공백 | 근거 |
|---|---|
| 한국어 LLM-as-judge 정렬 데이터 0건 | `P3_evaluation/research_llm_as_judge.json`(PS)에 한국어 관련 서술 없음. M-Prometheus는 다국어이나 한국어 구체 수치 없음 |
| Ko-IFEval·한국어 추론 스위트는 "개발 중"으로만 언급 | `P3_evaluation/research_lm_eval_harness.json`(PS): *"Ko-IFEval: Korean instruction-following evaluation; emerging in 2025–2026"*, *"Korean specific reasoning suites: Under active development…"* |
| Correctness Agreement 공개 구현 레퍼런스 없음 | `P1_quantization/research_quantization_metrics.json`(PS): arXiv 2607.08734 *"proposing 'Correctness Agreement' metric … quantization causes decision-level changes even when aggregate perplexity/accuracy are preserved"* |

> ⏸ 보류(웹 리서치 필요): 위 공백이 2026-09 이후에도 유효한지 (README H-11, H-12).

## 3. 이해관계자 — 채용 타깃

`⛔` = 사용자에게 걸리는 게이트. 매칭은 2026-10-05 값.

| 기업 (매칭) | 섹션 | 원문 | 게이트 |
|---|---|---|---|
| 복스에이아이 FDE (89.6) | **자격요건** | *"LLM 프롬프팅과 출력 평가에 대한 본인만의 노하우가 있으신 분"* | 없음 (전 연차, 코테 없음) |
| OpenAI Applied AI Engineer (80.5) | **자격요건** | *"evaluate AI systems systematically using representative data, graders, production signals, and human judgment"* / 주요업무 *"evaluation harnesses"* | 영어 업무 |
| BJAK Applied AI Engineer (83.7) | **자격요건** | *"Understands evaluation, accuracy, latency, cost, privacy and failure modes"* | 영어, 온라인 평가 전형 |
| 넥스트증권 ML엔지니어 (75.9) | **자격요건(필수)** | *"LLM 산출물의 품질을 정량적으로 평가하는 체계를 직접 구축해본 경험"* | ⛔ ML 엔지니어 경력 4년↑ |
| 케인앤클루 (79.0) | **자격요건 5)** | *"LLM 출력 품질을 평가해 본 경험 (평가 지표·테스트 셋을 직접 설계…)"* / 주요업무 *"평가 하네스 구축: 골든 테스트 셋 설계, LLM-as-a-judge, 회귀 테스트"* | ⛔ 경력 10년↑ |
| KRAFTON (94.8) | 우대 / 주요업무 | 우대 *"Agent Benchmark 공략 혹은 구축 경험"* / 주요업무 *"Agent의 성능과 한계를 체계적으로 측정하기 위한 Benchmark를 설계·구축"* | 전형에 코테 포함 가능성 (JD에 미기재) |
| 알프레드 (95.0) | 주요업무 | *"에이전트 응답 품질과 신뢰성을 정량적으로 평가(Evaluation)하는 체계 구축"* | 원티드 공고 — 우대 미수집 |
| 오토메타 (86.5) | 주요업무 | *"unit / integration / golden trace / e2e 테스트 작성"* | 원티드 공고 — 우대 미수집 |
| 스페이스에이아이 Benchmark (80.1) | 우대 | *"ML benchmark · evaluation framework · leaderboard"* | 없음 |
| 하이텔레서비스 (81.1) | 우대 / 주요업무 | *"LLM Evaluation 체계 구축"* | 기획 직무, 경력 5년↑ |

사용자 등급: 제공 목록에는 평가 항목이 없고, `job_market_analysis/scripts/02_profile.py`가 "자체 하네스 ★★★"에서 **★★로 추론**했다.

## 4. 범위

### 4-1. 범위 안

- 심판 메타평가: position bias(위치 편향), 반복 안정성, 사람 판정과의 일치도
- 채점 방식: 절대 점수(1~5점 Likert), 쌍대 비교(pairwise), logprob 가중 점수
- 소형 심판 패널(PoLL)과 티어드 캐스케이드(로컬 1차 → 프런티어 승급)
- 한국어 벤치 3종 이상을 lm-eval 커스텀 태스크로 등록
- 통계 유의성 보고(3 seed, bootstrap 95% CI, paired McNemar)
- 관측 데이터 내보내기(OpenTelemetry) — 연동 단계에서 S2가 수신

### 4-2. 범위 밖 (비범위)

| 항목 | 이유 |
|---|---|
| 평가 플랫폼(UI·DB·스케줄러) 자작 | DeepEval + Langfuse/Opik + lm-eval 조합으로 충분 (`ADR/ADR-0001`) |
| 심판 모델 파인튜닝 | 범위 밖. 기존 오픈 심판 모델 사용 |
| 프로덕션 메트릭 5개 초과 | 리서치 권고: RAGAS·DeepEval 모두 3~5개 (`PORTFOLIO_PROJECTS.md` v1·v2 S1) |
| A1 공유 GPU 위 실행, S2 관측 연동 | **연동 단계에서만** (`../../PORTFOLIO_PROJECTS.md` §5-2) |
| 원본 데이터셋의 가공본 재배포 | 라이선스 제약 (`ADR/ADR-0006`) |

## 5. 요구사항

### 5-1. 기능 요구사항 (FR)

| ID | 요구사항 | 수용 기준 (AC) |
|---|---|---|
| FR-01 | 평가 대상 모델·심판 모델을 모두 OpenAI 호환 API로 호출한다. 각 모델은 `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` 3개 값으로 설정한다 (심판 여러 개 = 설정 쌍 여러 개) | 코드 수정 없이 설정 파일만 바꿔 로컬 llama.cpp ↔ 상용 API ↔ (연동 후) A1 게이트웨이로 전환된다 |
| FR-02 | 절대 점수(1~5 Likert) 채점: 루브릭과 `evaluation_steps`(채점 전 수행할 단계)를 명시한 프롬프트로 채점한다 | 루브릭·단계가 버전 관리되고 결과에 루브릭 버전이 기록된다 |
| FR-03 | 쌍대 비교 채점 + **swap-and-vote**: 같은 두 답을 순서를 바꿔 두 번 채점하고, 결과가 다르면 "불일치"로 표시한다 | 모든 쌍대 판정에 원순서·역순서 결과와 일치 여부가 저장된다 |
| FR-04 | position consistency(위치 일관성)·repetition stability(반복 안정성)·preference fairness(선호 공정성)를 계산한다 (Shi et al. 2024 정의) | `JUDGE_REPORT.md` §3 표가 심판별로 채워진다 |
| FR-05 | 사람 판정 대비 일치도: Cohen's κ(2명/2자 비교), Krippendorff's α(다수 평가자·결측 허용)를 계산한다 | **AC: 주 심판의 κ ≥ 0.6** (KPI). 미달 시 원인 분석을 `JUDGE_REPORT.md`에 기록 |
| FR-06 | logprob 가중 점수: `top_logprobs=5`로 '1'~'5' 토큰 확률을 받아 가중합으로 점수를 낸다. logprobs를 못 주는 심판은 정수 점수로 대체하고 표시한다 | 같은 입력 반복 시 가중 점수의 분산이 정수 점수보다 작은지 측정·보고 |
| FR-07 | 한국어 벤치 **3종 이상**을 lm-eval 커스텀 태스크로 등록한다 (후보: KMMLU-Pro, KoBEST, KoBALT) | **AC: 3종 등록 + 실행 로그 + 점수 산출** (KPI) |
| FR-08 | PoLL 소형 심판 패널: 서로 다른 소형 심판 3개 이상의 다수결/평균으로 판정한다 | 단일 대형 심판 대비 κ·비용을 같은 표에 보고 |
| FR-09 | 티어드 캐스케이드: 로컬 소형 심판이 1차 채점하고, 점수가 판정 경계 ±0.2 안이면 프런티어 API 심판으로 승급한다 | **AC: 프런티어 단독 대비 비용 절감률 측정·보고. 목표 70~85%** (KPI, 리서치 수치) + 승급률·κ 변화 동시 보고 |
| FR-10 | 통계 유의성: 비교마다 3 seed + bootstrap 95% CI, 정답/오답 이진 비교는 paired McNemar | 모든 비교 결과가 `"+0.4pp (95% CI: -0.3 to +1.1, n.s.)"` 형식으로 보고된다 |
| FR-11 | Correctness Agreement: 두 모델(예: 원본 vs 양자화 심판)이 항목별로 같은 답을 고르는 비율을 계산한다 | 정확도가 같아도 항목 단위 일치율을 별도 보고 |
| FR-12 | 모든 실행의 입력·출력·채점 근거·설정을 저장하고(재현용), OpenTelemetry로 추적을 내보낸다 | 실행 ID 하나로 원본 입력부터 최종 점수까지 역추적 가능 |
| FR-13 | 모든 모델 요청에 `X-Tenant-ID: tenant-eval`, `X-Request-ID`를 붙인다 | 연동 단계 전에도 헤더가 전송된다 (서버가 무시해도 무방) |

### 5-2. 비기능 요구사항 (NFR)

| ID | 요구사항 | 수용 기준 |
|---|---|---|
| NFR-01 | 로컬 실행 VRAM ≤ 실가용 ~13GB (RTX 5060 Ti 16GB, 데스크톱 상시 ~2.8GB 점유) | 로컬 심판·평가 대상 모델 동시 기동 시 peak VRAM 실측값 ≤ 13GB |
| NFR-02 | 재현성: seed·모델 ID·양자화 형식·루브릭 버전·데이터 버전을 결과에 기록 | `BASELINE.md` §2 항목이 모든 결과 파일에 포함 |
| NFR-03 | 비용 상한: API 심판 비용을 실행 전에 추정하고 상한 초과 시 중단 | 예산 상한은 사용자 결정(D-03) |
| NFR-04 | 라이선스 준수: 데이터셋 라이선스를 `DATASET_CARD.md`에 기록하고, ND(파생물 금지) 데이터의 가공본을 공개하지 않음 | 공개 레포에 KMMLU 가공본 0건 |
| NFR-05 | 연동 계약 v0 준수: OpenAI 호환 API, `X-Tenant-ID`, OTLP(4317/4318), 비용 단위 `usd_per_1k_tokens`, 시간 ms, 메모리 MiB | `../integration/INTEGRATION_CONTRACT.md` 체크리스트 통과 |
| NFR-06 | 실행 환경: Python 3.12, WSL2 Ubuntu 24.04, Docker Compose | 새 환경에서 README 절차로 재현 |
| NFR-07 | 선택적 API 서비스로 노출할 경우 포트 8200, Prometheus `/metrics` 제공 | 서비스화는 선택 |

### 5-3. KPI ↔ 요구사항 추적

| KPI (`PORTFOLIO_PROJECTS.md`) | 요구사항 |
|---|---|
| 심판-인간 일치 κ 0.6+ | FR-05 |
| position consistency 측정값 보고 | FR-03, FR-04 |
| 캐스케이드 비용 절감 70~85% | FR-09 |
| 한국어 벤치 3종 lm-eval 커스텀 태스크 등록 | FR-07 |

## 6. 제약

| 제약 | 내용 |
|---|---|
| 장비 | RTX 5060 Ti 16GB(sm_120), 실가용 ~13GB, WSL2. vLLM의 sm_120 동작은 리서치로 미확인 → 로컬 심판은 llama.cpp 경로 (`INVESTIGATION_2026-10-05.md` §4-1) |
| 시간 | 재직 중 주 10~15시간. 기간 3주 (`PORTFOLIO_PROJECTS.md` §5 3~5주차) |
| 리서치 | 새 웹 리서치 금지 방침 — 확인 필요 항목은 보류로 남긴다 |
| 라이선스 | KMMLU cc-by-nd-4.0 (`P3_evaluation/research_lm_eval_harness.json`, PS) |
| 도메인 | 미정 (D-02). 금융으로 특정하면 넥스트증권·현대카드·퀀텀에이아이 쪽 서사가 강해진다 (추론) |

## 7. 가정

1. 상용 API 심판 1종 이상을 소액 예산으로 쓸 수 있다.
2. 사람 판정 데이터를 최소 규모라도 만들 수 있다 (수집 방법은 D-01).
3. 로컬 심판 후보의 양자화 배포본이 존재한다 (⏸ 보류 H-03).
4. S2·A1이 없어도 S1 단독으로 모든 FR을 만족할 수 있다 — 연동은 추가 기능이다.

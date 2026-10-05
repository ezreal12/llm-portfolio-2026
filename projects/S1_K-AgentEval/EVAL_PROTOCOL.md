# 평가 프로토콜

| 항목 | 내용 |
|---|---|
| 문서명 | EVAL_PROTOCOL (심판 메타평가·통계 방법) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` FR-02~FR-11, `DATASET_CARD.md`, `JUDGE_REPORT.md`, `BASELINE.md` |

이 문서는 "무엇을 어떤 방법으로 재고, 어떻게 보고하는가"를 고정한다. 결과 수치는 `JUDGE_REPORT.md`·`RESULTS.md`에 적는다.

---

## 1. 근거 리서치

| 내용 | 출처 (신뢰 등급) |
|---|---|
| position bias 정의·지표(repetition stability, position consistency, preference fairness), swap-and-vote, 품질 격차가 편향 크기를 좌우 | Shi et al. 2024 arXiv:2406.07791 — `P3_evaluation/research_llm_as_judge.json` (PS. 논문 기반 내용은 파일의 `still_valid`에 명시) |
| Shi et al. 규모: *"150,000+ evaluation instances across 15 LLM judges on MTBench and DevBench with 22 tasks and ~40 candidate models"* | 같은 파일 |
| PoLL: 소형 다양 심판 패널이 단일 대형 심판보다 우수, 7x 저비용 (Verga et al. 2024 arXiv:2404.18796) | 같은 파일 |
| logprob 가중: *"use the token probabilities of '1','2','3','4','5' (top_logprobs=5) and take weighted summation instead of regenerating the integer. Eliminates integer-bias and is cheaper."* | 같은 파일 |
| `evaluation_steps`: *"explicit ordered steps the judge must execute before scoring. Reduces variance across runs by ~30% (per DeepEval production data)"* | 같은 파일 |
| Auto-J: *"54.96% pairwise agreement with humans … 83.41% consistency under swap"* | 같은 파일 |
| κ·α 사용: *"For chat / instruction-following, compute inter-rater agreement if using LLM judges (Cohen's κ, Krippendorff's α)"* | `P3_evaluation/research_lm_eval_harness.json` (PS) |
| 유의성: *"For multi-choice accuracy differences, McNemar's test or paired bootstrap on the per-document correct/incorrect labels is appropriate"* | 같은 파일 |
| Correctness Agreement (arXiv 2607.08734) | `P1_quantization/research_quantization_metrics.json` (PS) |
| 컨텍스트 관련성만으로는 사실 오류 컨텍스트를 못 거른다 — AIMultiple 독립 벤치(1,460 질문 / 14,600+ 채점): TruLens NDCG@5 0.932(1위)이나 Top-1 strict 0.253(최하위) | `P3_evaluation/research_trulens.json` (PS. 외부 연구의 당시 설정 인용) |

## 2. 평가 단위와 데이터

### 2-1. 평가 항목 유형

| 유형 | 내용 | 용도 |
|---|---|---|
| T1 절대 점수 항목 | (질문, 답변, [참조 답]) | Likert 채점, 사람 점수와 비교 |
| T2 쌍대 항목 | (질문, 답변 A, 답변 B) | pairwise + swap, 사람 선호와 비교 |
| T3 객관식 벤치 항목 | (문항, 보기, 정답) | lm-eval 태스크, McNemar·Correctness Agreement |

### 2-2. 품질 격차 층화

Shi et al.에 따르면 품질 격차가 position bias의 가장 강한 조절 변수다. 따라서 T2 항목을 **사람 판정 기준 품질 격차(큼/중간/작음)** 로 나눠 층별로 보고한다.

### 2-3. 사람 판정

- 최소 요건: T1·T2 각각 일정 수 이상 항목에 **2명 이상** 독립 판정 (Krippendorff's α 계산 가능 조건).
- 판정자 간 일치도(사람 vs 사람)를 먼저 계산해 **상한선**으로 쓴다. 심판-사람 일치가 사람-사람 일치보다 높게 나오면 해석에 주의한다 (추론).
- 사용자 결정 대기(D-01): 판정자 인원·항목 수·도메인. 결정 전 기본안: 판정자 2명, T1 100건 + T2 100건 (추론 — 근거 수치 없음, 결정 시 교체).

## 3. 심판 구성

| 역할 | 후보 | 비고 |
|---|---|---|
| 로컬 소형 심판 | Prometheus 2 7B(Apache-2.0) 양자화본, M-Prometheus 3B/7B, JudgeLRM 3B | `P3_evaluation/research_llm_as_judge.json`(PS): *"Prometheus 2 (7B / 8x7B, Apache-2.0, 16GB GPU), M-Prometheus (3B/7B/14B) … JudgeLRM (3B~14B)"* — 실가용 ~13GB이므로 7B는 양자화 필수 (`ADR/ADR-0003`) |
| 환각 판정 보조 | HHEM-2.1 (T5급 분류기, CPU 가능) | 같은 파일 |
| 프런티어 API 심판 | 상용 API 1종 이상 | ⏸ 보류(웹 리서치 필요): 현재 모델 ID·단가 (README H-01) |
| PoLL 패널 | 서로 다른 계열의 소형 심판 3개 이상 | FR-08 |

> ⏸ 보류(웹 리서치 필요): M-Prometheus의 한국어 지원 수준 (README H-04). 결과가 나쁘면 한국어 강한 오픈 모델(예: EXAONE 계열 — 라이선스 확인 필요)을 심판 후보로 추가한다 (추론).

## 4. 채점 방법

### 4-1. Likert (FR-02, FR-06)

- 5점 척도, 수준별 행동 기준이 겹치지 않는 루브릭 (리서치의 루브릭 설계 원칙: disjoint levels, behaviorally anchored, 5점 Likert — `research_llm_as_judge.json`).
- `evaluation_steps`를 프롬프트에 명시.
- logprob 가중 점수 = Σ_{k=1..5} k · p(k) / Σ p(k). `top_logprobs=5`에서 '1'~'5' 토큰이 빠지면 해당 확률을 0으로 두고 기록한다.
- logprobs 미지원 심판: 정수 점수를 쓰고 `score_mode=integer`로 표시.

> ⏸ 보류(웹 리서치 필요): llama.cpp 서버와 사용할 상용 API의 OpenAI 호환 `logprobs`/`top_logprobs` 지원 여부 (README H-02).

### 4-2. Pairwise + swap-and-vote (FR-03)

| 원순서 판정 | 역순서 판정 | 최종 |
|---|---|---|
| A 우세 | A 우세(역순서에서 위치만 바뀐 A) | A 우세 |
| B 우세 | B 우세 | B 우세 |
| 서로 다름 | | **불일치** → 동점 처리 또는 패널/승급 (설정값) |

### 4-3. PoLL (FR-08)

패널 판정 = Likert는 평균(또는 중앙값), pairwise는 다수결. 단일 대형 심판과 같은 항목에서 κ·비용을 비교한다.

## 5. 캐스케이드 (FR-09)

- 판정 경계 `b`: 이진 판정(pass/fail)일 때 Likert 기준 점수(예: 3.5). 경계 값은 사람 판정으로 정한다.
- 규칙: `|s_local − b| ≤ 0.2`이면 승급, 아니면 로컬 판정 확정.
- 보고: 승급률, 최종 κ(캐스케이드 vs 프런티어 단독), 비용(캐스케이드 vs 프런티어 단독), 절감률.
- 목표: 리서치의 비용 절감률 70~85% (`research_llm_as_judge.json`(PS) — `_staleness`: *"캐스케이드 구조와 비용 절감률(70-85%, PoLL 7x)은 유효하지만 모델 ID와 $ 단가는 재조사 필요"*). 이 수치는 **목표**이며 측정값이 아니다.

## 6. 측정 지표

| 지표 | 정의 | 요구사항 |
|---|---|---|
| position consistency | swap 두 판정이 같은 답을 고른 비율 | FR-04 |
| repetition stability | 같은 입력 반복 실행 시 판정 일치 비율 | FR-04 |
| preference fairness | 원순서에서 첫 위치 답을 고른 비율과 0.5의 차이 (추론: Shi et al. 지표의 단순화 — 착수 시 원 정의로 교체) | FR-04 |
| Cohen's κ | 두 판정자(심판 vs 사람 1명 또는 합의 라벨) 간 우연 보정 일치도 | FR-05 |
| Krippendorff's α | 다수 판정자·결측 허용 일치도 | FR-05 |
| logprob 분산 감소 | 반복 실행에서 가중 점수 분산 / 정수 점수 분산 | FR-06 |
| Correctness Agreement | 두 모델이 항목별로 같은 답을 고른 비율 | FR-11 |
| 승급률·비용·지연 | 캐스케이드 경로별 | FR-09 |

> ⏸ 보류(웹 리서치 필요): Correctness Agreement의 원 논문 정의(동점 처리 등)와 그 이후 공개 구현 여부 (README H-12).

## 7. 통계 (FR-10)

| 상황 | 방법 |
|---|---|
| 두 설정의 점수 차이 | 3 seed × 항목 단위 paired bootstrap(재표본 10,000회 — 추론: 리서치의 회귀 CI 기본값 10k bootstrap을 준용) 95% CI |
| 두 모델의 정답/오답 비교 | paired McNemar |
| 여러 비교 동시 수행 | 다중 비교 보정 (리서치: *"Account for multiple comparisons"*) — 방법은 Holm으로 고정 (추론) |
| 차이 해석 | <1~2pp 차이는 노이즈로 취급 (`PORTFOLIO_PROJECTS.md` §7-2) |

보고 형식 (모든 비교에 동일):

```
"+0.4pp (95% CI: -0.3 to +1.1, n.s.)"
```

## 8. 금지 사항

- 사람 판정 없이 심판 점수만으로 "정확하다"고 보고하지 않는다.
- 컨텍스트 관련성 지표를 충실도 지표 없이 단독 보고하지 않는다 (§1 AIMultiple 결과).
- 측정하지 않은 수치를 KPI 달성으로 쓰지 않는다. 목표치와 측정치를 항상 분리 표기한다.

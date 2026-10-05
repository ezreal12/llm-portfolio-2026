# ADR-0001 — 평가 플랫폼을 자작하지 않고 조립한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0001 |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 제안됨(Proposed) |
| 관련 문서 | `../ARCHITECTURE.md` §3, `../REQUIREMENTS.md` §4-2 |

## 맥락

평가 하네스는 데이터 로드·모델 호출·채점·집계·추적·대시보드가 필요하다. 전부 직접 만들면 3주 안에 심판 메타평가(이 프로젝트의 차별점)에 쓸 시간이 남지 않는다.

## 결정

다음을 조립한다.

| 역할 | 도구 | 근거 (등급) |
|---|---|---|
| LLM-as-judge 채점(G-Eval, `evaluation_steps`, pytest 통합) | DeepEval | `P3_evaluation/research_v2_confident_deepeval.json` (C): 최신 4.2.6(2026-09-24), *"Native pytest integration for CI/CD"*, G-Eval *"10M+ G-Eval runs/day"* |
| 객관식 한국어 벤치 | EleutherAI lm-eval | `P3_evaluation/research_lm_eval_harness.json` (PS): KMMLU *"Integrated into EleutherAI's LM Evaluation Harness"* |
| 추적·실험 기록 | Langfuse 또는 Opik (`ADR-0002`) | |
| 통계 | scipy / statsmodels | `research_lm_eval_harness.json` (PS) |

직접 만드는 것: 심판 메타평가 지표(swap·κ·α·Correctness Agreement), 캐스케이드 라우터, 보고서 생성기 — 이 프로젝트의 기여 부분.

## 대안

| 대안 | 기각 이유 |
|---|---|
| 평가 플랫폼 처음부터 자작 | 바퀴 재발명. 포트폴리오 v1·v2 모두 "평가 플랫폼 자작은 감점"으로 기각 (`PORTFOLIO_PROJECTS.md` §1) |
| Inspect AI 단독 | 후보로 유지. panel-of-graders·`cascade()` scorer가 있어 PoLL·캐스케이드의 기성 구현체가 될 수 있음 (`P3_evaluation/research_v2_inspect_ai.json`, C). 착수 시 DeepEval과 비교 |

## 결과

- 장점: 3주 안에 메타평가에 집중.
- 단점: 도구 버전 변화에 영향을 받음.

> ⏸ 보류(웹 리서치 필요): 착수 시점 DeepEval·lm-eval·Inspect AI 최신 버전과 API 변경 (README H-07, H-08).

# ADR-0004 — RAGAS는 `ragas.metrics.collections` API만 쓴다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0004 |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 제안됨 |
| 관련 문서 | `../ARCHITECTURE.md` §3 |

## 맥락

RAG 충실도·컨텍스트 지표가 필요할 때 RAGAS를 선택적으로 쓴다. 리서치: *"Legacy ragas.metrics API is deprecated and will be REMOVED in v1.0 — users must migrate to ragas.metrics.collections API"*, *"Removed: aspect_critic, simple_criteria, AnswerSimilarity (replaced by SemanticSimilarity)"* (`P3_evaluation/research_ragas.json`, PS — 해당 항목은 파일의 교정 블록에서 유효로 기재).

## 결정

- `ragas.metrics.collections.*` 경로만 사용한다 (예: ContextPrecision / ContextRecall / ContextRelevance).
- 컨텍스트 관련성 지표는 충실도 지표와 **쌍으로만** 보고한다 (`EVAL_PROTOCOL.md` §8).
- 프로덕션 메트릭은 3~5개 이하로 제한한다.

## 결과

- 레거시 API 사용은 "최신 아님" 신호이므로 피한다 (`PORTFOLIO_PROJECTS.md` §7-5).

> ⏸ 보류(웹 리서치 필요): 착수 시점 RAGAS 버전과 collections 경로의 메트릭 이름 (README H-08).

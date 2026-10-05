# S1. K-AgentEval — 한국어 에이전트 평가 하네스

| 항목 | 내용 |
|---|---|
| 문서명 | README (프로젝트 개요·문서 색인) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 개발 착수 전 |
| 관련 문서 | `../../PORTFOLIO_PROJECTS.md` §2 S1 · §5 · §7, `../../PORTFOLIO_PROJECTS_EXPLAINED.md`, `../../INVESTIGATION_2026-10-05.md`, `../integration/` |

> **한 줄**: 에이전트 출력을 채점하는 LLM 심판(judge)을, 먼저 평가해서 그 신뢰도를 숫자로 증명하는 한국어 평가 하네스.

용어
- **LLM-as-judge(LLM 심판)**: 다른 모델의 답변을 LLM이 채점하게 하는 방식.
- **하네스(harness)**: 평가 데이터 로드 → 모델 호출 → 채점 → 집계 → 보고를 한 번에 실행하는 코드 묶음.
- **메타평가(meta-evaluation)**: 채점자 자체가 얼마나 정확·일관적인지를 평가하는 것.

---

## 1. 왜 이 프로젝트인가 (요약)

| 기준 | 근거 |
|---|---|
| ① 시장 수요 | 유효 공고 59건 중 평가를 **자격요건 8 / 우대 3 / 주요업무 6**에 적음 — 사용자 대상 영역 중 자격요건 최다 (`job_market_analysis/CORRECTIONS_2026-10-03.md` §0). 게이트 없는 좌석: 복스에이아이 FDE(매칭 89.6)·OpenAI·BJAK |
| ② 리서치 공백 | 한국어 LLM-as-judge 정렬(사람 판정과의 일치) 공개 데이터 0건, Correctness Agreement 공개 구현 0건 |
| ③ 이 PC 실행 가능성 | 가능. 로컬 심판은 양자화 7B 또는 3B (RTX 5060 Ti 16GB, 실가용 ~13GB) |
| ④ 기존 자산 | 자체 하네스 구축·배포(★★★)의 확장 |

상세는 `REQUIREMENTS.md` §2.

## 2. 개발 방식 — 독립 개발 후 연동 (2026-10-05 사용자 결정)

- S1은 S2 AgentLedger·A1 SharedGPU와 **독립적으로 개발**한다. 개발 중 로컬 심판은 **S1 자체 환경(llama.cpp 등)** 에서 띄운다.
- S1의 로컬 심판을 A1 공유 GPU의 한 테넌트로 옮기는 일, S2가 S1의 채점 호출을 관측하는 일은 **세 프로젝트가 모두 완료된 뒤 연동 단계에서만** 한다 (`../../PORTFOLIO_PROJECTS.md` §5-2).
- 그래서 처음부터 연동 계약 v0(`../integration/INTEGRATION_CONTRACT.md`)을 지킨다: 모델 호출은 OpenAI 호환 API(`LLM_BASE_URL`) 하나로, 요청에 `X-Tenant-ID: tenant-eval`, 관측은 OpenTelemetry(OTLP).

## 3. 문서 색인

| 문서 | 내용 | 작성 시점 |
|---|---|---|
| `REQUIREMENTS.md` | 목적·범위·이해관계자(채용 타깃)·FR/NFR·수용 기준·제약·가정 | 개발 전 |
| `ARCHITECTURE.md` | 구성도·구성요소·데이터 흐름·연동 지점 | 개발 전 |
| `EVAL_PROTOCOL.md` | 심판 메타평가 방법·통계 방법·보고 형식 | 개발 전 |
| `DATASET_CARD.md` | 사용할 한국어 벤치·사람 판정 데이터의 출처·라이선스·제약 | 개발 전 (일부 보류) |
| `COST.md` | 심판 비용 구조·캐스케이드 비용 산식 | 개발 전 (단가 보류) |
| `BASELINE.md` | 측정 조건 고정 규칙 + 기준값 기록 양식 | 조건은 개발 전, 값은 측정 후 |
| `JUDGE_REPORT.md` | 심판 메타평가 결과 (양식) | 측정 후 |
| `RESULTS.md` | 최종 결과·KPI 달성 여부 (양식) | 완료 후 |
| `RETROSPECTIVE.md` | 회고 (양식) | 완료 후 |
| `ADR/` | 설계 결정 기록 6건 | 개발 전 |

## 4. ADR 목록

| ADR | 결정 |
|---|---|
| ADR-0001 | 평가 플랫폼을 자작하지 않고 DeepEval + lm-eval + 관측 도구를 조립한다 |
| ADR-0002 | 관측·실험 기록 도구로 Langfuse(MIT) 또는 Opik(Apache-2.0)을 쓰고 Arize Phoenix(ELv2)는 쓰지 않는다 |
| ADR-0003 | 로컬 심판은 양자화 7B(Q4/AWQ) 또는 M-Prometheus 3B를 llama.cpp로 띄운다 |
| ADR-0004 | RAGAS는 `ragas.metrics.collections` API만 쓴다 |
| ADR-0005 | 모든 모델 호출을 OpenAI 호환 API + `LLM_BASE_URL`로 추상화한다 (독립 개발·후속 연동) |
| ADR-0006 | KMMLU(cc-by-nd-4.0)는 가공본을 공개하지 않고 원본 참조·점수만 공개한다 |

## 5. 보류 목록 (웹 리서치 필요)

저장소 리서치로 확정할 수 없어 착수 시 확인할 항목이다. 각 문서 본문의 `⏸ 보류` 표시와 1:1 대응한다.

| # | 항목 | 위치 |
|---|---|---|
| H-01 | 상용 API 심판 모델의 현재 모델 ID·단가 (리서치의 `gemini-2.5-flash-lite` $0.02~0.08/1k judgments 등은 `_staleness`가 "구세대, 재조사 필요"로 표시) | `COST.md` §3, `ARCHITECTURE.md` §3 |
| H-02 | `top_logprobs`를 지원하는 API 심판·로컬 서버 확인 (llama.cpp 서버의 OpenAI 호환 logprobs 지원 여부 포함) | `EVAL_PROTOCOL.md` §4 |
| H-03 | Prometheus 2 7B / M-Prometheus 3B·7B의 양자화(GGUF/AWQ) 배포본 존재와 실제 VRAM | `ADR/ADR-0003`, `BASELINE.md` |
| H-04 | M-Prometheus의 한국어 지원 수준 (리서치: 다국어, 한국어 구체 수치 없음) | `EVAL_PROTOCOL.md` §3 |
| H-05 | KoBEST 라이선스·배포 상태 | `DATASET_CARD.md` |
| H-06 | KMMLU-Pro·Ko-LongRAG·KoMT-Bench·Ko-LongBench·KoBALT의 라이선스와 공개 범위 | `DATASET_CARD.md` |
| H-07 | lm-eval의 현재 버전·플러그인 시스템(리서치: 2026/09 플러그인 시스템) 과 KMMLU·KoBEST 기본 태스크 이름 | `ARCHITECTURE.md` §3, `REQUIREMENTS.md` FR-07 |
| H-08 | DeepEval·Langfuse·Opik·RAGAS의 착수 시점 최신 버전 (리서치 기준: DeepEval 4.2.6, Langfuse v4.47.0 / Python SDK 4.15.6, RAGAS v0.4.x) | `ARCHITECTURE.md` §3, `ADR/` |
| H-09 | OpenTelemetry GenAI semantic conventions의 현재 정확한 속성명 | `ARCHITECTURE.md` §5 |
| H-10 | Ko-IFEval 공개 여부 (리서치: "emerging in 2025–2026") | `DATASET_CARD.md` |
| H-11 | 한국어 LLM-as-judge 정렬 데이터가 2026-09 이후 새로 공개됐는지 (공백 주장의 유효성 재확인) | `REQUIREMENTS.md` §2 |
| H-12 | Correctness Agreement(arXiv 2607.08734) 공개 구현이 그 이후 나왔는지 | `EVAL_PROTOCOL.md` §6 |

## 6. 사용자 결정 대기 (S1 관련)

| # | 항목 | 위치 |
|---|---|---|
| D-01 | 사람 판정(human label) 수집 방법: 누가, 몇 건, 몇 명이 라벨링하는가 | `EVAL_PROTOCOL.md` §2-3, `DATASET_CARD.md` §3 |
| D-02 | 평가 도메인 특정 여부 (금융/제조/공공 — PORTFOLIO §8 "도메인 특정") | `REQUIREMENTS.md` §6 |
| D-03 | API 심판에 쓸 월 예산 상한 | `COST.md` §5 |

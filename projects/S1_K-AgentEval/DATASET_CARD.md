# 데이터셋 카드

| 항목 | 내용 |
|---|---|
| 문서명 | DATASET_CARD (사용 데이터의 출처·라이선스·제약) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 라이선스 일부 보류 |
| 관련 문서 | `REQUIREMENTS.md` FR-07·NFR-04, `EVAL_PROTOCOL.md` §2, `ADR/ADR-0006` |

모든 수치는 저장소 리서치 인용이다. 라이선스·접근 조건이 리서치에 없으면 보류로 둔다.

---

## 1. 한국어 벤치마크

| 데이터셋 | 내용 (리서치) | 규모 (리서치) | 라이선스 | 출처 (등급) | 용도 |
|---|---|---|---|---|---|
| **KMMLU** | 45개 과목 전문가 수준 객관식, **원본 한국어 시험 문항(번역 아님)**, lm-eval 통합 | test 35,030문항 (전체 풀 243,777: train 208,522 / validation 225 / test 35,030). 인간 평균 정확도 62.6% | **cc-by-nd-4.0** (ND = 파생물 금지) | `P3_evaluation/research_lm_eval_harness.json` (PS) | T3 객관식, Correctness Agreement |
| **KMMLU-Pro** | 한국어 전문 지식 벤치 | 2.82k rows, 공개 데이터셋 (`LGAI-EXAONE/KMMLU-Pro`) | ⏸ 보류 | `P1_quantization/research_v2_exaone_korean_models.json` (C) | **FR-07 후보 1** |
| **KoBEST** | 5개 NLU 태스크: KB-BoolQ(3.7K train), KB-COPA(3.1K), KB-WiC(3.3K), **KB-HellaSwag(2K)**, KB-SentiNeg(3.6K). 사람 기준선 95.1 / 98.1 / 96.6 / 92.4 / 99.0 | 위 | ⏸ 보류 | `P1_quantization/research_quantization_metrics.json` (PS), `P3_evaluation/research_lm_eval_harness.json` (PS, SKTBrain/KoBEST 저장소) | **FR-07 후보 2** |
| **KoBALT** | 한국어 벤치 (리서치에는 모델별 점수만: EXAONE-4.5-33B 52.1, Qwen3.5-27B 54.9, GPT-5-mini 63.6 등) | 리서치 없음 | ⏸ 보류 | `P1_quantization/research_v2_exaone_korean_models.json` (C) | **FR-07 후보 3** |
| Ko-LongBench | 한국어 장문맥 벤치 | 리서치 없음 | ⏸ 보류 | 같은 파일 (C) | 선택 |
| Ko-LongRAG | 한국어 장문맥 RAG | 600 rows (`LGAI-EXAONE/Ko-LongRAG`) | ⏸ 보류 | 같은 파일 (C) | 선택 (RAG 충실도) |
| KoMT-Bench | 한국어 멀티턴 지시 벤치 | 80 rows | ⏸ 보류 | 같은 파일 (C), `research_lm_eval_harness.json` (PS) | 선택 (T1/T2 원천 후보) |
| Ko-IFEval | 한국어 지시 이행 | 리서치: *"emerging in 2025–2026"* | ⏸ 보류 | `research_lm_eval_harness.json` (PS) | 공개 시 후보 |

**KB-HellaSwag 주의**: 한국어 주어 생략 때문에 원본 HellaSwag와 달리 **보기 4개로 재구성된 버전**이다 (`research_quantization_metrics.json`). 번역판 Ko-HellaSwag보다 이 버전을 쓴다.

> ⏸ 보류(웹 리서치 필요): KoBEST·KMMLU-Pro·KoBALT·Ko-LongBench·Ko-LongRAG·KoMT-Bench의 라이선스와 접근 조건 (README H-05, H-06), Ko-IFEval 공개 여부 (H-10).

**FR-07 3종 선정 기준**: (1) 라이선스상 커스텀 태스크 코드 공개 가능 (2) 원본 한국어 (3) 객관식이라 McNemar·Correctness Agreement 적용 가능. 보류 해소 후 확정한다.

## 2. 라이선스 처리 규칙 (`ADR/ADR-0006`)

| 라이선스 | 허용 | 금지 |
|---|---|---|
| cc-by-nd-4.0 (KMMLU) | 원본을 그대로 불러와 평가, 점수·집계 공개, 태스크 설정 코드 공개 (추론: 코드는 데이터의 파생물이 아님) | 번역·리포맷·증강한 가공 데이터셋 공개 |
| 리서치: *"KMMLU 데이터셋은 cc-by-nd-4.0(ND = 파생물 금지), Korean 서브셋 일부는 cc-by-sa-4.0이다 — ND 라이선스는 번역/리포맷/증강 같은 파생 데이터 생성을 금지하므로 한국어 평가셋을 가공해 공개 포트폴리오에 싣는 경우 실제 법적 제약이 된다"* | `research_lm_eval_harness.json` (PS) |

> ⏸ 보류(웹 리서치 필요): "태스크 설정 코드 공개가 ND 위반이 아니다"는 해석의 확인 (추론으로 둔 부분).

## 3. 사람 판정 데이터 (자체 생성)

| 항목 | 내용 |
|---|---|
| 목적 | 심판-사람 일치도(κ, α)의 기준 라벨 (FR-05) |
| 항목 원천 | (a) 사용자 기존 에이전트의 실제 출력, (b) KoMT-Bench 등 공개 프롬프트에 대한 모델 응답 — (b)는 라이선스 보류 해소 후 |
| 판정자 | 사용자 결정 대기 (D-01) |
| 규모 | 사용자 결정 대기 (D-01). 기본안: T1 100건 + T2 100건, 판정자 2명 (추론) |
| 개인정보 | 실제 업무 출력 사용 시 개인정보·회사 기밀 제거 후 사용. 회사 데이터는 공개 레포에 넣지 않음 (추론: 재직 중 회사 PC 사용 조건) |
| 공개 | 자체 생성분만 공개 대상. 라이선스는 공개 시 결정 |
| 형식 | `item_id, type(T1/T2), prompt, response_a, response_b?, reference?, rater_id, score_or_preference, quality_gap_bucket` |

## 4. 데이터 버전 기록

모든 결과 파일에 `dataset_name`, `revision`(커밋 해시 또는 버전), `split`, `n_items`, `license`를 기록한다 (`BASELINE.md` §2).

# 베이스라인 측정 조건

| 항목 | 내용 |
|---|---|
| 문서명 | BASELINE (측정 조건 고정 + 기준값 기록) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 조건만 확정, 값은 미측정 |
| 관련 문서 | `EVAL_PROTOCOL.md`, `JUDGE_REPORT.md`, `RESULTS.md`, `../../PORTFOLIO_PROJECTS.md` §7-1 |

기준값이 없으면 "개선"을 말할 수 없다. 이 문서는 모든 측정에 공통으로 기록할 조건과, 비교의 출발점이 되는 기준값을 정한다.

---

## 1. 환경 (2026-10-05 실측 — `INVESTIGATION_2026-10-05.md` §1)

| 항목 | 값 |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti 16GB (16,311 MiB), compute capability 12.0 (sm_120) |
| 데스크톱 상시 점유 VRAM | 측정마다 기록 (2026-10-05 측정 시 2,838 MiB) |
| 드라이버 / CUDA | 596.49 / 13.2 (WDDM) — 측정마다 기록 |
| OS | Windows 11 Pro 26200 + WSL2 Ubuntu 24.04 (커널 6.6.114.1, WSL 메모리 16GB) |
| CPU / RAM | i5-13400F / 32GB DDR5-4800 싱글채널 |
| Python | 3.12 |

## 2. 모든 결과 파일에 기록할 조건

| 범주 | 항목 |
|---|---|
| 모델 | 모델 ID, 양자화 형식(FP16/Q4_K_M/AWQ 등), 추론 서버(llama.cpp 등)와 버전, `LLM_BASE_URL` 종류(local/api/a1-gateway) |
| 생성 설정 | temperature, top_p, max_tokens, `logprobs`/`top_logprobs`, 시스템 프롬프트 해시 |
| 루브릭 | 루브릭 버전, `evaluation_steps` 버전 |
| 데이터 | 데이터셋 이름, revision, split, 항목 수, 라이선스 |
| 반복 | seed 목록 (최소 3개), 반복 횟수 |
| 통계 | bootstrap 재표본 수, 신뢰수준, 다중비교 보정 방법 |
| 자원 | peak VRAM(MiB), 평균 지연(ms), 토큰 수, 비용(usd), 에너지(J, 로컬) |
| 실행 | run_id, 실행 일시, 코드 커밋 해시 |

> ⏸ 보류(웹 리서치 필요): 로컬 심판 후보의 양자화 배포본 실제 VRAM (H-03). 리서치 참고값: 7–8B FP16 ~14GB / AWQ INT4 ~5–6GB / GGUF Q4_K_M 4.4–5.5GB (`P1_quantization/research_practical_workflows.json`, PS — 4090 맥락). 3B급 수치는 리서치 없음.

## 3. 기준값 (측정 후 기록)

| 기준값 | 정의 | 값 |
|---|---|---|
| B-01 사람-사람 일치도 | 판정자 간 κ / α (심판 일치도의 상한 참고값) | 미측정 |
| B-02 프런티어 API 심판 단독 κ | 사람 합의 라벨 대비 | 미측정 |
| B-03 프런티어 API 심판 단독 비용 | 항목당 usd | 미측정 |
| B-04 로컬 심판 단독 κ (정수 점수) | logprob 미사용 기준 | 미측정 |
| B-05 로컬 심판 반복 분산 (정수 점수) | FR-06 비교 기준 | 미측정 |
| B-06 position consistency (주 심판, 품질 격차별) | FR-04 | 미측정 |
| B-07 한국어 벤치 3종 점수 (평가 대상 기준 모델) | FR-07 | 미측정 |
| B-08 로컬 심판 peak VRAM | NFR-01 | 미측정 |

외부 참고 기준 (비교용, 이 프로젝트의 측정값 아님): KMMLU 인간 평균 62.6% (`P3_evaluation/research_lm_eval_harness.json`, PS), KoBEST 사람 기준선 (`DATASET_CARD.md` §1), Auto-J swap consistency 83.41% (`P3_evaluation/research_llm_as_judge.json`, PS).

# ADR-0003 — 로컬 심판은 양자화 7B 또는 3B를 llama.cpp로 띄운다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0003 |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 제안됨 |
| 관련 문서 | `../REQUIREMENTS.md` NFR-01, `../EVAL_PROTOCOL.md` §3, `../BASELINE.md` |

## 맥락

- 이 PC: RTX 5060 Ti 16GB, 데스크톱이 상시 ~2.8GB 점유 → **실가용 ~13GB** (`../../../INVESTIGATION_2026-10-05.md` §1).
- 리서치: *"Prometheus 2 (7B / 8x7B, Apache-2.0, 16GB GPU), M-Prometheus (3B/7B/14B) … JudgeLRM (3B~14B)"* (`P3_evaluation/research_llm_as_judge.json`, PS). "16GB에 들어간다"는 서술은 정밀도가 적혀 있지 않고, 7–8B FP16 가중치만 ~14GB이다 (`P1_quantization/research_practical_workflows.json`, PS).
- vLLM의 sm_120(이 GPU) 동작은 리서치로 확인되지 않았다. llama.cpp는 5060 Ti 16GB 실측이 있다: *"Q4_K_M delivers ~79 tok/s … Q8_0 ~50 tok/s for Qwen2.5-Coder-7B-Instruct"* (`P1_quantization/research_quantization_techniques.json`, PS).

## 결정

- 로컬 심판: **Prometheus 2 7B 또는 M-Prometheus 7B의 Q4/AWQ 양자화본**, 메모리가 부족하면 **M-Prometheus 3B / JudgeLRM 3B**.
- 서빙: **llama.cpp 서버의 OpenAI 호환 API** (`ADR-0005`).
- 양자화 심판을 쓰므로, 원본 대비 판정 변화를 Correctness Agreement로 확인한다 (FR-11).

## 대안

| 대안 | 기각/보류 이유 |
|---|---|
| Prometheus 2 7B FP16 | 실가용 13GB 초과 (추론) |
| vLLM 서빙 | sm_120 동작 미확인. A1 환경 검증 결과 확인 후 재검토 가능 — 단 S1은 독립 개발이므로 기다리지 않는다 |
| 로컬 심판 없이 API만 | 캐스케이드(FR-09) 불가, 비용 증가 |

## 결과

- 양자화로 심판 품질이 떨어질 수 있음 → 측정 대상으로 삼는다.

> ⏸ 보류(웹 리서치 필요): 해당 심판 모델의 GGUF/AWQ 배포본 존재와 실제 VRAM (README H-03), llama.cpp 서버의 `top_logprobs` 지원 (H-02).

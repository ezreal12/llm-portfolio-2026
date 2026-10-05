# ADR-0005 — 서빙 엔진은 A1 ENV_CHECK 결과를 따른다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0005 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **보류 (의존 대기 D-01)** |
| 관련 문서 | `../ARCHITECTURE.md` §3·§7 · `../REQUIREMENTS.md` SFR-03, IFR-01 · `../../A1_SharedGPU/ENV_CHECK.md` |

## 맥락

이 PC의 GPU는 RTX 5060 Ti(sm_120)다. 리서치 기준 엔진별 근거 수준이 다르다 (`INVESTIGATION_2026-10-05.md` §4-1):

| 엔진 | 리서치 근거 |
|---|---|
| vLLM v0.30 | sm_120 전용 언급 없음. 릴리스 항목은 SM100/103 대상 |
| SGLang v0.5.20 | *"publishes images for CUDA (Blackwell SM100/SM103/SM120…)"* (C) |
| llama.cpp | 5060 Ti 16GB 실측 있음 — 7B Q4_K_M ~79 tok/s (PS, 제3자) |
| TensorRT-LLM | sm120 공식 지원 표기, 단 TRTLLM·FA4 어텐션 백엔드는 SM100/103·SM90 전용으로 표기 (C) |

## 결정

A1 SharedGPU의 0주차 환경 확인(`ENV_CHECK.md`)에서 WSL2 + Docker + 이 GPU로 **실제 동작이 확인된 엔진**을 번들에 넣는다. 확인 순서는 A1 계획(vLLM → SGLang → llama.cpp)을 따른다.

## 근거

- 에이전트 서비스는 OpenAI 호환 API 주소(`LLM_BASE_URL`)로만 엔진을 호출하므로(IFR-01), 엔진 결정이 늦어도 나머지 설계는 진행할 수 있다.
- 같은 PC에서 두 프로젝트가 엔진 동작을 각각 확인하는 중복을 피한다.

## 영향

- 엔진이 확정될 때까지 번들 크기(M-01)와 롤백 방식(재시작 vs 동적 로드, `ARCHITECTURE.md` §5-4)은 미정이다.

# ADR-0001 서빙 엔진 선택

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0001 — 서빙 엔진 선택 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) — **결정 보류 (ENV_CHECK 결과로 확정)** |
| 관련 문서 | `../ENV_CHECK.md` §3-2 · `../ARCHITECTURE.md` §5 · `ADR-0005` |

---

## 맥락

A1은 OpenAI 호환 API를 제공하는 서빙 엔진이 이 PC(RTX 5060 Ti, sm_120, WSL2)에서 동작해야 한다. 엔진마다 sm_120 근거가 다르다.

| 엔진 | 리서치 근거 | 등급 |
|---|---|---|
| vLLM | v0.30 릴리스 항목은 SM100/103 대상만 언급. v1 파일의 GGUF·BitsAndBytes 지원표에 Blackwell 없음 → sm_120 동작 근거 없음 | C / PS |
| SGLang | *"publishes images for CUDA (Blackwell SM100/SM103/SM120…)"* | C |
| llama.cpp | RTX 5060 Ti 16GB 실측 (7B Q4_K_M ~79 tok/s) | PS (제3자 블로그) |
| TensorRT-LLM | *"sm120 (RTX 50 series Blackwell consumer, e.g. RTX 5090)"* 공식 지원. 단 어텐션 백엔드 TRTLLM은 SM100/103 전용 표기 | C |

채용 근거: 복스에이아이 우대 *"vLLM, Triton 등 LLM 추론 서빙 인프라 운영 경험"* — vLLM이 공고 어휘와 가장 직접 맞는다.

## 결정 (잠정)

시도 순서: **vLLM → SGLang → llama.cpp server**. ENV_CHECK §4 판정 규칙에 따라 최초로 통과한 엔진을 주 엔진으로 확정한다. TensorRT-LLM은 모델 빌드 단계가 추가되어 주 엔진 후보에서 뺀다(필요하면 별도 ADR).

## 이유

- vLLM 우선: 공고 어휘 일치, 리서치의 지표·벤치 도구(`vllm bench serve`, `vllm:*` 지표)가 vLLM 기준
- SGLang 2순위: sm_120 근거가 리서치에 명시
- llama.cpp 3순위: 이 GPU 실측이 있어 최후 경로로 확실하지만, 다중 테넌트 서빙 기능(multi-LoRA, 지표)이 상대적으로 제한될 수 있음 (추론)

## 결과

- 게이트웨이는 OpenAI 호환 API만 쓰므로 엔진이 바뀌어도 게이트웨이 코드는 바뀌지 않는다 (`ADR-0005`)
- 엔진 지표 이름은 엔진별로 매핑 표가 필요하다 (`../ATTRIBUTION.md` §4)

> ⏸ 보류(웹 리서치 필요): H-01 · H-02 · H-03 — 각 엔진 현행 버전의 sm_120 지원과 설치 방법.

## 확정 기록 (작성 전)

| 항목 | 값 |
|---|---|
| 확정 엔진 | 미정 |
| 버전 | 미정 |
| 확정일 | 미정 |
| 근거 (ENV_CHECK 항목) | 미정 |

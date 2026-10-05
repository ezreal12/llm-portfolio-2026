# ADR-0001 — LLM 관측 백엔드로 Langfuse(자가 호스팅)를 쓴다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0001 (설계 결정 기록) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) — **제안됨** (보류 항목 해소 후 확정) |
| 관련 문서 | [../ARCHITECTURE.md](../ARCHITECTURE.md) · [../REQUIREMENTS.md](../REQUIREMENTS.md) NFR-04, FR-09, FR-13 |

## 배경

LLM 호출 추적을 화면으로 보고, 테넌트별 비용·토큰을 조회할 백엔드가 필요하다. 조건: 자가 호스팅(외부 SaaS 금지), OSI 승인 라이선스(NFR-04), OTel 수신, WSL 16GB 안에서 동작.

## 선택지

| 선택지 | 라이선스 | 근거 | 평가 |
|---|---|---|---|
| **Langfuse** | **MIT** | v4.47.0, 35.2k★, SDK가 OpenTelemetry 기반(v4 재작성, 2026-03), `@observe` 데코레이터 (`P4_mlops/research_v2_helicone_langfuse_v447.json`, CURRENT; 별 수는 `P3_evaluation/research_langsmith_langfuse.json`, PARTIALLY_SUPERSEDED) | 채용 근거와 직결: 복스에이아이 FDE 우대 *"Langfuse 등 LLM 관측성 도구"*, 케인앤클루 우대 10) *"Langfuse, LangSmith 등"* |
| Opik | Apache-2.0 | 22.3k★ (`P3_evaluation/research_langsmith_langfuse.json`) | 라이선스 문제 없음. 공고에 이름이 직접 나오지 않음 |
| Arize Phoenix | **Elastic License 2.0 (ELv2)** | *"OSI 승인 오픈소스가 아니며 … 한국 기업 법무/오픈소스 심사에서 마찰 요인"* (`P3_evaluation/research_langsmith_langfuse.json` `_license_warning`) | NFR-04 위반 → 제외 |
| LangSmith | 상용 SaaS | — | 자가 호스팅 조건 위반 → 제외 |

## 결정

Langfuse를 자가 호스팅한다. 추적은 OTel Collector를 거쳐 받는다. Opik은 Langfuse 자가 호스팅이 메모리 조건을 넘을 때의 대체안으로 둔다.

v2 레거시 API(`trace()`, `span()`, `generation()`)는 쓰지 않는다 — *"Legacy v2 client API … is deprecated; do not use for new instrumentation"* (`research_v2_helicone_langfuse_v447.json`).

## 결과

- 장점: 공고 문장에 나오는 도구를 직접 운영한 경험이 된다. 비용·토큰 관측 기능 내장.
- 단점: 부속 구성요소가 늘어 메모리 부담.

> ⏸ 보류(웹 리서치 필요): Langfuse v4 자가 호스팅의 필수 부속 구성요소와 최소 메모리, OTLP 수신 엔드포인트 지원 방식. 확인 결과 WSL 16GB 안에 다른 구성요소와 함께 들어가지 않으면 Opik으로 바꾸고 이 ADR을 갱신한다.

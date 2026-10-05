# ADR-0002 — 관측 데이터는 OpenTelemetry GenAI semconv 형식으로 통일한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0002 (설계 결정 기록) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) — **채택** (속성 이름 세부는 보류) |
| 관련 문서 | [../TELEMETRY_SPEC.md](../TELEMETRY_SPEC.md) · [../REQUIREMENTS.md](../REQUIREMENTS.md) FR-09, NFR-07 · `../../integration/` |

## 배경

S2는 독립 개발 후 S1·A1과 연동한다. 세 프로젝트의 추적·지표를 S2가 변환 없이 받으려면 공통 형식이 필요하다. 연동 계약 v0은 OTLP와 GenAI semconv `gen_ai.*`를 공통 형식으로 정했다.

## 선택지

| 선택지 | 평가 |
|---|---|
| **OTel + GenAI semconv** | 업계 표준. 리서치에 에이전트·툴 단위 지표까지 정의됨 (`gen_ai.invoke_agent.duration`, `.inference_calls`, `.tool_calls`, `gen_ai.execute_tool.duration`, `gen_ai.invoke_workflow.duration` — `P4_mlops/research_observability.json`). OpenLLMetry(Apache-2.0, 0.62.4)가 LangChain/LangGraph 등을 자동 계측 (`P6_integration/research_v3_quantconfig_karpenter_ebpf.json`, CURRENT). Langfuse v4 SDK도 OTel 기반 |
| 도구별 자체 SDK 형식 | 연동 시 변환 필요 → 제외 |

## 결정

- 전송: OTLP (gRPC 4317 / HTTP 4318).
- 표준 속성: `gen_ai.*`.
- 사용자 정의 속성: `tenant.id`, `request.id`, `cost.usd`, `energy.joules` (연동 계약 v0).
- 지표 노출: Prometheus `/metrics` 병행.

## 결과

- 장점: S1·A1 연동 시 변환 코드 없음. 공고의 "OpenTelemetry 기반 traces, metrics, logs"(모레 주요업무) 경험과 같은 형식.
- 단점: GenAI semconv는 변경 중인 규격일 수 있어 이름이 바뀔 위험.

> ⏸ 보류(웹 리서치 필요): GenAI semconv의 현행 안정화 상태와 속성 이름(캐시 토큰 속성 포함), OpenLLMetry·Langfuse v4가 실제로 내보내는 이름과의 차이. 차이가 있으면 Collector에서 이름을 맞추는 변환 규칙을 둔다.

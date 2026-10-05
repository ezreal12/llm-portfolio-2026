# ADR-0005 — 모든 모델 호출을 OpenAI 호환 API + `LLM_BASE_URL`로 추상화한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0005 |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) — 승인됨 (사용자 결정에서 도출) |
| 관련 문서 | `../REQUIREMENTS.md` FR-01·FR-13·NFR-05, `../ARCHITECTURE.md` §7, `../../integration/INTEGRATION_CONTRACT.md` |

## 맥락

2026-10-05 사용자 결정: **S1·S2·A1은 독립적으로 개발하고, 모두 완료된 뒤 연동한다** (`PORTFOLIO_PROJECTS.md` §5). 연동 시 코드 수정이 없어야 연동 비용이 작다.

## 결정 (연동 계약 v0)

| 항목 | 값 |
|---|---|
| 호출 방식 | OpenAI 호환 HTTP API: `/v1/chat/completions`, `/v1/completions`, `/v1/models` |
| 설정 | `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` — 심판이 여러 개면 설정 쌍 여러 개 |
| 요청 헤더 | `X-Tenant-ID: tenant-eval`, `X-Request-ID: <uuid>` |
| 추적 | OTLP (4317 gRPC / 4318 HTTP), 속성 `tenant.id`, `request.id`, `cost.usd`, `gen_ai.*` |
| 단위 | `usd_per_1k_tokens`, ms, MiB |
| 포트 예약 | A1 게이트웨이 8000, A1 엔진 8001~8009, S2 API 8100, S1(선택 API) 8200, A2 8300, Prometheus 9090 |

## 결과

| 단계 | `LLM_BASE_URL` |
|---|---|
| 개발 (단독) | S1 자체 llama.cpp 서버 또는 상용 API |
| 연동 | A1 게이트웨이 `http://<host>:8000/v1` |

> ⏸ 보류(웹 리서치 필요): 사용할 상용 API가 OpenAI 호환 엔드포인트를 제공하는지, `logprobs` 지원 여부 (README H-01, H-02). OTel GenAI 속성명 (H-09).

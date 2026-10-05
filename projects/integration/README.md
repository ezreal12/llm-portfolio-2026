# 연동 (S1 · S2 · A1)

| 항목 | 내용 |
|---|---|
| 문서명 | README (연동 디렉토리 안내) |
| 프로젝트 | 연동: S1 K-AgentEval · S2 AgentLedger · A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `./INTEGRATION_CONTRACT.md` · `./INTEGRATION_REPORT.md` · `../../PORTFOLIO_PROJECTS.md` §5·§5-1·§5-2 |

---

## 이 디렉토리는 무엇인가

**사용자 결정 (2026-10-05)**: S1·S2·A1은 **각각 독립적으로 개발**하고, 셋이 모두 완료된 뒤 **연동 단계**에서 연결한다.

이 디렉토리는 그 연동을 위한 문서를 둔다. 세 프로젝트가 따로 개발되어도 나중에 **설정값 변경만으로** 붙을 수 있도록, 연결 지점의 형식을 개발 시작 전에 고정한다.

| 문서 | 언제 쓰나 | 내용 |
|---|---|---|
| [`INTEGRATION_CONTRACT.md`](./INTEGRATION_CONTRACT.md) | **세 프로젝트 개발 시작 전** (지금) | 연동 계약 v0 — 모델 호출 방식(OpenAI 호환 API, `LLM_BASE_URL`/`LLM_API_KEY`/`LLM_MODEL`), 테넌트 헤더(`X-Tenant-ID`/`X-Request-ID`), OpenTelemetry 속성, 단위, 포트, 프로젝트별 의무, 연동 순서, 계약 준수 점검표 |
| [`INTEGRATION_REPORT.md`](./INTEGRATION_REPORT.md) | 연동 단계 종료 후 | 양식만 있음. 연동별 결과 표 (`미측정`/`작성 전`) |

## 핵심 값 요약 (계약 v0)

| 항목 | 값 |
|---|---|
| 모델 호출 | OpenAI 호환 `/v1/chat/completions` · `/v1/completions` · `/v1/models` |
| 환경변수 | `LLM_BASE_URL` · `LLM_API_KEY` · `LLM_MODEL` |
| 테넌트 헤더 | `X-Tenant-ID` (예: `tenant-a`, `tenant-eval`) · `X-Request-ID` (UUID 권장) |
| OTel 사용자 속성 | `tenant.id` · `request.id` · `cost.usd` · `energy.joules` |
| 전송·수집 | OTLP gRPC 4317 / HTTP 4318 · Prometheus 9090 · 각 서비스 `/metrics` |
| 단위 | `usd_per_1k_tokens` · J · W · ms · MiB · UTC ISO-8601 |
| 포트 | A1 게이트웨이 8000 · A1 엔진 8001–8009 · S2 8100 · S1 8200(선택) · A2 8300 · A3 8400(범위 밖) |
| 실행 | Python 3.12 · FastAPI · Docker Compose on WSL2 Ubuntu 24.04 · 공용 네트워크 `llmops-net`(제안) |

## 연동 단계

| 순서 | 연동 | 결과 |
|---|---|---|
| 1 | 공용 기반 (네트워크·수집기·Prometheus) | 세 서비스 지표가 한곳에 모임 |
| 2 | S1 → A1 | S1 심판이 A1의 한 테넌트(`tenant-eval`)로 동작. 일괄 채점 vs 대화형 간섭을 A1 (나)의 실부하로 측정 |
| 3 | S2 → A1 | A1의 테넌트별 귀속(에너지)이 S2 비용 장부로. S2의 예산·격리 규칙이 A1 게이트웨이에서 집행 |
| 4 | S1 → S2 | S2가 S1 채점 호출·캐시 적중률·채점 비용을 관측 |

**연동 단계 위치 — 사용자 결정 대기**: A2 앞(현재 로드맵 11~12주) vs A2·A3까지 끝난 뒤.

범위 밖: A2 MCP-Gate(나중에 OTel로 S2 관측 대상이 될 수 있음), A3 AirgapStack(A1이 확정한 엔진을 번들에 포함).

## 작성 규칙

- 웹 리서치 없이 저장소 문서·리서치 파일만 근거로 작성했다. 확인이 필요한 부분은 본문에 `⏸ 보류(웹 리서치 필요)`로 표시했다.
- 측정하지 않은 숫자는 쓰지 않는다. 추론은 **(추론)**으로 표시했다.

## 보류 목록 (웹 리서치 필요)

| # | 문서 · 위치 | 내용 |
|---|---|---|
| 1 | CONTRACT §2-1 | 확정 엔진(vLLM/SGLang/llama.cpp)이 `/v1/completions`·`/v1/models`를 모두 제공하는지, `logprobs`·`top_logprobs` 지원 여부 (S1 logprob 가중 채점이 의존) |
| 2 | CONTRACT §2-3 | OpenAI 호환 API의 SSE 이벤트 형식 세부(종료 이벤트, 스트리밍 시 `usage` 포함 조건)와 표준 오류 응답 본문 형식 |
| 3 | CONTRACT §2-3 | 한도·예산 초과 거절 시 HTTP 429 vs 503, `Retry-After` 사용 여부 |
| 4 | CONTRACT §3-2 | 확정 엔진이 수신 HTTP 헤더(`X-Tenant-ID` 등)를 자체 로그·지표에 남기는지 |
| 5 | CONTRACT §4-1 | OTel Python SDK 환경변수 이름(`OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`) 현행 표기, OpenTelemetry Collector 현행 버전·설정 형식 |
| 6 | CONTRACT §4-2 | 리서치(v1 파일)에서 가져온 `gen_ai.usage.*`·`gen_ai.request.model` 등과 `gen_ai.invoke_agent.*`가 현행 OTel GenAI 명세에서 이름·종류(지표/스팬 속성)가 그대로인지, 캐시 쓰기 토큰 속성 이름 |
| 7 | CONTRACT §4-4 | vLLM KV 캐시 사용률 지표의 현행 이름 (`vllm:gpu_cache_usage_perc` vs `vllm:kv_cache_usage_perc`), SGLang·llama.cpp일 경우 해당 지표 이름 |
| 8 | CONTRACT §6-2 | WSL2에서 Docker + NVIDIA Container Toolkit GPU 컨테이너 동작 여부와 설치 절차 (A1 `ENV_CHECK.md`로 해소 예정) |
| 9 | CONTRACT §6-2 | 현행 Docker Compose의 외부 네트워크 공유 설정 형식 |

**보류 9건.**

# INTEGRATION_CONTRACT — 연동 계약서

| 항목 | 내용 |
|---|---|
| 문서명 | INTEGRATION_CONTRACT (연동 계약서) |
| 프로젝트 | 연동: S1 K-AgentEval · S2 AgentLedger · A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) · **계약 버전 v0** |
| 관련 문서 | `../../PORTFOLIO_PROJECTS.md` §5·§5-1·§5-2 · `../../INVESTIGATION_2026-10-05.md` · `./README.md` · `./INTEGRATION_REPORT.md` · 각 프로젝트 `REQUIREMENTS.md`·`ARCHITECTURE.md`·`API_SPEC.md` |

---

## 0. 이 문서의 목적

**사용자 결정 (2026-10-05)**: S1·S2·A1은 **서로 독립적으로 개발**하고, 셋이 모두 완료된 뒤 **연동 단계**에서 연결한다.

독립적으로 만든 세 시스템을 나중에 붙이려면, 개발을 시작하기 전에 **연결 지점의 형식**을 미리 고정해야 한다. 이 문서가 그 형식을 정한다. 세 프로젝트는 개발 중에 이 문서의 값을 그대로 쓴다. 그래야 연동 단계의 작업이 **코드 수정이 아니라 설정값 변경**(주소·환경변수 교체)으로 끝난다.

이 문서가 정하는 것은 다섯 가지다.

| 정하는 것 | 위치 |
|---|---|
| 모델 호출 방식 | §2 |
| 테넌트 식별 방식 | §3 |
| 관측(텔레메트리) 형식 | §4 |
| 단위·시간 표기 | §5 |
| 포트·실행 환경 | §6 |

이어서 프로젝트별 의무(§7), 연동 단계의 작업 순서(§8), 계약 준수 점검표(§9), 계약 변경 규칙(§10)을 정한다.

> 이 문서는 **테스트 계획서가 아니다.** §9의 점검표는 "계약을 지켰는가"를 확인하는 항목 목록일 뿐이며, 테스트 방법·시나리오·결과 기록은 다루지 않는다(사용자 지시로 테스트 계획서·결과서는 작성 대상에서 제외).

---

## 1. 용어

| 용어 | 뜻 |
|---|---|
| **테넌트 (tenant)** | GPU·API를 나눠 쓰는 사용 주체 하나. 이 계약에서는 "요청을 보낸 고객 또는 작업 종류"를 가리킨다. 예: 대화형 서비스 `tenant-a`, S1의 일괄 채점 작업 `tenant-eval` |
| **OpenAI 호환 API** | OpenAI가 정한 HTTP 요청·응답 형식(`/v1/chat/completions` 등)을 그대로 따르는 API. vLLM·SGLang·llama.cpp 서버가 모두 이 형식을 제공한다(`PORTFOLIO_PROJECTS.md` §5-1) |
| **게이트웨이 (gateway)** | A1이 만드는 중간 서버. 모든 모델 요청을 먼저 받아서 테넌트를 확인하고, 동시 처리 수를 제한한 뒤 실제 추론 엔진으로 넘긴다 |
| **추론 엔진 (inference engine)** | 모델을 GPU에 올려 실제로 답을 만드는 서버 프로그램. 후보는 vLLM·SGLang·llama.cpp이고, A1 환경 검증(0주차)에서 하나로 확정된다 |
| **OpenTelemetry (OTel)** | 프로그램이 "무슨 일을 했는지"를 기록하는 표준 형식. 요청 하나의 처리 과정 기록을 **트레이스(trace)**, 그 안의 단계 하나를 **스팬(span)**, 스팬에 붙는 이름-값 쌍을 **속성(attribute)**이라 한다 |
| **OTLP** | OpenTelemetry 데이터를 전송하는 프로토콜. gRPC(포트 4317)와 HTTP(포트 4318) 두 방식이 있다 |
| **GenAI semantic conventions** | OpenTelemetry가 생성형 AI 호출용으로 정한 속성 이름 규칙. 이름이 `gen_ai.`으로 시작한다 |
| **Prometheus exposition** | Prometheus라는 수집 서버가 읽어 가는 지표(숫자) 공개 형식. 각 서비스가 `/metrics` 주소에 텍스트로 공개한다 |
| **귀속 (attribution)** | 공유 GPU의 사용량·전력·비용을 테넌트별로 나누어 배정하는 것. A1의 주장 (다) |

---

## 2. 모델 호출 계약

### 2-1. API 형식

모든 모델 호출은 **OpenAI 호환 HTTP API**로만 한다. 특정 엔진 전용 API(예: 엔진 고유의 Python 함수 직접 호출)는 쓰지 않는다.

| 엔드포인트 | 용도 | 사용 프로젝트 |
|---|---|---|
| `POST /v1/chat/completions` | 대화형 생성 (메시지 목록 입력) | S1 (심판 채점), S2 관측 대상 에이전트, A1 측정 부하 |
| `POST /v1/completions` | 단일 프롬프트 생성 | A1 측정 부하 (선택) |
| `GET /v1/models` | 서빙 중인 모델 목록 조회 | 세 프로젝트 공통 (연결 확인용) |

> ⏸ 보류(웹 리서치 필요): 확정 엔진(vLLM/SGLang/llama.cpp 중 하나)이 `/v1/completions`·`/v1/models`를 모두 제공하는지, 요청 필드 중 어떤 것(예: `logprobs`, `top_logprobs`)을 지원하는지. S1의 logprob 가중 채점(`top_logprobs=5`)이 이 필드에 의존한다.

### 2-2. 환경변수

각 프로젝트는 모델 호출 주소를 **코드에 직접 쓰지 않고** 아래 세 환경변수로만 받는다.

| 환경변수 | 뜻 | 독립 개발 중 값 (예) | 연동 단계 값 |
|---|---|---|---|
| `LLM_BASE_URL` | API 기본 주소 (`/v1`까지 포함) | S1: 자체 llama.cpp 서버 또는 상용 API 주소 / S2: 관측 대상 에이전트가 쓰는 주소 | `http://<A1 게이트웨이>:8000/v1` |
| `LLM_API_KEY` | 인증 키 | 상용 API 키 또는 로컬용 임의 문자열 | A1 게이트웨이가 정한 키 |
| `LLM_MODEL` | 요청에 넣을 모델 이름 | 프로젝트별 | `GET /v1/models` 결과 중 하나 |

**연동 단계에서 바꾸는 것은 이 세 값과 §3의 테넌트 헤더뿐이어야 한다.** 이 조건을 지키지 못한 부분은 연동 단계에서 코드 수정이 필요해지므로, 각 프로젝트의 `ARCHITECTURE.md`에 예외로 명시한다.

### 2-3. 스트리밍과 오류

| 항목 | 계약 |
|---|---|
| 스트리밍 | `stream: true` 요청 시 SSE(Server-Sent Events, 서버가 한 HTTP 연결로 이벤트를 연속 전송하는 방식) 형식으로 토큰 단위 응답 |
| 취소 | 클라이언트가 연결을 끊으면 게이트웨이는 엔진의 해당 요청을 중단(`abort`)해 GPU 자리를 회수한다 — A1의 책임 |
| 오류 | HTTP 상태 코드로 구분한다. 게이트웨이가 동시 처리 한도나 테넌트 예산 초과로 거절할 때의 코드는 A1 `API_SPEC.md`가 정하고, 이 문서 v1에서 확정한다 |

> ⏸ 보류(웹 리서치 필요): OpenAI 호환 API의 SSE 이벤트 형식 세부(마지막 이벤트 표기, 사용량 `usage` 필드가 스트리밍 응답에 포함되는 조건)와 표준 오류 응답 본문 형식. 확정 엔진이 이를 어떻게 구현하는지도 함께 확인.

> ⏸ 보류(웹 리서치 필요): 한도 초과 거절 시 HTTP 429(요청 과다)와 503(일시적 처리 불가) 중 무엇을 쓰는 것이 OpenAI 호환 클라이언트와 가장 잘 맞는지, `Retry-After` 헤더를 붙일지.

---

## 3. 테넌트 식별 계약

### 3-1. 헤더

| 헤더 | 필수 | 형식 | 예 |
|---|---|---|---|
| `X-Tenant-ID` | **필수** (연동 단계부터. 독립 개발 중에도 붙여서 보낸다) | 소문자 영문·숫자·하이픈. `tenant-` 접두어 | `tenant-a`, `tenant-b`, `tenant-eval`, `tenant-agent` |
| `X-Request-ID` | 권장 | UUID 문자열 권장 **(추론 — 일반적 관례)** | `3f6c1e2a-…` |
| `X-Retry-Of` | 선택 | 재시도 요청에만. 원래 요청의 `X-Request-ID` 값 | `3f6c1e2a-…` |

재시도 규칙: 재시도할 때는 **새 `X-Request-ID`를 만들고 원래 값을 `X-Retry-Of`에 담는다.** 같은 `X-Request-ID`를 다시 보내면 S2의 재전송 방지(replay protection)가 거절한다(S2 `GOVERNANCE_POLICY.md`).

**예약된 테넌트 ID** (연동 단계에서 의미가 고정되는 값):

| ID | 용도 |
|---|---|
| `tenant-a`, `tenant-b` | A1 측정용 대화형 테넌트 |
| `tenant-eval` | S1의 일괄 채점 작업 |
| `tenant-agent` | S2가 관측하는 에이전트(사용자의 LangGraph 멀티에이전트) |
| `tenant-probe` | A1 간섭 측정용 가벼운 프로브 요청 (`--probe-request-rate`에 해당) |

추가 테넌트는 각 프로젝트가 `tenant-` 접두어 규칙으로 자유롭게 정한다.

### 3-2. 전파 규칙

1. 요청을 처음 만드는 쪽(S1 실행기, S2 관측 대상 에이전트, A1 부하 생성기)이 `X-Tenant-ID`를 붙인다. `X-Request-ID`가 없으면 붙인다.
2. 게이트웨이(A1)는 두 헤더를 **그대로 유지**하여 로그·지표·트레이스에 기록하고, 엔진으로 넘길 때도 가능하면 유지한다.
3. `X-Tenant-ID`가 없는 요청을 연동 단계의 게이트웨이가 받으면 거절한다. 독립 개발 중에는 기본값(예: `tenant-default`)으로 처리해도 된다 — 각 프로젝트 `API_SPEC.md`에 명시.
4. 모든 서비스는 같은 값을 OTel 속성 `tenant.id`, `request.id`로 스팬에 붙인다(§4-3).

> ⏸ 보류(웹 리서치 필요): 확정 엔진이 들어온 HTTP 헤더를 자체 로그·지표에 남기는지. 남기지 않으면 테넌트 구분은 게이트웨이와 "테넌트 = 엔진 프로세스 1:1 매핑"(A1 `ATTRIBUTION.md`)으로만 한다.

---

## 4. 관측(텔레메트리) 계약

### 4-1. 전송

| 항목 | 계약 |
|---|---|
| 형식 | OpenTelemetry 트레이스·지표 |
| 전송 | OTLP — gRPC `4317` / HTTP `4318` |
| 수신처 | 환경변수 `OTEL_EXPORTER_OTLP_ENDPOINT`로 지정 **(추론 — OTel SDK의 일반 설정 방식)**. 독립 개발 중에는 각자 수집기, 연동 단계에서는 공용 수집기 하나 |
| 서비스 이름 | 환경변수 `OTEL_SERVICE_NAME` **(추론)**. 값: `a1-gateway`, `a1-engine-<n>`, `s1-runner`, `s2-api`, `a2-mcp` |

> ⏸ 보류(웹 리서치 필요): OTel SDK(Python) 환경변수 이름 `OTEL_EXPORTER_OTLP_ENDPOINT`·`OTEL_SERVICE_NAME`의 현행 표기와, 공용 수집기로 쓸 OpenTelemetry Collector의 현행 버전·설정 형식.

### 4-2. GenAI 속성 이름

저장소 리서치(`PORTFOLIO_PROJECTS.md` S2, `P4_mlops/research_observability.json` 계열)에 나오는 GenAI 이름만 계약에 넣는다.

| 이름 | 뜻 | 기록 주체 |
|---|---|---|
| `gen_ai.invoke_agent.duration` | 에이전트 한 번 실행에 걸린 시간 | S2 (관측 대상 에이전트) |
| `gen_ai.invoke_agent.inference_calls` | 에이전트 한 번 실행 중 모델 호출 횟수 | S2 |
| `gen_ai.invoke_agent.tool_calls` | 에이전트 한 번 실행 중 툴 호출 횟수 | S2 |
| `gen_ai.execute_tool.duration` | 툴 한 번 실행 시간 | S2, A2(연동 시) |
| `gen_ai.invoke_workflow.duration` | 워크플로 한 번 실행 시간 | S2, S1(채점 실행 단위) |

**모델 호출 스팬의 속성** — 저장소 리서치(`P4_mlops/research_observability.json`, PARTIALLY_SUPERSEDED)에 있는 이름만 계약에 넣는다:

| 이름 | 뜻 | 기록 주체 |
|---|---|---|
| `gen_ai.request.model` | 요청한 모델 이름 | 호출 주체 |
| `gen_ai.usage.input_tokens` | 입력 토큰 수 | 호출 주체 |
| `gen_ai.usage.output_tokens` | 출력 토큰 수 | 호출 주체 |
| `gen_ai.usage.cache_read.input_tokens` | 캐시에서 읽은 입력 토큰 수 | 호출 주체 (S2 캐시 히트율) |
| `gen_ai.client.operation.duration` | 모델 호출 소요 시간 (지표) | 호출 주체 |

> ⏸ 보류(웹 리서치 필요): 위 이름들과 `gen_ai.invoke_agent.*` 등이 현행 OpenTelemetry GenAI semantic conventions에서 지표인지 스팬 속성인지, 이름이 바뀌었는지. 특히 캐시 쓰기 토큰 이름(S2가 쓰는 `gen_ai.usage.cache_write.input_tokens`)은 리서치에 없다. 리서치는 v1(PARTIALLY_SUPERSEDED) 파일이므로 착수 전에 확인한다.

### 4-3. 사용자 정의 속성 (이 계약 고유)

| 속성 | 형 | 단위 | 뜻 | 기록 주체 |
|---|---|---|---|---|
| `tenant.id` | 문자열 | — | `X-Tenant-ID` 값 | 전원 |
| `request.id` | 문자열 | — | `X-Request-ID` 값 | 전원 |
| `cost.usd` | 실수 | USD | 해당 스팬(요청·작업)에 배정된 비용 | S2 (계산 주체), A1 (GPU 몫 제공) |
| `energy.joules` | 실수 | J | 해당 스팬에 배정된 GPU 에너지 | A1 |

토큰 수는 사용자 정의 속성을 두지 않고 §4-2의 `gen_ai.usage.*`를 쓴다.

### 4-4. Prometheus 지표

| 항목 | 계약 |
|---|---|
| 공개 위치 | 각 서비스의 `/metrics` |
| 수집 서버 | Prometheus, 포트 `9090` |
| 라벨 | 테넌트 구분이 가능한 지표에는 라벨 `tenant` 를 붙인다 (값 = `X-Tenant-ID`) |
| 지표 이름 접두어 | `a1_`, `s1_`, `s2_`, `a2_` — 프로젝트별 (**(추론)** 충돌 방지용 관례) |

엔진 자체 지표(예: vLLM의 `vllm:num_requests_running`, KV 캐시 사용률)는 엔진이 정한 이름을 그대로 쓴다.

> ⏸ 보류(웹 리서치 필요): vLLM KV 캐시 사용률 지표의 현행 이름 — 리서치에 `vllm:gpu_cache_usage_perc`와 `vllm:kv_cache_usage_perc` 두 이름이 함께 나온다(`INVESTIGATION_2026-10-05.md` §5). 확정 엔진이 SGLang이나 llama.cpp면 해당 엔진의 지표 이름 확인.

---

## 5. 단위·시간 표기

| 대상 | 단위·형식 | 비고 |
|---|---|---|
| 비용 | `usd_per_1k_tokens` (토큰 1,000개당 USD) | 필드·지표 이름 끝에 단위를 쓴다. 예: `cost_usd_per_1k_tokens` |
| 비용 합계 | USD | 원화 환산은 표시 단계에서만 |
| 에너지 | J (줄) | 전력(W) × 시간(s) 적분 |
| 전력 | W (와트) | `nvidia-smi --query-gpu=power.draw` 측정값 (이 PC에서 동작 확인, idle 21W) |
| 시간 | ms (밀리초) | TTFT·ITL·실행 시간 모두 ms |
| 메모리 | MiB | nvidia-smi 표기와 같은 단위 |
| 시각 | UTC, ISO-8601 (예: `2026-10-05T06:00:00Z`) | **(추론 — 일반적 관례)**. 표시할 때만 KST 변환 |

---

## 6. 포트·실행 환경

### 6-1. 포트

| 포트 | 서비스 | 프로젝트 |
|---|---|---|
| `8000` | A1 게이트웨이 (OpenAI 호환 API 진입점) | A1 |
| `8001`–`8009` | A1 추론 엔진 인스턴스 (테넌트 = 프로세스 1:1 매핑 시 테넌트별 하나) | A1 |
| `8100` | S2 API | S2 |
| `8200` | S1 API (선택 — S1이 실행 결과 조회 API를 둘 경우) | S1 |
| `8300` | A2 MCP 엔드포인트 | A2 (이번 연동 단계 범위 밖) |
| `8400` | A3 번들의 에이전트 예시 API | A3 (범위 밖. A3 `REQUIREMENTS.md` IFR-05의 제안값을 반영) |
| `4317` / `4318` | OTLP 수집기 (gRPC / HTTP) | 공용 |
| `9090` | Prometheus | 공용 |

독립 개발 중에도 이 포트를 쓴다. 그래야 연동 단계에서 포트 충돌이 없다.
A3 번들은 자체 격리 네트워크에서 추론 엔진을 `8001`로 띄운다(A3 `ARCHITECTURE.md`). A1의 엔진 포트 범위와 겹치므로 **A1과 A3를 같은 PC에서 동시에 띄우지 않는다.**

### 6-2. 실행 환경

| 항목 | 계약 |
|---|---|
| 언어·프레임워크 | Python 3.12, FastAPI (서비스형 구성요소) |
| 배포 | Docker Compose, WSL2 Ubuntu 24.04 위 |
| 공용 네트워크 | Compose 외부 네트워크 이름 **`llmops-net`** (제안). 각 프로젝트 compose 파일이 이 네트워크에 붙을 수 있게 작성 |
| 서비스 이름(컨테이너 간 주소) | `a1-gateway`, `a1-engine-1`…, `s2-api`, `s1-runner`, `otel-collector`, `prometheus` (제안) |

> ⏸ 보류(웹 리서치 필요): WSL2에서 Docker + NVIDIA Container Toolkit으로 GPU 컨테이너가 동작하는지와 설치 절차 — 저장소 리서치에 WSL2 관련 내용 0건(`INVESTIGATION_2026-10-05.md` §4-5). A1 `ENV_CHECK.md` 결과로 해소된다. 실패하면 엔진은 WSL2 네이티브 프로세스로 띄우고, 나머지 서비스만 Compose로 둔다.

> ⏸ 보류(웹 리서치 필요): 현행 Docker Compose에서 외부 네트워크를 공유하는 설정 형식.

### 6-3. 대상 PC 사실 (계약 값의 전제)

`INVESTIGATION_2026-10-05.md` §1 실측.

| 항목 | 값 | 계약에 주는 영향 |
|---|---|---|
| GPU | RTX 5060 Ti 16GB (Blackwell, sm_120) | — |
| 실가용 VRAM | **~13GB** (모니터 연결로 데스크톱이 ~2.8GB 상시 점유) | 연동 단계에서 S1 심판 모델과 대화형 모델을 함께 올릴 수 있는지는 A1 밀도 측정 결과로 정한다 |
| OS | Windows 11 + WSL2 Ubuntu 24.04 (WSL 메모리 16GB) | §6-2 |
| MPS | WSL 드라이버 경로에 `nvidia-cuda-mps-control` **없음** | GPU 공유 방식은 별도 프로세스(시간 분할)·단일 프로세스 다중 모델·multi-LoRA 중에서 |
| 프로세스별 VRAM | NVML이 `Not available in WDDM driver model` 반환 | 테넌트별 VRAM은 표준 도구로 못 얻음 → A1 `ATTRIBUTION.md`의 우회 방식 |
| 전력 | `nvidia-smi power.draw` 동작 | 에너지 = power.draw 샘플 적분 → `energy.joules` |

---

## 7. 프로젝트별 의무 (독립 개발 중에 지킬 것)

### 7-1. A1 SharedGPU — 제공자

| 의무 | 내용 |
|---|---|
| A1-C1 | 게이트웨이가 포트 `8000`에서 OpenAI 호환 API(§2-1)를 제공한다 |
| A1-C2 | 게이트웨이가 `X-Tenant-ID`·`X-Request-ID`를 받아 로그·지표·트레이스에 기록한다 (§3) |
| A1-C3 | 테넌트별 동시 처리 한도·예산을 **설정 파일로** 바꿀 수 있게 한다 (연동 시 S2가 정한 값을 넣기 위해) |
| A1-C4 | 테넌트별 귀속 결과(에너지 J, 처리 토큰 수, 구간)를 **기계가 읽는 형식**으로 내보낸다 — OTel 속성 `energy.joules` 와 Prometheus 지표(라벨 `tenant`) 둘 다. 형식은 A1 `API_SPEC.md`·`ATTRIBUTION.md` |
| A1-C5 | 클라이언트 연결 종료 시 엔진 요청을 중단해 GPU 자리를 회수한다 |
| A1-C6 | `/metrics` 공개, OTLP 전송 (§4) |
| A1-C7 | (연동 단계) 테넌트별 에너지를 집계 창 단위로 S2 `POST /ingest/energy`(포트 8100, 연동용 서비스 키)에 보낼 수 있게 한다. 본문: `{tenant_id, window_start, window_end, energy_joules, tokens, method}` — 형식의 정본은 S2 `API_SPEC.md` |

### 7-2. S1 K-AgentEval — 소비자

| 의무 | 내용 |
|---|---|
| S1-C1 | 로컬 심판·상용 심판 모두 `LLM_BASE_URL`·`LLM_API_KEY`·`LLM_MODEL`로만 호출한다 (심판이 여러 개면 심판별로 같은 세 값 묶음을 설정 파일에 둔다) |
| S1-C2 | 모든 호출에 `X-Tenant-ID: tenant-eval` (또는 심판·작업별 `tenant-eval-*`)과 `X-Request-ID`를 붙인다 |
| S1-C3 | 채점 실행 단위를 OTel 스팬으로 남기고 `tenant.id`·`request.id`·`gen_ai.usage.*`(§4-2)를 붙인다 (§4) |
| S1-C4 | 독립 개발 중 로컬 심판은 S1 자체 환경(예: llama.cpp 서버, 7B Q4/AWQ 또는 3B)으로 띄운다. A1 엔진에 의존하지 않는다 |

### 7-3. S2 AgentLedger — 관측·정책 주체

| 의무 | 내용 |
|---|---|
| S2-C1 | 포트 `8100`에서 API를 제공한다 (형식은 S2 `API_SPEC.md`) |
| S2-C2 | OTLP(§4-1)로 들어오는 트레이스를 받아 `tenant.id` 기준으로 집계한다. S1·A1·관측 대상 에이전트 어느 쪽에서 온 트레이스든 변환 없이 받는다 |
| S2-C3 | 비용을 `usd_per_1k_tokens`·USD로 계산한다. **GPU 비용 입력 칸**(테넌트별 `energy.joules` → 전기요금·감가 환산)을 독립 개발 중에도 두되, 값이 없으면 토큰 비용만 계산한다 |
| S2-C4 | 테넌트별 예산·격리 규칙을 **게이트웨이에 넘길 수 있는 형식**(설정 파일 또는 API 응답)으로 정의한다. 독립 개발 중에는 S2 자체 프록시 또는 관측 대상 에이전트 쪽에서 집행 |
| S2-C5 | 관측 대상 에이전트(사용자 LangGraph 멀티에이전트)의 모델 호출을 `LLM_BASE_URL`로 바꿀 수 있게 둔다 |

### 7-4. 범위 밖 프로젝트 (참고)

| 프로젝트 | 나중에 붙는 방식 |
|---|---|
| A2 MCP-Gate | 포트 `8300`. 툴 호출을 OTel 스팬(`gen_ai.execute_tool.duration`, `tenant.id`)으로 남기면 S2가 같은 수집기로 관측할 수 있다 |
| A3 AirgapStack | A1 `ENV_CHECK.md`에서 확정된 엔진을 오프라인 번들에 넣는다. 선택적으로 S2 관측 구성(수집기·Prometheus)을 번들에 포함 |

---

## 8. 연동 단계의 작업 (셋 모두 완료 후)

**위치 — 사용자 결정 대기**: 현재 로드맵은 연동 단계를 **A2 앞(11~12주)**에 둔다. A2·A3까지 끝낸 뒤로 미룰지는 사용자가 정한다(`PORTFOLIO_PROJECTS.md` §5, §8).

### 8-1. 순서

| 단계 | 연동 | 바뀌는 설정 | 확인할 것 |
|---|---|---|---|
| 1 | 공용 기반 | `llmops-net` 네트워크, 공용 OTLP 수집기, Prometheus 1개 | 세 서비스의 `/metrics`가 한 Prometheus에서 보인다 |
| 2 | **S1 → A1** | S1의 로컬 심판 `LLM_BASE_URL`을 `http://a1-gateway:8000/v1`로. A1에 심판 모델을 `tenant-eval` 전용 인스턴스로 올림 | S1 채점이 A1 경유로 같은 결과 형식을 낸다. S1 일괄 채점(`tenant-eval`)과 대화형 요청(`tenant-a`)을 동시에 걸어 **A1 (나) 간섭 측정의 실부하**로 쓴다 |
| 3 | **S2 → A1** | S2가 A1 게이트웨이·엔진의 OTLP와 귀속 지표를 수신. S2의 테넌트 예산·격리 규칙을 A1 게이트웨이 설정(A1-C3)으로 반영 | 테넌트별 비용 = 토큰 비용 + GPU 몫(`energy.joules` 환산). 예산 초과 요청이 게이트웨이에서 거절된다 |
| 4 | **S1 → S2** | S1의 OTLP 수신처를 공용 수집기로 | S2가 S1 채점 호출을 `tenant-eval`로 집계. 상용 심판의 프롬프트 캐시 적중률·채점 비용을 S2 화면에서 본다 |
| 5 | 결과 정리 | — | `INTEGRATION_REPORT.md` 작성 |

### 8-2. 시퀀스 — S1 → A1 (심판 호출이 A1을 거침)

```mermaid
sequenceDiagram
    participant R as S1 실행기 (s1-runner)
    participant G as A1 게이트웨이 (:8000)
    participant E as A1 엔진 (tenant-eval 전용, :800x)
    participant C as OTLP 수집기 (:4317)
    R->>G: POST /v1/chat/completions<br/>X-Tenant-ID: tenant-eval<br/>X-Request-ID: <uuid>
    G->>G: 테넌트 확인 · 동시 처리 한도 확인
    G->>E: 요청 전달 (헤더 유지)
    E-->>G: 생성 결과 (스트리밍이면 SSE)
    G-->>R: 응답
    G->>C: 스팬 (tenant.id, request.id, 처리 시간)
    R->>C: 채점 실행 스팬 (tenant.id, gen_ai.usage.*)
```

### 8-3. 시퀀스 — S2 → A1 (귀속 결과가 비용 장부로)

```mermaid
sequenceDiagram
    participant N as nvidia-smi power.draw 샘플러 (A1)
    participant G as A1 게이트웨이
    participant A as A1 귀속 계산기
    participant C as OTLP 수집기 / Prometheus
    participant L as S2 API (:8100)
    N->>A: 전력 샘플 (W, 시각)
    G->>A: 테넌트별 처리 토큰 수 · 요청 구간
    A->>A: 에너지 적분 (J) → 테넌트별 배분
    A->>C: energy.joules (테넌트별) · 지표 (라벨 tenant)
    C->>L: 트레이스·지표 수신
    L->>L: 토큰 비용 + GPU 몫 → usd_per_1k_tokens
    L-->>G: 테넌트 예산·격리 규칙 (설정 반영)
```

### 8-4. 시퀀스 — S1 → S2 (채점 비용 관측)

```mermaid
sequenceDiagram
    participant R as S1 실행기
    participant P as 상용 심판 API (또는 A1 게이트웨이)
    participant C as OTLP 수집기
    participant L as S2 API
    R->>P: 채점 요청 (X-Tenant-ID: tenant-eval)
    P-->>R: 채점 결과 · 토큰 사용량
    R->>C: 스팬 (tenant.id=tenant-eval, gen_ai.usage.*, cost.usd 미기재)
    C->>L: 트레이스 전달
    L->>L: 비용 계산 · 캐시 적중률 집계
```

---

## 9. 계약 준수 점검표

연동 단계 시작 전에 각 프로젝트가 스스로 확인하는 항목이다. 테스트 시나리오가 아니라 "계약 값을 지켰는가"의 예/아니오 목록이다.

| # | 항목 | A1 | S1 | S2 |
|---|---|:-:|:-:|:-:|
| K-01 | 모델 호출 주소를 `LLM_BASE_URL`·`LLM_API_KEY`·`LLM_MODEL`로만 받는다 | (부하 생성기) | ☐ | ☐ (관측 대상) |
| K-02 | OpenAI 호환 `/v1/chat/completions`·`/v1/models`를 제공한다 | ☐ | — | — |
| K-03 | 모든 요청에 `X-Tenant-ID`를 붙인다 / 받는다 | ☐ 받음 | ☐ 붙임 | ☐ 붙임(관측 대상) |
| K-04 | `X-Request-ID`를 붙이거나 없으면 생성한다 | ☐ | ☐ | ☐ |
| K-05 | 스팬에 `tenant.id`·`request.id`를 붙인다 | ☐ | ☐ | ☐ |
| K-06 | OTLP 수신처를 환경변수로 바꿀 수 있다 | ☐ | ☐ | ☐ (수신 포트 포함) |
| K-07 | `/metrics`를 공개하고 테넌트 구분 지표에 `tenant` 라벨이 있다 | ☐ | ☐ (API 둘 경우) | ☐ |
| K-08 | 단위가 §5와 같다 (USD/1k tokens, J, W, ms, MiB, UTC ISO-8601) | ☐ | ☐ | ☐ |
| K-09 | 포트가 §6-1과 같다 | ☐ 8000·8001–8009 | ☐ 8200(선택) | ☐ 8100 |
| K-10 | Compose 파일이 외부 네트워크 `llmops-net`에 붙을 수 있다 | ☐ | ☐ | ☐ |
| K-11 | 테넌트별 한도·예산을 설정 파일로 바꿀 수 있다 | ☐ | — | ☐ (규칙 정의) |
| K-12 | 테넌트별 `energy.joules`를 내보낸다 | ☐ | — | ☐ (입력 칸 존재) |
| K-13 | 계약 위반 예외가 있으면 각자 `ARCHITECTURE.md`에 적었다 | ☐ | ☐ | ☐ |

---

## 10. 계약 버전 관리

| 규칙 | 내용 |
|---|---|
| 현재 버전 | **v0** (2026-10-05, 이 문서 초안 v0.1) |
| 변경 절차 | 값 하나라도 바꾸면 버전을 올리고(v0 → v1), 아래 변경 이력에 적고, **세 프로젝트의 `REQUIREMENTS.md`·`ARCHITECTURE.md`·`API_SPEC.md` 중 해당 부분을 같은 커밋에서 함께 고친다** |
| v1 예정 변경 | ① §4-2 보류 해소 시 GenAI 속성 이름을 현행 명세로 재확인 ② §2-3 거절 상태 코드 확정 ③ A1 `ENV_CHECK.md` 결과로 엔진·실행 방식(컨테이너/네이티브) 확정 |
| 독립 개발 중 원칙 | 프로젝트 하나가 계약과 다르게 만들어야 할 사정이 생기면, 그 프로젝트만 바꾸지 말고 이 문서부터 고친다 |

### 변경 이력

| 버전 | 날짜 | 내용 |
|---|---|---|
| v0 | 2026-10-05 | 최초 작성. 모델 호출·테넌트 헤더·OTel·단위·포트·프로젝트별 의무·연동 순서 |
| v0 (정합화) | 2026-10-05 | 프로젝트 문서와 동시 작성 후 맞춤 — 토큰 속성을 임시 `llm.usage.*`에서 리서치에 있는 `gen_ai.usage.*`로 교체, `X-Retry-Of` 헤더 추가(S2), A1-C7 에너지 전송(S2 `/ingest/energy`) 추가, A3 포트 8400 추가. 개발 착수 전이므로 버전은 v0 유지 |

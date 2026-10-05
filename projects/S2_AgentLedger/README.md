# S2 AgentLedger — 에이전트 거버넌스·관측·비용

| 항목 | 내용 |
|---|---|
| 문서명 | README.md (프로젝트 개요·문서 색인) |
| 프로젝트 | S2 AgentLedger (Tier S, `../../PORTFOLIO_PROJECTS.md` §2) |
| 상태 | 초안 v0.1 (2026-10-05) — **설계 문서 단계. 코드 없음** |
| 관련 문서 | 아래 §3 문서 색인 · 상위 `../../PORTFOLIO_PROJECTS.md` · `../../PORTFOLIO_PROJECTS_EXPLAINED.md` · 연동 `../integration/` |

---

## 1. 30초 요약

AI 에이전트의 모든 LLM 호출과 툴 호출을 **관측**하고(OpenTelemetry), **거버넌스 규칙**을 강제하고(비밀정보 가림·최소 권한·감사 로그·재전송 차단·테넌트 격리), 테넌트별 **토큰 1,000개당 비용**을 계산해 예산을 집행하는 시스템이다.

거버넌스 5항목은 오토메타 공고 자격요건 원문 *"보안 기본기 (secret redaction, 최소 권한, audit logging, replay protection, tenant 격리)"* 를 그대로 구현 대상으로 삼았다. 관측(Observability)은 공고 자격요건 5건, 보안·감사·거버넌스는 3~4건에 등장한다 (유효 공고 59건, 2026-10-05 원문 섹션 대조).

## 2. 개발 방식 (2026-10-05 사용자 결정)

- **독립 개발**: 사용자의 기존 LangGraph 멀티에이전트(★★★)를 관측 대상으로 쓰고, 상위 LLM은 OpenAI 호환 주소(`S2_UPSTREAM_BASE_URL`) 하나로 연결한다. 이 단계에서는 **토큰 비용만** 계산한다.
- **연동 단계** (S1·S2·A1 모두 완료 후): 상위 LLM 주소를 A1 게이트웨이(:8000)로 바꾸고, **A1이 보내는 테넌트별 GPU 에너지(J)를 받아 비용에 합산**한다. S1의 채점 호출도 관측한다.
- 일정: 로드맵 6~7주차, 2주 (`../../PORTFOLIO_PROJECTS.md` §5).
- 연동 계약 v0 요약: OpenAI 호환 API(`LLM_BASE_URL`·`LLM_API_KEY`·`LLM_MODEL`) · 헤더 `X-Tenant-ID`·`X-Request-ID` · OTLP 4317/4318 + `gen_ai.*` + `tenant.id`·`request.id`·`cost.usd`·`energy.joules` · 단위 `usd_per_1k_tokens`, J, W, ms, MiB · 포트 S2 8100 (A1 8000~8009, S1 8200, A2 8300, Prometheus 9090).

## 3. 문서 색인

| 문서 | 내용 |
|---|---|
| [REQUIREMENTS.md](REQUIREMENTS.md) | 목적·범위·채용 근거·FR-01~15·NFR-01~08·수용 기준·KPI 추적 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 구성도·구성요소·요청 처리 흐름·배포 구성·환경변수 |
| [API_SPEC.md](API_SPEC.md) | OpenAI 호환 프록시·툴 가드·관리·조회·에너지 수신 API, 오류 코드, SDK |
| [DATA_MODEL.md](DATA_MODEL.md) | PostgreSQL 테이블(테넌트·키·scope·예산·단가·원장·감사 해시 체인·nonce·에너지) |
| [GOVERNANCE_POLICY.md](GOVERNANCE_POLICY.md) | 거버넌스 5항목 + 예산 집행 규칙 |
| [THREAT_MODEL.md](THREAT_MODEL.md) | STRIDE 위협 17개와 대응, 남는 위험 |
| [TELEMETRY_SPEC.md](TELEMETRY_SPEC.md) | OTel 속성·지표, S2 고유 지표, 대시보드, **SLO·알림 규칙**(99.9%/30일, 번레이트) |
| [COST_MODEL.md](COST_MODEL.md) | 토큰 비용·캐시 할인·GPU 에너지·감가상각 식, 예산 판정 |
| [BASELINE.md](BASELINE.md) | 측정 환경·측정 항목·기준값 (미측정) |
| [RESULTS.md](RESULTS.md) | KPI·수용 기준 결과 (작성 전) |
| [RETROSPECTIVE.md](RETROSPECTIVE.md) | 회고 (작성 전) |
| [ADR/ADR-0001](ADR/ADR-0001-observability-backend.md) | Langfuse(MIT) 선택, Arize Phoenix(ELv2) 제외 |
| [ADR/ADR-0002](ADR/ADR-0002-otel-genai-semconv.md) | OTel GenAI semconv로 통일 |
| [ADR/ADR-0003](ADR/ADR-0003-power-via-nvidia-smi.md) | DCGM 대신 nvidia-smi power.draw (A1 담당, 연동 단계 적용) |
| [ADR/ADR-0004](ADR/ADR-0004-independent-dev-openai-compatible.md) | 독립 개발 + OpenAI 호환 주소 하나 |
| [ADR/ADR-0005](ADR/ADR-0005-dual-enforcement-points.md) | 집행 지점 이중화(프록시 + SDK 가드) |

사용자 결정으로 제외한 문서: 일정·작업 분해, 위험 관리, 테스트 계획서·결과서, 운영 문서(런북·설치/운영 매뉴얼). SLO는 별도 문서가 아니라 S2가 구현하는 기능 명세로 `TELEMETRY_SPEC.md` §6에 둔다.

## 4. KPI

| KPI | 요구사항 | 결과 |
|---|---|---|
| 테넌트별 $/1k tokens | FR-10 (+FR-11 연동 단계) | 미측정 |
| 캐시 히트율 | FR-15 | 미측정 |
| 토큰 예산 초과 차단율 | FR-08 | 미측정 |
| 감사로그 누락 0건 (장애 주입) | FR-05 | 미측정 |
| secret 유출 0건 (fuzz) | FR-03 | 미측정 |
| 번레이트 알림 정확도 | FR-12 | 미측정 |

## 5. 실행 환경

RTX 5060 Ti 16GB(실가용 ~13GB, S2는 GPU 미사용) · Windows 11 + WSL2 Ubuntu 24.04(메모리 16GB) · Python 3.12 · FastAPI · Docker Compose · PostgreSQL · OTel Collector · Langfuse · Prometheus · Grafana. 실행 방법은 코드 작성 후 추가한다.

---

## 보류 목록 (웹 리서치 필요)

문서 작성 단계에서는 웹 리서치를 하지 않았다. 아래 항목은 착수 전 또는 해당 기능 구현 전에 확인한다. 같은 내용이 여러 문서에 나오면 한 줄로 묶었다.

| # | 확인할 내용 | 나오는 문서 | 영향 |
|---|---|---|---|
| H-01 | Langfuse v4 자가 호스팅의 필수 부속 구성요소·최소 메모리·OTLP 수신 방식 (WSL 16GB 안에 들어가는가) | ADR-0001, ARCHITECTURE §3·§5 | 들어가지 않으면 Opik으로 교체 |
| H-02 | OTel GenAI semconv 현행 안정화 상태와 속성 이름(캐시 토큰·요청 모델 속성), OpenLLMetry·Langfuse v4가 실제 내보내는 이름과의 차이 | ADR-0002, TELEMETRY_SPEC §3 | Collector 변환 규칙 필요 여부 |
| H-03 | `nvidia-smi` power.draw 값의 갱신 주기·평균화 방식, 샘플링 주기 기준 | ADR-0003 | 연동 단계 에너지 정확도 (A1과 공동) |
| H-04 | vLLM·SGLang·llama.cpp server의 OpenAI 호환 응답에서 사용량·캐시 토큰 필드 | ADR-0004 | 원장 기록(FR-10) |
| H-05 | 현행 OpenAI API의 최대 출력 토큰 필드 이름과 사용량 응답의 캐시 토큰 필드 이름 | API_SPEC §2 | 예산 사전 검사·원장 |
| H-06 | 스트리밍 응답에 사용량을 포함시키는 요청 옵션 이름과 로컬 엔진 지원 여부 | ARCHITECTURE §4-1 | 스트리밍 원장 기록 |
| H-07 | OpenLLMetry 최신 버전의 LangGraph 자동 계측 방법, Langfuse v4 `@observe`와 병용 시 스팬 중복 | API_SPEC §8 | s2-sdk 설계 |
| H-08 | 사용할 상위 API 모델의 현재 토큰 단가 | COST_MODEL §2, DATA_MODEL §3-5, REQUIREMENTS §8 | 비용 값 |
| H-09 | OpenAI 외 제공자(Anthropic·Google 등)의 캐시 단가 배수 | COST_MODEL §2 | 다른 제공자 사용 시 |
| H-10 | 적용할 전기요금 단가(가정용·산업용, 누진 여부) | COST_MODEL §3 | 연동 단계 GPU 비용 |
| H-11 | 상위 모델의 공식 토크나이저, 로컬 엔진 토큰화 엔드포인트 | COST_MODEL §4 | 예산 사전 검사 정확도 |
| H-12 | PostgreSQL 행 수준 보안(RLS) 동작·성능 — 테넌트 격리를 DB에서 강제할지 | DATA_MODEL §1 | 격리 구현 방식 (ADR 추가 예정) |
| H-13 | API 키 해시 알고리즘 권고 (일반 해시 vs 키 유도 함수) | DATA_MODEL §3-2 | 키 저장 |
| H-14 | 감사 해시 체인의 해시 알고리즘과 JSON 정규화 방식 | DATA_MODEL §3-7 | 감사 검증 재현성 |
| H-15 | 주민등록번호 검증 숫자 규칙의 현행 유효성, 주요 LLM 제공자 API 키 형식 | GOVERNANCE_POLICY §2-1 | secret redaction 패턴 |
| H-16 | Langfuse v4의 프로젝트·조직 단위 접근 제어 | GOVERNANCE_POLICY §6 | 추적 데이터 테넌트 격리 |
| H-17 | Google SRE Workbook 다중 창·다중 번레이트 알림 원문 (리서치의 "1h@14.4x + 5m@6x"가 원문과 같은지), 느린 소진 창·배율 | TELEMETRY_SPEC §6-2 | 알림 규칙 값 확정 |
| H-18 | Grafana·Langfuse 기본 인증 설정 | THREAT_MODEL T-11 | 화면 무단 접근 방지 |

## 6. 리서치 출처 (저장소 내부, 웹 아님)

| 내용 | 파일 (신뢰 등급) |
|---|---|
| 캐시 단가 배수 0.1x / 1.25x, LLM-as-judge 캐시 히트율 ~70% | `P5_streaming/research_v2_openai_prompt_cache_websocket.json` (CURRENT) |
| SLO 99.9%/30일 = 43분, 번레이트 14.4x·6x | `P6_integration/research_load_testing.json` (PARTIALLY_SUPERSEDED — 해당 항목 대체 목록에 없음) |
| GenAI semconv 지표 이름, DCGM 전력 적분 → $/1k tokens 레시피 | `P4_mlops/research_observability.json` (PARTIALLY_SUPERSEDED — 해당 항목 대체 목록에 없음) |
| DCGM time-slicing 귀속 불가 | `P4_mlops/research_kubernetes_gpu.json` (PARTIALLY_SUPERSEDED) |
| Langfuse v4.47.0 MIT, OTel 기반 SDK, v2 API 폐기 | `P4_mlops/research_v2_helicone_langfuse_v447.json` (CURRENT) |
| Langfuse·Opik·Phoenix 라이선스·별 수, ELv2 경고 | `P3_evaluation/research_langsmith_langfuse.json` (PARTIALLY_SUPERSEDED) |
| OpenLLMetry 0.62.4 (Apache-2.0) | `P6_integration/research_v3_quantconfig_karpenter_ebpf.json` (CURRENT) |
| RunPod RTX 4090 $0.34/hr, 5090 $0.69/hr | `P4_mlops/research_v2_serverless_gpu_modal_replicate.json` (CURRENT) |
| 이 PC 실측 (WDDM NVML N/A, power.draw 동작) | `../../INVESTIGATION_2026-10-05.md` §1 |
| 채용 공고 원문·섹션 | `../../job_market_analysis/jd_backups/`, `../../PORTFOLIO_PROJECTS.md` §2 S2 |

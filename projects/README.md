# 포트폴리오 프로젝트 문서

**상태**: 초안 v0.1 (2026-10-05) — 개발 착수 전 문서 일체
**정본 계획서**: `../PORTFOLIO_PROJECTS.md` v2 (판정 근거 해설: `../PORTFOLIO_PROJECTS_EXPLAINED.md`)

---

## 1. 디렉토리

| 디렉토리 | 프로젝트 | 등급 | 한 줄 |
|---|---|---|---|
| `A1_SharedGPU/` | SharedGPU | A | RTX 5060 Ti 16GB 한 장을 여러 테넌트가 나눠 쓸 때의 밀도·간섭·귀속 |
| `S2_AgentLedger/` | AgentLedger | S | 에이전트 거버넌스(권한·감사·테넌트 격리)·관측·비용 |
| `S1_K-AgentEval/` | K-AgentEval | S | 채점 LLM을 먼저 검증하는 한국어 에이전트 평가 하네스 |
| `A2_MCP-Gate/` | MCP-Gate | A | 세션·재개·인증·관측을 갖춘 실서비스용 MCP 서버 |
| `A3_AirgapStack/` | AirgapStack | A | 인터넷 없는 환경용 LLM 플랫폼 설치 번들 + 제안서 |
| `integration/` | 연동 (S1·S2·A1) | — | 세 프로젝트를 개발 후 연결하기 위한 약속과 결과 |

## 2. 진행 순서 (2026-10-05 확정)

A1 환경 검증(2~3일) → A1 서빙 기반(1~2주) → S1(3주) → S2(2주) → A1 완성(3주) → **S1·S2·A1 연동(1~2주)** → A2(3주) → A3(3주). 총 ~18주.

**S1·S2·A1은 서로 독립적으로 개발**하고, 셋 모두 완료된 뒤 연동한다. 독립 개발 중에도 나중에 설정 변경만으로 연결되도록 `integration/INTEGRATION_CONTRACT.md`의 약속을 모든 프로젝트가 따른다.

| 약속 (요약) | 값 |
|---|---|
| 모델 호출 | OpenAI 호환 API · 환경변수 `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` |
| 테넌트 식별 | 헤더 `X-Tenant-ID`, 요청 식별 `X-Request-ID` → OTel 속성 `tenant.id`, `request.id` |
| 관측 | OpenTelemetry OTLP(4317/4318) · `gen_ai.*` · Prometheus `/metrics` |
| 단위 | `usd_per_1k_tokens` · J · W · ms · MiB |
| 포트 | A1 게이트웨이 8000 · A1 엔진 8001–8009 · S2 8100 · S1 8200 · A2 8300 · Prometheus 9090 |
| 기반 | Python 3.12 · FastAPI · Docker Compose (WSL2 Ubuntu 24.04) |

## 3. 문서 구성

| 구분 | 문서 |
|---|---|
| 공통 (각 프로젝트) | `README` · `REQUIREMENTS`(요구사항 명세) · `ARCHITECTURE`(아키텍처 설계) · `ADR/`(설계 결정 기록) · `BASELINE`(측정 조건·기준값) · `RESULTS`(결과) · `RETROSPECTIVE`(회고) |
| A1 | `API_SPEC` · `ENV_CHECK` · `EXPERIMENT_PLAN` · `ATTRIBUTION` · `MIG_COMPARISON`(선택, 사용자 결정 대기) |
| S2 | `API_SPEC` · `DATA_MODEL` · `GOVERNANCE_POLICY` · `THREAT_MODEL` · `TELEMETRY_SPEC`(SLO·알림 규칙 포함) · `COST_MODEL` |
| S1 | `EVAL_PROTOCOL` · `DATASET_CARD` · `JUDGE_REPORT` · `COST` |
| A2 | `API_SPEC` · `PROTOCOL_COMPLIANCE` · `SECURITY` · `KOREAN_STREAMING` |
| A3 | `SUPPLY_CHAIN` · `PROPOSAL`(기술 제안서) · `PRESENTATION`(C-Level 10장) · `ROI` · 요구사항정의서는 SI 표준 형식 |
| 연동 | `INTEGRATION_CONTRACT` · `INTEGRATION_REPORT` |

**제외한 문서 (사용자 결정 2026-10-05)**: 일정·작업 분해(WBS), 위험 관리, 테스트 계획서·결과서, 운영 문서(런북, 설치·운영 매뉴얼).

## 4. 작성 규칙

- **웹 리서치 없이 작성했다.** 근거는 저장소의 리서치 파일(`../DATA_INDEX.json` 신뢰 등급 준수)과 `../INVESTIGATION_2026-10-05.md`의 실측뿐이다.
- 웹 확인이 필요한 곳은 본문에 `⏸ 보류(웹 리서치 필요)`로 표시하고, 각 프로젝트 `README.md`의 **보류 목록**에 모았다. 나중에 웹 리서치로 일괄 해소한다.
- **결과 문서(`RESULTS`·`BASELINE` 값·`JUDGE_REPORT`·`ENV_CHECK` 결과·`RETROSPECTIVE`)는 틀만 있다.** 수치는 전부 `미측정`이며, 측정 전에 숫자를 쓰지 않는다.
- 리서치 수치는 출처 파일과 신뢰 등급을 단다. 추론은 **(추론)**, 리서치에 없는 것은 **(리서치 없음)**.
- 채용공고 인용은 원문의 실제 섹션(자격요건 / 우대 / 주요업무)과 사용자에게 걸리는 조건(⛔ 게이트)을 함께 적는다.

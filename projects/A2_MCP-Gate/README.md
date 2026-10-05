# A2 MCP-Gate — MCP Streamable HTTP 프로덕션 게이트웨이

| 항목 | 내용 |
|---|---|
| 문서명 | README (프로젝트 개요·문서 색인·보류 목록) |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) — **설계 문서 단계. 코드·측정 없음** |
| 관련 문서 | 상위 계획 `../../PORTFOLIO_PROJECTS.md` §3 A2, §5 · 해설 `../../PORTFOLIO_PROJECTS_EXPLAINED.md` · 조사 근거 `../../INVESTIGATION_2026-10-05.md` |

> **한 줄**: stdio 예제 서버가 아니라, 세션·재개·인증·관측과 한국어 경계 처리를 갖춘 프로덕션 MCP 원격 전송 계층.

---

## 1. 무엇을 만드나

MCP(Model Context Protocol)는 AI 에이전트가 외부 도구·데이터를 쓰도록 연결하는 표준 규약이다. 흔한 예제는 한 컴퓨터 안에서 자식 프로세스로 띄우는 stdio 방식이다. 이 프로젝트는 여러 사용자가 네트워크로 접속하는 **Streamable HTTP** 방식을 실서비스 수준으로 구현한다.

| 기능 | 요구사항 |
|---|---|
| 단일 `/mcp` 엔드포인트 (POST + GET SSE + DELETE), 콘텐츠 협상 | FR-01, FR-02 |
| `Mcp-Session-Id` 세션 수명주기, `MCP-Protocol-Version` 협상 | FR-03, FR-04 |
| 스트림별 `Last-Event-ID` 재개 (Redis TTL 보관) | FR-05, FR-06 |
| 진행 알림, 연결 끊김 ≠ 취소 | FR-07 |
| OAuth 2.1 + 동적 클라이언트 등록, Origin 검증 | FR-08, FR-09 |
| 🇰🇷 한글이 SSE 조각 경계에서 깨지지 않는 버퍼 | FR-10 |
| 🇰🇷 개인정보가 조각 경계에 걸쳐 마스킹을 피하지 못하게 하는 슬라이딩 윈도우 | FR-11 |
| 관측 지표 5종 + OpenTelemetry 추적 | FR-12 |
| 테넌트 식별 (연동 계약 v0) | FR-13 |

## 2. 왜 이 프로젝트인가 (요약)

- **시장**: MCP 자격요건은 1건(신입 공고)뿐이다. 대신 매칭 점수 1위 **알프레드**(95.0)와 3위 **마드라스체크**(94.4)의 주요업무에 MCP 서버 개발이 있다. 마드라스체크는 자격요건에 *"인증·권한 체계(OAuth 등)에 대한 이해"*도 적었다. 상세는 `REQUIREMENTS.md` §3.
- **자산**: Figma 플러그인 연동 MCP 서버를 직접 만든 경험이 있다(★★★).
- **공백**: 리서치 전체에 기록이 없는 세 가지가 있다.
  - 서버 측 스트림별 재개 구현
  - 한국어 SSE 경계 깨짐
  - PII 경계 누출

## 3. 문서 색인

| 문서 | 내용 |
|---|---|
| `REQUIREMENTS.md` | 목적·범위·이해관계자(채용 근거)·FR/NFR·수용 기준·KPI 추적 |
| `ARCHITECTURE.md` | 구성도·구성요소·데이터 흐름(초기화/진행/재개/취소/필터)·배포·연동 계약 준수 |
| `API_SPEC.md` | 엔드포인트·헤더·상태 코드·SSE 이벤트 형식·재개 동작·도구·지표·환경변수 |
| `PROTOCOL_COMPLIANCE.md` | MCP 사양(2025-06-18) 규정별 준수 체크리스트 |
| `SECURITY.md` | 위협·통제(C-01~C-13)·인가 흐름·테넌트 격리 |
| `KOREAN_STREAMING.md` | 한글 경계·PII 경계 문제 정의·설계·검증 방법·지연 트레이드오프 |
| `BASELINE.md` | 측정 환경·부하 생성기·측정 항목 M-01~M-08 (전부 미측정) |
| `RESULTS.md` | 결과 보고서 템플릿 |
| `RETROSPECTIVE.md` | 회고 템플릿 |
| `ADR/` | 설계 결정 기록 7건 (아래) |

| ADR | 제목 | 상태 |
|---|---|---|
| ADR-0001 | SSE는 FastAPI 네이티브 `EventSourceResponse` (sse_starlette 미사용) | 채택 |
| ADR-0002 | 스트림별 이벤트 로그를 Redis TTL로 저장 | 채택 (배포판 보류) |
| ADR-0003 | 연결 끊김 ≠ 취소, CancelledNotification만 취소 | 채택 |
| ADR-0004 | ASGI 서버 uvicorn[standard], "Granian RSGI 도입" 주장 기각 | 채택 |
| ADR-0005 | MCP Python SDK v2 활용 범위 vs 자체 전송 구현 | 제안 (보류 확인 후) |
| ADR-0006 | 인가 서버 배치 | 제안 (보류 확인 후) |
| ADR-0007 | B3 StreamGate 부품 흡수 | **사용자 결정 대기** |

이 프로젝트에서 작성하지 않는 문서(사용자 결정 2026-10-05): 일정·작업 분해, 위험 관리, 테스트 계획서·결과서, 운영 문서.

## 4. 실행 전제 (예정)

| 항목 | 값 |
|---|---|
| 환경 | Windows 11 + WSL2 Ubuntu 24.04, Docker Compose. GPU 불필요 |
| 스택 | Python 3.12 · FastAPI ≥ 0.135.0 · uvicorn[standard] · Redis · OpenTelemetry Collector · Prometheus |
| 포트 | A2 MCP 서버 8300 · OTLP 4317/4318 · Prometheus 9090 |
| 계획 기간 | 3주 (`../../PORTFOLIO_PROJECTS.md` §5, 13~15주차) |

## 5. 다른 프로젝트와의 관계

- A2는 독립 개발한다. **S1·S2·A1 연동 단계의 대상이 아니다.**
- 연동 계약 v0(`../../PORTFOLIO_PROJECTS.md` §5-1)을 지켜 나중에 선택적으로 붙일 수 있게 한다.
  - S2가 OTLP로 MCP 도구 호출을 관측한다.
  - 도구가 `LLM_BASE_URL`로 A1 게이트웨이(8000)를 호출한다.
- B3 StreamGate의 SSE·재개·취소 부품을 흡수할지는 사용자 결정 대기다(ADR-0007).

---

## 보류 목록 (웹 리서치 필요)

이 문서들은 웹 조사 없이 저장소 리서치만으로 작성했다. 아래는 **착수 전에 공식 문서로 확인**해야 하는 항목이다. 본문에서는 `⏸ 보류(웹 리서치 필요)` 또는 `⏸ B-xx`로 표시했다.

| ID | 확인할 것 | 영향 문서 |
|---|---|---|
| B-01 | MCP **2026-07-28** 개정판에서 Streamable HTTP 전송·세션·재개·인가 규정이 2025-06-18 대비 바뀐 점. 재개 불가(TTL 만료) 시 규정된 응답이 있는지 | PROTOCOL_COMPLIANCE, REQUIREMENTS, API_SPEC §7, ADR-0002 |
| B-02 | `MCP-Protocol-Version`으로 지원할 버전 목록, 헤더 누락 시 기본값(2025-03-26 가정)이 최신 개정에서도 유효한지 | REQUIREMENTS FR-04, API_SPEC §3, PROTOCOL_COMPLIANCE §3 |
| B-03 | JSON-RPC 메서드·알림의 정확한 이름(예: CancelledNotification, progress), 필드, 오류 코드, SSE `event` 이름 규칙 — 공식 스키마(`schema.ts`) 대조 | API_SPEC, PROTOCOL_COMPLIANCE §5, ADR-0003 |
| B-04 | MCP 인가 규정: 탐색 경로(보호 자원 메타데이터 등 추가 여부), DCR 엔드포인트, 토큰 audience 검증, PKCE 요구. 기성 인가 서버 후보·라이선스 | REQUIREMENTS FR-08, API_SPEC §2, SECURITY §3, ADR-0006 |
| B-05 | MCP Python SDK v2 Streamable HTTP 전송이 이벤트 저장소 교체·출력 가로채기(필터)를 지원하는지와 그 API | ADR-0005, ADR-0002, ARCHITECTURE §2 |
| B-06 | SDK v2 서버를 FastAPI/ASGI 앱에 마운트하는 공식 방법 | ADR-0005 |
| B-07 | FastAPI `EventSourceResponse`의 ping 간격·메시지 조정 파라미터 이름과 기본값 (`INTEGRATION_MAP.md` §0.1 미검증 항목) | ADR-0001, API_SPEC §6 |
| B-08 | OpenTelemetry semconv의 MCP 관련 속성 이름(리서치는 "MCP conventions" 존재만 기록)과 GenAI 속성(`gen_ai.*`) 정확한 이름. `mcp.session.id`를 자체 정의할지 표준 이름이 있는지 | REQUIREMENTS FR-12, ARCHITECTURE §5 |
| B-09 | OpenLLMetry 0.62.4의 MCP 자동 계측이 서버 측(Streamable HTTP 서버) span을 만드는지, 클라이언트 측만인지 | ARCHITECTURE §2 |
| B-10 | Envoy v1.39.x의 MCP 필터·MCP router·MCP JSON REST Bridge 현재 상태와 설정 형식 | ARCHITECTURE §6 |
| B-11 | MCP Inspector 현재 버전의 Streamable HTTP 세션·재개 테스트 지원 범위 | PROTOCOL_COMPLIANCE §9, REQUIREMENTS §8 |
| B-12 | 한글 문자소 경계 판정 방법: 표준 라이브러리(`unicodedata`)만으로 충분한지, UAX #29 지원 외부 모듈의 현재 지원 범위 | KOREAN_STREAMING §2-2 |
| B-13 | 대상 모델 토크나이저와 서빙 엔진(vLLM·llama.cpp 등)이 스트리밍 응답에서 불완전 UTF-8 바이트를 실제로 내보내는지 | KOREAN_STREAMING §2-1 |
| B-14 | Playwright MCP 최신 버전의 Streamable HTTP 지원과 E2E 활용 방법 | ARCHITECTURE §6 |
| B-15 | 주요 MCP 클라이언트(Claude Desktop, Cursor, Cline 등)가 2024-11-05 레거시 HTTP+SSE 전송을 아직 요구하는지 | REQUIREMENTS §2-2, PROTOCOL_COMPLIANCE §8 |
| B-16 | Redis와 호환 대안(예: Valkey)의 현재 버전·라이선스 조건 | ADR-0002, ARCHITECTURE §2 |
| B-17 | 국내 개인정보 범주·표기 형식: 주민등록번호 형식 규칙(검증 숫자 사용 여부), 외국인등록번호 포함 여부, 개인정보보호법상 마스킹 대상 범위 | KOREAN_STREAMING §3-2, REQUIREMENTS §8 |

**보류 17건.**

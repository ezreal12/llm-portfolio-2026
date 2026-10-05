# 보안 설계 (SECURITY)

| 항목 | 내용 |
|---|---|
| 문서명 | 보안 설계 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` (FR-08, FR-09, FR-11, FR-13, NFR-04) · `API_SPEC.md` · `PROTOCOL_COMPLIANCE.md` §6~7 · `KOREAN_STREAMING.md` |

근거: MCP 사양 보안 규정은 `P5_streaming/research_v2_mcp_streamable_http.json`(CURRENT). 그 밖의 위협과 통제는 일반 웹 보안 원칙에서 끌어낸 설계로, 각 항목에 **(추론)**을 표시했다.

---

## 1. 보호 대상

| 자산 | 내용 |
|---|---|
| 접근 토큰 | OAuth 2.1 bearer 토큰 |
| 세션 | `Mcp-Session-Id`와 그에 묶인 진행 중 도구 작업·이벤트 로그 |
| 도구 결과 | 도구가 읽은 내부 데이터(`doc_search`), LLM 생성문 |
| 개인정보 | 생성문·도구 결과 안의 PII (FR-11) |
| 이벤트 로그 | 재개용으로 Redis에 보관하는 SSE 이벤트 |

## 2. 위협과 통제

| ID | 위협 | 통제 | 근거 / 요구사항 |
|---|---|---|---|
| **C-01** | **DNS rebinding** — 악성 웹페이지가 브라우저를 통해 로컬 MCP 서버(127.0.0.1)에 요청 | 모든 연결의 `Origin` 허용 목록 검사(불일치 403). 로컬은 127.0.0.1 바인딩 | 사양 MUST/SHOULD. FR-09 |
| **C-02** | 인증 없는 접근 | 비로컬 요청은 전부 bearer 토큰 필수. `MCP_DEV_NO_AUTH`는 127.0.0.1 바인딩일 때만 기동 허용 | 사양 SHOULD. FR-08 |
| **C-03** | Origin 검증만 믿는 설계 | Origin은 브라우저 출처 차단용일 뿐이며 인증을 대신하지 않는다 | 리서치: *"Never rely on Origin alone for security"*. FR-08 |
| **C-04** | 세션 id 추측·탈취 | 암호학적 난수로 생성(사양 MUST). 세션을 생성한 토큰의 테넌트에 묶고, 다른 테넌트가 쓰면 404(존재 여부 비노출) | FR-03, FR-13 (추론: 404로 응답하는 이유는 세션 존재 여부를 알리지 않기 위함) |
| **C-05** | 재개를 이용한 타 스트림 데이터 열람 | `Last-Event-ID`의 스트림이 요청 세션 소속인지 확인. 다른 스트림 이벤트는 재전송하지 않음 | 사양 패턴. FR-05 AC-05b |
| **C-06** | 이벤트 로그 장기 보관으로 인한 노출 | 이벤트 TTL. 로그에는 PII 마스킹 **후** 값만 기록 | NFR-03, `ARCHITECTURE.md` §3-5 |
| **C-07** | 토큰·비밀값의 로그·추적 유출 | 로그·span에서 `Authorization` 헤더와 비밀값 제거(redaction) | (추론). S2 AgentLedger의 secret redaction 정책과 같은 기준을 쓰도록 연동 계약에 맞춘다 |
| **C-08** | 세션·테넌트 단위 과다 요청 | 세션·테넌트별 요청 한도(429). 열린 SSE 스트림 수 상한 | 리서치: *"Front Streamable HTTP servers with an HTTP-aware gateway that can rate-limit per session id"* |
| **C-09** | 도구 권한 남용 | 토큰 scope로 도구별 호출 권한 제한(예: `doc_search`만 허용된 클라이언트) | (추론). FR-08 |
| **C-10** | 도구를 통한 내부망 요청 위조(SSRF) | 시연 도구는 외부 URL을 받지 않는다. `LLM_BASE_URL`은 환경변수로만 설정 | (추론) |
| **C-11** | 평문 전송 | 운영 환경 HTTPS + HSTS. 로컬 시연은 127.0.0.1 한정 | 사양 권장 패턴. NFR-04 |
| **C-12** | 미지원 프로토콜 버전을 이용한 우회 | 미지원 버전 400 | 사양 MUST. FR-04 |
| **C-13** | 스트림 경계에 걸친 PII 누출 | 슬라이딩 윈도우 + 미리보기 마스킹 | FR-11, `KOREAN_STREAMING.md` §3 |

## 3. 인가 흐름 (개요)

```
클라이언트 → GET /.well-known/oauth-authorization-server  (탐색)
클라이언트 → DCR 등록 → client_id 발급
클라이언트 → 인가 코드 흐름(OAuth 2.1) → access_token
클라이언트 → POST /mcp (Authorization: Bearer …)
서버 → 토큰 검증(서명·만료·scope) → client_id → 테넌트 매핑
```

> ⏸ 보류(웹 리서치 필요): [B-04] 2026-07-28 개정판 기준 탐색 경로, DCR 엔드포인트, audience 검증, PKCE 요구 여부. 인가 서버를 별도 프로세스로 둘지 앱 안에 둘지는 ADR-0006.

## 4. 테넌트 격리 (연동 계약 v0)

| 규칙 | 내용 |
|---|---|
| 테넌트 결정 | 1순위: 검증된 토큰의 client_id → 테넌트 매핑표. 2순위: 신뢰된 앞단(예: 나중의 A1 게이트웨이·Envoy)이 보낸 `X-Tenant-ID` — 1순위와 다르면 403 |
| 세션 소속 | 세션은 생성 테넌트에 고정 |
| 관측 | span·로그·지표에 `tenant.id`, `request.id` 기록 |
| 하위 호출 | LLM 호출 시 `X-Tenant-ID`, `X-Request-ID` 전달 |

## 5. 비범위

- 프롬프트 인젝션(도구 결과에 섞인 지시문) 방어: 이 프로젝트의 차별점이 아니다. 도구 결과를 그대로 전달한다는 사실만 문서화한다 (추론).
- 인가 서버 자체의 보안 강화(키 회전 등): 시연 범위에서는 최소 구현.

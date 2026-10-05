# 거버넌스 정책 — S2 AgentLedger

| 항목 | 내용 |
|---|---|
| 문서명 | GOVERNANCE_POLICY.md (거버넌스 정책 명세) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | [REQUIREMENTS.md](REQUIREMENTS.md) FR-03~FR-08 · [THREAT_MODEL.md](THREAT_MODEL.md) · [DATA_MODEL.md](DATA_MODEL.md) · [API_SPEC.md](API_SPEC.md) |

이 문서는 S2가 **강제하는 규칙**을 정의한다. 5개 핵심 항목은 오토메타 공고 자격요건 원문 *"보안 기본기 (secret redaction, 최소 권한, audit logging, replay protection, tenant 격리)"* 의 순서와 이름을 그대로 따른다.

---

## 1. 정책 요약

| # | 항목 | 한 줄 정의 | 집행 지점 | 요구사항 |
|---|---|---|---|---|
| G1 | **secret redaction** | 저장·내보내기 전에 비밀정보를 가린다 | Redactor (프록시 로그, 감사, OTel 내보내기) | FR-03 |
| G2 | **최소 권한** | 테넌트·에이전트별로 허용된 툴만 실행된다. 기본 거부 | s2-sdk 툴 가드 + 정책 엔진 | FR-04 |
| G3 | **audit logging** | 판정·사건을 추가 전용 해시 체인 로그에 남긴다 | 감사 기록기 | FR-05 |
| G4 | **replay protection** | 같은 요청의 재전송과 오래된 요청을 거부한다 | 정책 엔진 + `nonces` | FR-06 |
| G5 | **tenant 격리** | 키·예산·원장·감사·정책을 테넌트 단위로 분리한다 | 인증·모든 조회 경로·DB | FR-07 |
| G6 | 예산 집행 (보조) | 토큰·USD 한도 초과 요청을 전달 전에 차단한다 | 정책 엔진 + `budgets` | FR-08 |

## 2. G1 — secret redaction

### 2-1. 가리는 대상

| 분류 | 예 | 탐지 방식 |
|---|---|---|
| 자격 증명 | API 키(`sk-…` 형태 등), Bearer 토큰, 비밀번호 필드 값 | 정규식 + 필드 이름(`password`, `api_key`, `authorization` 등) |
| 한국 개인정보 | 주민등록번호, 휴대전화번호 | 정규식 (주민번호는 형식 + 검증 숫자) **(추론)** |
| 금융 | 카드번호 | 정규식 + 검증 숫자(Luhn) **(추론)** |
| 일반 | 이메일 | 정규식 |

> ⏸ 보류(웹 리서치 필요): 주민등록번호 검증 숫자 규칙의 현행 유효성(발급 체계 변경 여부), 주요 LLM 제공자 API 키 형식 목록.

### 2-2. 가림 형식

`[REDACTED:<분류>:<원문 해시 앞 8자>]` — 같은 값이 여러 번 나왔는지는 해시 접두로 추적할 수 있고, 원문은 복원할 수 없다.

### 2-3. 적용 지점

1. 프록시 로그(요청·응답 본문 사본)
2. 감사 레코드의 `detail`
3. OTel 스팬 속성·이벤트 (Collector로 내보내기 전, 에이전트 프로세스 안의 s2-sdk에서)
4. 툴 인자 사본(`args_redacted`)

상위 LLM으로 전달하는 **요청 본문 자체는 가리지 않는다** — 에이전트 기능을 바꾸지 않기 위해서다. 상위로 비밀정보를 보내지 않는 정책은 범위 밖이다 **(설계 결정 — 필요하면 차단 모드를 ADR로 추가)**.

### 2-4. 검증 (KPI: secret 유출 0건)

비밀정보 표본을 요청·툴 인자·응답에 섞어 넣고, PostgreSQL 덤프·Langfuse·Prometheus·로그 파일 전체에서 원문 문자열을 검색해 0건인지 확인한다. 결과는 [RESULTS.md](RESULTS.md)에 기록.

## 3. G2 — 최소 권한

| 규칙 | 내용 |
|---|---|
| 기본 거부 | `tool_scopes`에 `(tenant, agent, tool)` 행이 없으면 거부 |
| 판정 시점 | 툴 함수 실행 **직전** (s2-sdk `@guarded_tool`) |
| 판정 실패 시 | 판정 API에 연결할 수 없으면 거부 (fail-closed) |
| 기록 | 허용·거부 모두 감사 레코드(`tool.allow` / `tool.deny`) |
| 변경 | 관리 API로만, 변경 자체도 감사 레코드(`admin.tool_scopes`) |

데모 정책 예 (값은 데모용 설정):

| tenant | agent | 허용 툴 |
|---|---|---|
| `tenant-a` | `researcher` | `web_search`, `read_doc` |
| `tenant-a` | `writer` | `read_doc` |
| `tenant-b` | `researcher` | `read_doc` |

관측 대상 LangGraph 에이전트의 실제 툴 이름은 착수 시 코드에서 확인해 채운다.

## 4. G3 — audit logging

| 규칙 | 내용 |
|---|---|
| 기록 대상 | 인증 실패·불일치, 재전송 거부, 예산 거부, 툴 허용·거부, LLM 요청(요약), 관리 변경, 에너지 수신 |
| 추가 전용 | 애플리케이션 DB 역할에 UPDATE·DELETE 권한 없음 |
| 해시 체인 | `record_hash = hash(prev_hash ‖ 정규화된 내용)` — [DATA_MODEL.md](DATA_MODEL.md) §3-7 |
| 쓰기 순서 | 판정 결과를 응답하기 **전에** 감사 레코드를 커밋한다. 감사 쓰기가 실패하면 요청도 실패시킨다 (fail-closed) |
| 검증 | `GET /tenants/{id}/audit/verify` — 체인을 다시 계산해 처음 깨진 레코드 id 반환 |

KPI(감사로그 누락 0건)는 "응답 전 커밋" 규칙으로 보장하고, 프로세스 강제 종료를 섞은 부하로 검증한다: 클라이언트가 받은 모든 응답의 `audit_id`가 DB에 존재하는지 대조.

## 5. G4 — replay protection

| 검사 | 규칙 |
|---|---|
| 고유값 | `(tenant_id, X-Request-ID)`가 이미 있으면 409 |
| 시각 | `|서버 시각 − X-Request-Timestamp| > S2_REPLAY_WINDOW_SEC`이면 400 |
| 순서 | 시각 검사 → 고유값 기록. 둘 다 통과해야 상위로 전달 |
| 정리 | 창이 지난 `nonces` 행 삭제 |

창 길이 값은 [BASELINE.md](BASELINE.md)에서 시계 오차·재시도 정책을 측정한 뒤 정한다.

LLM 클라이언트의 **자동 재시도**는 같은 `X-Request-ID`로 보내면 409가 된다. s2-sdk는 재시도마다 새 `X-Request-ID`를 만들고 원래 값을 `X-Retry-Of`에 담는다 **(설계 결정)**.

## 6. G5 — tenant 격리

| 대상 | 격리 방법 |
|---|---|
| 키 | 키 1개 = 테넌트 1개. 다른 테넌트의 `X-Tenant-ID`로 쓰면 403 |
| 예산 | 테넌트별 `budgets` 행 |
| 원장·감사 조회 | 경로의 `{tenant_id}` = 키 소유 테넌트일 때만 |
| 툴 정책 | 테넌트별 `tool_scopes` |
| 추적 | 모든 스팬에 `tenant.id`. Langfuse 프로젝트 분리 여부는 ⏸ 보류(웹 리서치 필요): Langfuse v4의 프로젝트·조직 단위 접근 제어 방식 |
| 상위 LLM 키 | 기본은 공용 `S2_UPSTREAM_API_KEY`. 테넌트별 상위 키는 범위 밖 |

검증: 테넌트 A의 키로 테넌트 B의 예산·원장·감사·정책을 조회·변경하는 시도를 전부 거부하는지 확인 (AC-07).

## 7. G6 — 예산 집행

| 단계 | 규칙 |
|---|---|
| 사전 검사 | 추정 토큰(입력 + 최대 출력)과 추정 비용이 남은 한도를 넘으면 429 |
| 사후 차감 | 응답 사용량으로 실제 차감 |
| 기간 초기화 | `period` 경계에서 소진량 0으로 |
| 기록 | 거부 시 `budget.reject` 감사 레코드 |

KPI(예산 초과 차단율): 한도 근처로 요청을 보내 "한도를 넘는 요청 중 차단된 비율"과 "사후 차감 후 실제 초과량"을 함께 보고한다. 사전 추정이 상한이므로 초과 통과는 0이 목표다 **(추론)**.

## 8. 정책 변경 절차

모든 정책 값(scope·예산·단가·재전송 창)은 관리 API로만 바꾸며, 변경 전후 값이 감사 레코드에 남는다. 설정 파일 직접 수정은 기동 시 초기값에만 쓴다.

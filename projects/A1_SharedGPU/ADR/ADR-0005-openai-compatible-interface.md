# ADR-0005 OpenAI 호환 인터페이스와 독립 개발

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0005 — 외부 인터페이스를 OpenAI 호환 API + 통합 계약 v0로 고정 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) — 채택 (사용자 결정 2026-10-05: S1·S2·A1 독립 개발 후 연동) |
| 관련 문서 | `../API_SPEC.md` · `../../integration/INTEGRATION_CONTRACT.md` · `../../../PORTFOLIO_PROJECTS.md` §5-1, §5-2 |

---

## 맥락

사용자는 S1·S2·A1을 서로 독립적으로 개발하고, 셋이 완료된 뒤 연동하기로 결정했다(2026-10-05). 연동 비용을 낮추려면 개발 단계부터 인터페이스가 같아야 한다. 또 엔진이 ENV_CHECK 결과에 따라 바뀔 수 있다(`ADR-0001`).

## 결정

1. 게이트웨이 데이터 API는 OpenAI 호환 `/v1/chat/completions`, `/v1/completions`, `/v1/models`만 제공한다.
2. 클라이언트 설정은 환경 변수 `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`로 한다.
3. 테넌트는 `X-Tenant-ID`, 요청은 `X-Request-ID` 헤더로 식별하고 OTel 속성 `tenant.id`, `request.id`로 전파한다.
4. 관측은 OTLP(4317/4318) + Prometheus `/metrics`. 커스텀 속성 `tenant.id`, `cost.usd`, `energy.joules`.
5. 단위: 비용 USD(`usd_per_1k_tokens`), 에너지 J, 전력 W, 시간 ms, 메모리 MiB.
6. 포트: 게이트웨이 8000, 엔진 8001~8009.

## 이유

- vLLM·SGLang·llama.cpp 모두 OpenAI 호환 API를 제공하므로(`../../../PORTFOLIO_PROJECTS.md` §5-1) 엔진 교체와 연동이 주소 변경으로 끝난다
- S1의 로컬 심판, S2의 관측 대상이 같은 형식을 쓰면 연동 단계(§5-2)에서 코드 변경이 최소화된다

## 결과

- A1 개발 중에는 S1·S2 없이 하네스·프로브 클라이언트로 모든 기능을 검증한다
- 엔진 고유 기능(엔진 전용 API)은 게이트웨이 외부로 노출하지 않는다. 취소(abort)처럼 엔진별 차이가 있는 기능은 게이트웨이 내부 어댑터로 감춘다

> ⏸ 보류(웹 리서치 필요): H-09 OTel GenAI semconv 정확한 속성 이름.

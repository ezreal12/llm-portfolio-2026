# ADR-0007: B3 StreamGate의 SSE·재개·취소 부품을 A2로 흡수하는가

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0007 |
| 프로젝트 | A2 MCP-Gate |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **사용자 결정 대기** |
| 관련 문서 | `../../../PORTFOLIO_PROJECTS.md` §4 B3, §8 · `../../../HANDOFF_2026-10-05.md` §5 A |

## 배경

B3 StreamGate는 v1에서 A3였다. 2026-10-05 재판정에서 Tier B로 내려갔고, 흡수가 권고됐다.
- 이유 1: 실시간·스트리밍 자격요건이 2건뿐이다. 그중 다키클라우드는 Go·7년 이상 게이트가 있다.
- 이유 2: v1의 근거였던 "OpenAI 실시간 direct 2건"이 원문에 없었다.

흡수 권고안은 부품별로 행선지를 나눈다.

| StreamGate 부품 | 행선지 |
|---|---|
| SSE · Last-Event-ID · 취소 의미론 · TaskGroup(구조적 동시성) | **A2 MCP-Gate** — MCP Streamable HTTP = SSE + 세션 + 재개 |
| L2 GPU admission 세마포어 · 취소 → `abort()` → 슬롯 회수 대조 실험 | A1 SharedGPU |
| L1 레이트리밋 · 테넌트별 예산 | S2 AgentLedger |

## A2가 흡수할 때 추가되는 것

| 항목 | 내용 | 근거 |
|---|---|---|
| TaskGroup 부분 실패 격리 | 여러 하위 작업을 동시에 돌리는 도구에서 하나가 실패하면 형제 작업을 정리. `asyncio.gather`는 형제 작업을 취소하지 않음 | v1 StreamGate 설계(`git 31403be` PORTFOLIO_PROJECTS.md A3) — 리서치 `research_async_concurrent.json`의 TaskGroup 구조적 동시성(PS, `still_valid`) |
| `anyio.sleep(0)` 유무 대조 실측 | 취소 가능/불가 차이를 측정으로 제시 | ADR-0003 근거와 동일 |
| 세마포어 획득 단위 | 연결 수명 전체가 아니라 스트림 단위로 획득 | `INTEGRATION_MAP.md` §6 표 (CwC) |

## 선택지

| 선택 | A2 영향 |
|---|---|
| 흡수 (권고) | 위 3항목을 FR로 추가(FR-15 이후), 기간 +수일 (추론) |
| 단독 1주 | A2 변경 없음. StreamGate를 별도 레포로 |

## 결과

사용자 결정 후 이 ADR 상태를 갱신한다. 흡수하면 `../REQUIREMENTS.md`에 FR을 추가하고 `../BASELINE.md`에 대조 실험을 넣는다.

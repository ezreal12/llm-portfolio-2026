# ADR-0004 — 관측은 Langfuse + (OpenObserve 또는 SigNoz) 셀프호스트로 한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0004 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: Langfuse **채택** / 인프라 관측 도구 **제안 — 라이선스 검토 후 확정** |
| 관련 문서 | `../ARCHITECTURE.md` §3 · `../REQUIREMENTS.md` SFR-06, NFR-06 |

## 맥락

외부 SaaS를 쓸 수 없다(NFR-06). LLM 호출 추적과 인프라 메트릭·로그를 내부에서 수집해야 한다.

## 결정

| 영역 | 선택 | 리서치 근거 |
|---|---|---|
| LLM 추적 | **Langfuse** 셀프호스트 | 라이선스 *"MIT"*, *"OpenTelemetry-native (v4 rewrite)"*, 셀프호스트 가능 (`P4_mlops/research_v2_helicone_langfuse_v447.json`, C) |
| 인프라 메트릭·로그 | **OpenObserve** 1순위 제안, **SigNoz** 대안 | OpenObserve: *"Rust (single binary)"*, Parquet + 오브젝트 스토리지, 라이선스 *"AGPL-3.0 (open source edition)"* / SigNoz: *"MIT (open source self-hosted)"* (`P6_integration/research_v2_openobserve_signoz_hyperdx.json`, C) |
| 수집 | OpenTelemetry Collector (OTLP 4317/4318) | 통합 계약 v0 |
| 메트릭 | Prometheus (9090) | 통합 계약 v0 |

## 근거

- OpenObserve는 단일 바이너리라 번들 구성요소 수와 운영 복잡도가 가장 낮다.
- 단, 고객 내부망에 **함께 배포**하는 시나리오에서 AGPL-3.0의 의무 범위가 확인되지 않았다. 확인 결과에 따라 SigNoz(MIT)로 바꿀 수 있게 수집 경로를 OTLP로 통일한다.
- v1 문서의 "OpenObserve 운영 복잡도 최저" 서술에는 라이선스 언급이 없었다 — 이 ADR에서 보완한다.

## 대안

| 대안 | 상태 |
|---|---|
| Arize Phoenix | 제외 — Elastic License 2.0(OSI 아님), 한국 기업 법무 마찰 (`PORTFOLIO_PROJECTS.md` §7-4) |
| Opik (Apache-2.0) | Langfuse 대안으로 보유. 리서치: *"Full Apache-2.0 platform self-hostable without commercial license"* |

## 영향

- S2 AgentLedger의 관측 구성요소를 향후 번들에 포함할 수 있다(의존 대기 D-03). A3는 S2 없이 완결된다.

> ⏸ 보류(웹 리서치 필요): Langfuse v4 셀프호스트 의존 구성요소와 외부 텔레메트리 송신 비활성 설정 [B-04]
> ⏸ 보류(웹 리서치 필요): OpenObserve AGPL-3.0 고객 배포 의무 범위, SigNoz 구성요소 [B-05]

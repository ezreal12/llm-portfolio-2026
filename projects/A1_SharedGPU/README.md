# A1 SharedGPU

| 항목 | 내용 |
|---|---|
| 문서명 | README — 프로젝트 개요와 문서 안내 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `../../PORTFOLIO_PROJECTS.md` §3 A1 · §5 · `../../PORTFOLIO_PROJECTS_EXPLAINED.md` · `../../INVESTIGATION_2026-10-05.md` · `../integration/INTEGRATION_CONTRACT.md` |

---

## 1. 한 줄 요약

MIG(데이터센터 GPU의 하드웨어 분할 기능)가 없는 소비자 GPU **RTX 5060 Ti 16GB 한 장**을 여러 테넌트(서로 독립된 고객·서비스)가 나눠 쓰도록 만들고, 그 대가를 세 가지 숫자로 보고한다.

| 주장 | 질문 | 대표 지표 |
|---|---|---|
| (가) 밀도 | 양자화로 몇 개의 모델을 올리고, 처리량·품질을 얼마나 잃는가 | 테넌트 수별 집계 tok/s, per-task 정확도, Correctness Agreement |
| (나) 격리 | 한 테넌트의 부하가 다른 테넌트의 응답 지연을 얼마나 늘리고, 무엇으로 막는가 | 프로브 TTFT p95 열화 배율 (완화 전 → 후) |
| (다) 귀속 | 공유 GPU에서 테넌트별 사용량·비용을 어떻게 나누는가 | 테넌트별 에너지(J)·$/1k tokens, 귀속 오차 |

- **용어**: TTFT(Time To First Token) = 요청을 보낸 뒤 첫 토큰이 도착할 때까지의 시간. p95 = 측정값을 작은 순서로 정렬했을 때 95% 위치의 값. 프로브 = 간섭을 재기 위해 일정 속도로 보내는 가벼운 측정용 요청.
- **사용자 결정 (2026-10-05)**: 핵심 주장 (라) — (가)(나)(다) 셋을 하나로. 이 PC 사용, 업무시간 외 무인 벤치 가능(업무시간에는 사용자가 중단), WSL2 사용 가능.
- **개발 방식 (2026-10-05 확정)**: S1·S2와 **독립 개발**. 셋이 완료된 뒤 연동 단계(`PORTFOLIO_PROJECTS.md` §5-2)에서 연결한다.

## 2. 일정상 위치

`PORTFOLIO_PROJECTS.md` §5 확정 로드맵 기준:

| 단계 | 기간 | 이 프로젝트에서 하는 일 |
|---|---|---|
| 0주 | 2~3일 | `ENV_CHECK.md` 수행 → 서빙 엔진 확정 (`ADR/ADR-0001`) |
| 1~2주 | 1~2주 | 서빙 기반: OpenAI 호환 게이트웨이 + 테넌트 2개 + 지표 수집 + 측정 하네스 |
| (S1·S2 개발 기간) | — | 장시간 측정을 업무시간 외 무인 실행 |
| 8~10주 | 3주 | A1 완성: 분석, `RESULTS.md`, 회귀 CI |
| 11~12주 | 1~2주 | 연동: S1 로컬 심판 이전, S2 비용 합산 |

## 3. 문서 안내

| 문서 | 내용 | 성격 |
|---|---|---|
| `REQUIREMENTS.md` | 목적·범위·기능/비기능 요구사항·수용 기준 | 설계 전 |
| `ARCHITECTURE.md` | 구성요소·데이터 흐름·배치 | 설계 |
| `API_SPEC.md` | 게이트웨이 HTTP API (OpenAI 호환 + 관리 API) | 설계 |
| `ENV_CHECK.md` | 0주차 환경 검증 체크리스트 (결과 기입용 템플릿) | 템플릿 |
| `EXPERIMENT_PLAN.md` | (가)(나)(다) 가설·실험 매트릭스·측정 방법 | 설계 |
| `ATTRIBUTION.md` | 테넌트별 사용량·비용 귀속 방법론과 한계 | 설계 |
| `BASELINE.md` | 측정 프로토콜과 기준값 기록 양식 | 템플릿 |
| `RESULTS.md` | 결과 보고 양식 | 템플릿 |
| `MIG_COMPARISON.md` | 진짜 MIG 대조군 (선택 — 사용자 결정 대기) | 템플릿 |
| `RETROSPECTIVE.md` | 완료 후 회고 양식 | 템플릿 |
| `ADR/` | 설계 결정 기록 0001~0005 | 결정 |

작성하지 않는 문서 (사용자 제외 결정): 일정·작업 분해, 위험 관리, 테스트 계획/결과서, 운영 문서(런북·설치·운영 매뉴얼).

## 4. 왜 이 프로젝트인가 (요약)

- **시장 (원문 섹션 대조, 2026-10-05)**: LLM 추론 서빙 자격요건 3건 — 넥스트증권 *"모델 서빙 및 추론 성능·비용 최적화 경험"*(⛔ ML 경력 4년↑), 세종분석연구원 *"GPU 기반 학습 또는 추론 환경 운영 경험자"*(⛔ AI/ML·데이터 5년↑), 모레 *"… ML/LLM serving 중 하나 이상"*(택1, ⛔ Rust/Go). 게이트 없는 직접 타깃: 복스에이아이 Agent Infrastructure Engineer(우대 *"vLLM, Triton 등 LLM 추론 서빙 인프라 운영 경험"*), 스페이스에이아이 GPU 인프라(자격요건 *"GPU workload 또는 batch system 운영 경험"*). 상세는 `REQUIREMENTS.md` §3.
- **리서치 공백**: 여러 모델을 함께 올린 상태의 간섭 실측값 0건, DCGM 귀속 불가의 우회법 0건, 16GB 동시 탑재 밀도·품질 곡선 0건 (`INVESTIGATION_2026-10-05.md` §5).
- **장비 사실 (실측)**: WSL에 MPS 바이너리 없음, NVML 프로세스별 VRAM `Not available in WDDM driver model`, 데스크톱 상시 ~2.8GB 점유 → 실가용 ~13GB.

## 5. 연동 단계에서의 역할 (개발 중에는 의존하지 않음)

| 연동 | A1이 제공하는 것 |
|---|---|
| S1 → A1 | `LLM_BASE_URL=http://localhost:8000/v1` 로 S1 로컬 심판을 A1 테넌트(예: `tenant-eval`)로 이전 → 대량 채점 배치 vs 대화형 요청 간섭을 (나) 실험의 실부하로 측정 |
| S2 → A1 | 테넌트별 에너지(J)·토큰 수를 OTel 속성 `tenant.id`·`energy.joules`와 `/metrics`로 노출 → S2가 $/1k tokens에 합산. S2의 예산·격리 규칙을 A1 게이트웨이 관리 API로 집행 |

## 6. 보류 목록 (웹 리서치 필요)

본문에 `> ⏸ 보류(웹 리서치 필요)`로 표시한 항목 전체. 착수 전 또는 해당 단계 직전에 확인한다.

| ID | 확인할 것 | 위치 |
|---|---|---|
| H-01 | vLLM 현행 버전의 sm_120(RTX 50 소비자) 지원 여부와 설치 방법(CUDA 13.x 휠). 리서치 v0.30 항목은 SM100/103 대상만 언급 | ENV_CHECK §3, ADR-0001 |
| H-02 | SGLang 현행 SM120 이미지 태그와 WSL2 동작 | ENV_CHECK §3, ADR-0001 |
| H-03 | llama.cpp 현행 빌드의 CUDA 13 / sm_120 지원과 서버 모드 동시 슬롯 옵션 | ENV_CHECK §3, ADR-0001 |
| H-04 | NVIDIA Container Toolkit의 WSL2 지원 범위와 설치 절차 (리서치 없음) | ENV_CHECK §2, ADR-0002 |
| H-05 | `vllm bench serve` 현행 버전에서 `--burstiness`, `--ramp-up-strategy`, `--probe-request-rate`, `--dataset-name burstgpt` 플래그 존재 여부 | EXPERIMENT_PLAN §4 |
| H-06 | vLLM Prometheus 지표 정식 이름 (리서치에 `vllm:gpu_cache_usage_perc`와 `vllm:kv_cache_usage_perc`가 함께 등장) 및 토큰 카운터 지표 이름 | ATTRIBUTION §4, ARCHITECTURE §4 |
| H-07 | vLLM 요청 취소(abort) 동작: 클라이언트 연결 종료 시 엔진 슬롯 회수 방식과 API | API_SPEC §5, ARCHITECTURE §5 |
| H-08 | vLLM multi-LoRA 서빙 옵션(`--enable-lora`, 최대 LoRA 수 옵션)의 현행 이름과 sm_120 동작 | EXPERIMENT_PLAN §3 |
| H-09 | OpenTelemetry GenAI semantic conventions의 정확한 속성 이름(토큰 사용량 등) | API_SPEC §6, ATTRIBUTION §6 |
| H-10 | NVFP4의 sm_120 실행 경로(vLLM/SGLang/TensorRT-LLM 중 무엇이 지원하는지)와 NVFP4 체크포인트 가용성 | ENV_CHECK §4, EXPERIMENT_PLAN §3 |
| H-11 | Correctness Agreement 계산 정의 (arXiv 2607.08734 원문) | EXPERIMENT_PLAN §5 |
| H-12 | 실험 모델 선정: 현행 Apache-2.0 8B급·3–4B급 모델과 FP8/AWQ/GGUF/NVFP4 체크포인트 가용성·라이선스 | EXPERIMENT_PLAN §3, REQUIREMENTS §7 |
| H-13 | `nvidia-smi --query-gpu=power.draw`의 갱신 주기·평균 구간(순간값/평균값)과 Blackwell 소비자 GPU에서의 정확도 | ATTRIBUTION §5 |
| H-14 | vLLM 요청 우선순위 스케줄링의 현재 지원 여부 (리서치는 "roadmap item"으로만 기재, 구버전 가능성) | EXPERIMENT_PLAN §3 완화책 |
| H-15 | WSL2에서 Docker Engine(WSL 내부) vs Docker Desktop 중 GPU 컨테이너 권장 구성 | ADR-0002 |
| H-16 | RunPod A100 PCIe 80GB의 MIG 사용 가능 여부와 현재 시간당 가격 (리서치값 $1.19/hr) | MIG_COMPARISON |
| H-17 | lm-evaluation-harness 현행 버전과 per-task 정확도 측정에 쓸 태스크 이름 | EXPERIMENT_PLAN §5 |
| H-18 | (조건부 — 사용자가 green context 포함을 결정한 경우에만) CUDA green context의 정의·sm_120 지원·WSL2 동작·서빙 엔진 연동 가능성 | ADR-0004 |

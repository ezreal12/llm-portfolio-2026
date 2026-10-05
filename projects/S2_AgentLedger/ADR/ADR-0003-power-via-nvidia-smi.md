# ADR-0003 — GPU 전력은 DCGM 대신 nvidia-smi power.draw로 읽는다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0003 (설계 결정 기록) |
| 프로젝트 | S2 AgentLedger |
| 상태 | 초안 v0.1 (2026-10-05) — **채택** (연동 단계 적용) |
| 관련 문서 | [../COST_MODEL.md](../COST_MODEL.md) §3 · [../REQUIREMENTS.md](../REQUIREMENTS.md) FR-11 · `../../A1_SharedGPU/` · `../../../INVESTIGATION_2026-10-05.md` §1, §4-6 |

## 배경

테넌트별 GPU 비용은 전력을 시간으로 적분한 에너지에서 나온다. 리서치의 표준 레시피는 DCGM 지표를 쓴다: *"integrate DCGM_FI_DEV_POWER_USAGE over time per GPU UUID, then attribute to workload via pod/namespace labels"* (`P4_mlops/research_observability.json`). DCGM 기본 지표에는 누적 에너지 `DCGM_FI_DEV_TOTAL_ENERGY_CONSUMPTION`도 있다 (같은 파일).

이 PC의 조건 (2026-10-05 실측):
- Windows 11 + WSL2, 드라이버 WDDM 모드
- NVML 프로세스별 GPU 메모리: `Not available in WDDM driver model`
- `nvidia-smi --query-gpu=power.draw` 동작 (idle 21W)
- WSL2/WDDM에서 DCGM 동작: 리서치 없음

## 선택지

| 선택지 | 평가 |
|---|---|
| DCGM / DCGM-Exporter | 이 환경에서 동작 근거 없음. 동작하더라도 time-slicing 시 *"DCGM-Exporter cannot attribute metrics to containers"* (`P4_mlops/research_kubernetes_gpu.json`) |
| **`nvidia-smi --query-gpu=power.draw` 주기 샘플링 → 적분** | 이 PC에서 동작 확인. GPU 전체 전력만 얻음 |
| Windows 성능 카운터 | 프로세스별 GPU 메모리 합계가 nvidia-smi와 불일치 (실측) → 전력 귀속 근거로 부적합 |

## 결정

GPU 전체 전력을 `nvidia-smi power.draw`로 주기 샘플링해 적분한다. **이 측정과 테넌트 배분은 A1 SharedGPU가 담당**하고, S2는 연동 단계에서 A1이 보낸 테넌트별 J 값만 받는다 (`POST /ingest/energy`). 독립 개발 중 S2는 GPU를 측정하지 않는다.

## 결과

- 장점: 이 PC에서 확실히 동작. 데이터센터 레시피를 소비자 환경으로 옮긴 과정 자체가 설명 소재.
- 단점: GPU 전체 값이라 배분 방법(토큰 비율 등)의 가정이 결과에 그대로 들어간다 → 결과 보고 시 가정 명시.

> ⏸ 보류(웹 리서치 필요): `nvidia-smi` power.draw 값의 갱신 주기·평균화 방식(순간값인지 구간 평균인지)과, 샘플링 주기 선택 기준. A1 `ATTRIBUTION.md`와 같은 결론을 쓴다.

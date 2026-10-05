# ADR-0003 MPS 없는 공유 방식 3종

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0003 — GPU 공유 방식 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) — 채택 (②는 ENV_CHECK L-1, ①은 M-1 통과 조건) |
| 관련 문서 | `../EXPERIMENT_PLAN.md` §3 · `../ENV_CHECK.md` §3-3, §3-4 · `../ATTRIBUTION.md` §3 |

---

## 맥락

| 수단 | 이 PC에서 | 근거 |
|---|---|---|
| MIG | 불가 | *"not on consumer GPUs"* (`P4_mlops/research_kubernetes_gpu.json`, PS) |
| MPS (Multi-Process Service: 여러 프로세스가 GPU 연산을 동시에 나눠 쓰고 SM 비율을 제한하는 기능) | 불가 | WSL `/usr/lib/wsl/lib`에 `nvidia-cuda-mps-control` 없음 (2026-10-05 실측) |
| time-slicing (프로세스들이 GPU 시간을 번갈아 씀) | 기본 동작 | *"All NVIDIA GPUs (incl. legacy/consumer)"*, *"no memory or fault isolation"* (같은 파일) |
| CUDA green context | 미조사 | 리서치 0건 → `ADR-0004` |
| 양자화 | 가능 | P1 리서치 전체 |

## 결정

실험 매트릭스의 공유 방식 축(`EXPERIMENT_PLAN.md`의 SM 축)을 다음 3종으로 고정한다.

| 기호 | 방식 | 테넌트 경계 | 조건 |
|---|---|---|---|
| ① / SM-1 | 별도 엔진 프로세스 N개, 메모리 비율 분할, GPU 시간은 드라이버 기본 시분할 | 프로세스 | ENV_CHECK M-1 통과 |
| ② / SM-2 | 단일 엔진 프로세스 + multi-LoRA (테넌트별 어댑터) | LoRA 이름 + 게이트웨이 | ENV_CHECK L-1 통과 |
| ③ / SM-3 | 단일 엔진 프로세스 + 단일 모델, 게이트웨이 라우팅만 | 게이트웨이 (`X-Tenant-ID`) | 항상 가능 |

## 이유

- ①은 메모리 격리가 프로세스 단위로 생기고(OOM이 다른 테넌트로 번지지 않음, 추론), 귀속을 프로세스 단위로 할 수 있다
- ②는 모델 가중치를 한 번만 올려 밀도가 가장 높다 (리서치: *"many adapters share one GPU"*, `P4_mlops/research_ray_bentoml.json`, PS)
- ③은 비교 기준선 — 엔진이 한 개일 때 게이트웨이 완화책만으로 얻는 격리

## 결과

- 세 방식 모두 게이트웨이의 입장 제어·예산·취소를 같은 코드로 적용한다
- ②③에서는 엔진 지표가 테넌트를 구분하지 않으므로 귀속 지표 W3를 쓰지 않는다 (`../ATTRIBUTION.md` §5)

> ⏸ 보류(웹 리서치 필요): H-08 multi-LoRA 옵션 현행 이름·sm_120 동작.

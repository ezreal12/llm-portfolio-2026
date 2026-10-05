# ADR-0002 Docker Compose 사용 (Kubernetes 미사용)

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0002 — 배치 방식 |
| 프로젝트 | A1 SharedGPU |
| 상태 | 초안 v0.1 (2026-10-05) — **권고안 채택, 사용자 최종 결정 대기** (`../../../HANDOFF_2026-10-05.md` §5-B) |
| 관련 문서 | `../ARCHITECTURE.md` §6 · `../ENV_CHECK.md` §3-1 |

---

## 맥락

데이터센터 표준은 Kubernetes + NVIDIA GPU Operator + device plugin time-slicing + DCGM이다. 그러나:

- WSL2·WDDM 환경에서의 GPU Operator·DCGM·k3s/kind·device plugin 동작: **(리서치 없음)** (`../../../INVESTIGATION_2026-10-05.md` §4-5)
- MPS의 쿠버네티스 연동은 *"Not yet a first-class GPU Operator mode (manual setup)"* (`P4_mlops/research_kubernetes_gpu.json`, PS)이고, 이 PC의 WSL에는 MPS 바이너리 자체가 없다(실측)
- 단일 PC·단일 GPU라 오케스트레이션이 해결할 문제(노드 스케줄링, 오토스케일링)가 실험 대상이 아니다

## 결정

로컬 배치는 **Docker Compose**로 한다(게이트웨이, 엔진, OTel 수집기, Prometheus). ENV_CHECK C-2(컨테이너 GPU)가 실패하면 엔진만 WSL2 네이티브로 실행하고 나머지는 Compose로 둔다.

## 이유

- 리서치로 판단 가능한 범위 안에서 가장 적은 미확인 요소
- 측정 대상(간섭·귀속)에 오케스트레이터가 개입하지 않아 결과 해석이 단순해진다

## 결과

- 쿠버네티스 GPU 운영 경험은 이 프로젝트로 증명하지 않는다. 공고의 K8s 요구(모레 *"Kubernetes controller/operator"* 등)는 이 프로젝트의 근거로 쓰지 않는다
- "time-slicing 시 DCGM 귀속 불가" 제약은 리서치 인용으로 다루고, 이 PC에서는 WDDM·NVML 실측 사실로 대체 증명한다 (`../ATTRIBUTION.md`)

> ⏸ 보류(웹 리서치 필요): H-04 NVIDIA Container Toolkit WSL2 지원 / H-15 WSL 내부 Docker Engine vs Docker Desktop.

# ADR-0001 — Kubernetes 대신 Docker Compose 번들로 구현한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0001 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** |
| 관련 문서 | `../ARCHITECTURE.md` §2·부록 A · `../REQUIREMENTS.md` COR-01 |

## 맥락

v1 설계(2026-10-03)는 k3s + NVIDIA GPU Operator + DCGM + Cilium(eBPF) + Karpenter Cluster API 구성이었다. 실제 장비는 Windows 11 + WSL2 Ubuntu 24.04이고, WSL2에서 GPU Operator·DCGM·k3s·Cilium·Docker GPU의 동작은 저장소 리서치에 **0건**이다(`INVESTIGATION_2026-10-05.md` §4-5). 웹 리서치는 보류 상태다.

## 결정

이 PC에서의 구현과 증명은 **Docker Compose 오프라인 번들**로 한다. Kubernetes 경로는 `ARCHITECTURE.md` 부록 A에 설계로만 남긴다.

## 근거

- 대상 기업의 자격요건·주요업무는 "폐쇄망 배포·운영"이지 특정 오케스트레이터가 아니다 — 애자일소다 자격요건은 Python REST API·LLM·RAG 수준이고, 폐쇄망은 팀소개·주요업무에 있다.
- 리서치는 Compose를 *"Docker Compose v2 for local + single-host"* 용도로 기록한다 (`P4_mlops/research_docker_containers.json`, PS).
- 검증 불가능한 구성 위에 핵심 KPI(오프라인 설치 증명)를 올리면 KPI 자체가 위험해진다.

## 대안

| 대안 | 기각 이유 |
|---|---|
| k3s + GPU Operator + Cilium (WSL2) | WSL2 동작 근거 없음 [B-17] |
| 클라우드 VM에서 K8s 구현 | 비용 발생, 폐쇄망 증명은 어차피 단일 호스트에서도 가능 — 선택 확장으로 남김 |

## 영향

- 쿠버네티스 admission controller가 없으므로 서명 집행은 설치 스크립트의 검증 게이트가 맡는다 (`ADR-0002`).
- 면접에서 K8s 질문에는 부록 A 설계와 "왜 이 PC에서는 Compose인가"를 함께 설명한다.

> ⏸ 보류(웹 리서치 필요): K8s 경로 구성요소의 현행 버전과 WSL2 지원 여부 [B-17]

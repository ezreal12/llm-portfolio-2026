# ADR-0003 — 모델 레지스트리는 MLflow(Postgres + MinIO) + DVC, 승격은 alias로 한다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0003 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** (MinIO 라이선스 보류) |
| 관련 문서 | `../ARCHITECTURE.md` §3·§5-4 · `../REQUIREMENTS.md` SFR-05, NFR-03 |

## 맥락

폐쇄망에서는 Hugging Face Hub를 쓸 수 없다. 모델 버전 등록·승격·롤백을 내부에서 해야 한다(KPI: alias 롤백 초 단위).

## 결정

- MLflow Tracking + Model Registry, 백엔드는 Postgres(메타데이터) + MinIO(S3 호환 오브젝트 스토리지, 가중치 저장).
- 서빙 대상 지정은 **alias(`champion` / `challenger`)**. 롤백 = `champion` alias를 이전 버전으로 재지정.
- 가중치 원본 추적은 DVC.

## 근거

- 리서치 정정 기록: *"MLflow 2.20.x. 또한 승격 패러다임은 stage 가 아니라 alias(champion/challenger)가 현행"* (`P4_mlops/research_docker_containers.json` `_staleness`, PS), *"alias(champion/challenger) 기반 승격을 쓰는 이 파일의 서술 방향은 정확"* (`P4_mlops/research_mlops_cicd.json` `_staleness`, PS).
- Compose 구성 예: *"mlflow: ghcr.io/mlflow/mlflow:v2.20.x, with postgres + minio sidecars"* (`research_docker_containers.json`).

## 대안

| 대안 | 기각 이유 |
|---|---|
| 파일 디렉토리 + 심볼릭 링크로 버전 관리 | 등록·이력·승격 기록이 없어 감사 근거가 약함 |
| stage(Staging/Production) 방식 | 리서치 기준 현행이 아님 |

## 영향

- MinIO를 고객 내부망에 함께 배포하므로 라이선스 의무 확인이 필요하다.

> ⏸ 보류(웹 리서치 필요): MinIO 현행 라이선스와 고객 배포 조건, S3 호환 대안 [B-07]
> ⏸ 보류(웹 리서치 필요): MLflow·DVC·Postgres·MinIO 현행 버전 고정 [B-06]

# ADR-0006 — 모델 가중치는 기본적으로 이미지에 포함하고, 대용량이면 볼륨 적재로 바꾼다

| 항목 | 내용 |
|---|---|
| 문서명 | ADR-0006 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) · 결정: **채택** |
| 관련 문서 | `../ARCHITECTURE.md` §5-1·§6 · `../REQUIREMENTS.md` SFR-01, NFR-01 |

## 맥락

리서치는 가중치 배포 방식을 세 가지로 기록한다 (`P4_mlops/research_docker_containers.json`, PS):
- 기본: 호스트 캐시 마운트(`~/.cache/huggingface`) — 온라인 다운로드 전제
- **Option B**: *"Bake weights into the image with `COPY` … if you need the build to be self-contained for air-gapped deployments. Drawback: rebuilds whenever weights change."*
- **Option C**: *"Use a sidecar init container to `dvc pull` / `mlflow artifacts download` into a shared volume"*

## 결정

- 기본은 **Option B** (이미지에 포함). 서명 대상이 이미지 하나로 끝나 검증이 단순하다.
- 가중치가 커서 이미지 크기·재빌드 비용이 문제가 되면 **Option C**로 전환한다. 이때 가중치 파일은 번들 `models/`에 넣고 매니페스트 해시·서명으로 검증한다. 폐쇄망에서는 `dvc pull`의 원격 저장소를 번들 내부 경로나 내부 MinIO로 둔다 **(추론)**.

## 근거

- 폐쇄망에서는 온라인 캐시 다운로드가 불가능하므로 기본 방식은 쓸 수 없다.
- 리서치가 Option B를 명시적으로 "air-gapped deployments"용으로 기록한다.

## 영향

- 모델을 바꿀 때마다 이미지 재빌드·재서명이 필요하다(Option B). 롤백(alias)은 레지스트리에 이미 등록된 버전 사이에서만 즉시 가능하다.

> ⏸ 보류(웹 리서치 필요): Hugging Face 캐시 사전 적재 후 오프라인 모드 환경변수·디렉토리 규칙 [B-13]

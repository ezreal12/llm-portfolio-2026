# 공급망 보안 설계 — A3 AirgapStack

| 항목 | 내용 |
|---|---|
| 문서명 | 공급망 보안 설계 (서명 · SBOM · provenance · 오프라인 취약점 스캔) |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` (SER-01~06, SFR-08) · `ARCHITECTURE.md` §5 · `ADR/ADR-0002` |

---

## 1. 용어

| 용어 | 뜻 |
|---|---|
| 공급망 보안 | 소프트웨어가 만들어져 설치되기까지의 경로(소스 → 빌드 → 이미지 → 전달 → 설치)에서 변조·취약 구성요소 유입을 막는 것 |
| 서명 (cosign) | 이미지 다이제스트에 개인키로 서명하고, 공개키로 검증하는 도구 |
| SBOM | Software Bill of Materials. 이미지 안에 든 패키지·버전 목록 |
| provenance | 이미지가 어떤 소스와 빌드 과정에서 나왔는지에 대한 증명 데이터 |
| 다이제스트 | 이미지 내용의 SHA-256 해시. 태그(`:latest` 등)는 바뀔 수 있지만 다이제스트는 내용이 같으면 같다 |

## 2. 위협과 대응

| 위협 | 결과 | 대응 | 요구사항 |
|---|---|---|---|
| 반입 과정에서 이미지·파일 변조 | 악성 코드 실행 | 매니페스트 해시 + 매니페스트 서명 + 이미지별 cosign 서명 검증 | SER-01 |
| 알려진 취약점이 있는 패키지 포함 | 공격 표면 증가 | 빌드 구역에서 Trivy 스캔, 설치 구역에서 반입된 DB로 재스캔 | SFR-08 |
| 이미지 안에 비밀정보 포함 | 키 유출 | Trivy `secret` 스캐너로 검사, 비밀정보는 설치 시 주입 | SER-04 |
| 출처 불명 이미지 | 검증 불가 | SBOM·provenance 첨부, 다이제스트 고정 | SER-02, SER-03 |
| 설치 후 외부로 데이터 송신 | 폐쇄망 원칙 위반 | 내부 네트워크 + 차단 네임스페이스 설치 증명 | SER-05 |

## 3. 서명 — 키 기반 cosign (`ADR-0002`)

**키 없는(keyless) 방식을 쓸 수 없는 이유**: 리서치에 기록된 keyless 검증 예시는 OIDC 발급자 주소를 요구한다 — *"cosign verify $IMAGE --certificate-oidc-issuer https://accounts.google.com --certificate-identity …"* (`P4_mlops/research_docker_containers.json`, PS). OIDC는 온라인 신원 확인이므로 인터넷이 없는 설치 구역에서는 검증할 수 없다. 리서치도 서명 방식을 *"keyless via OIDC, or KMS-backed"*로 구분한다. 클라우드 KMS 역시 폐쇄망에서 접근할 수 없으므로 **로컬 키 쌍 기반 서명**을 쓴다.

| 단계 | 위치 | 내용 |
|---|---|---|
| 키 생성 | 빌드 구역 | cosign 키 쌍 생성. 개인키는 빌드 구역에만 보관(비밀번호 보호) |
| 서명 | 빌드 구역 | 다이제스트 고정 이미지에 서명. 매니페스트 파일에도 서명 |
| 공개키 동봉 | 번들 | `keys/cosign.pub` |
| 검증 | 설치 구역 | 검증 게이트(`scripts/verify.sh`)가 모든 이미지 검증 → 하나라도 실패하면 설치 중단 |
| 집행 | 설치 구역 | Compose에는 admission controller가 없으므로, **검증을 통과한 이미지만 `docker load`** 하는 방식으로 집행한다 |

> ⏸ 보류(웹 리서치 필요): cosign 키 기반 서명·검증 명령과 플래그, 키 파일 형식, 오프라인 검증 시 투명성 로그(Rekor) 조회를 끄는 방법 [B-02]
> ⏸ 보류(웹 리서치 필요): Docker Compose 환경에서 미검증 이미지 실행을 막는 표준 수단이 검증 래퍼 외에 있는지 [B-03]

## 4. SBOM과 provenance

리서치 근거: Docker Engine v29.6에서 *"GET /images/{name}/attestations for SLSA provenance + SPDX SBOM"*, *"SBOM generation at build: `docker buildx imagetools inspect <image>` retrieves in-toto/SLSA attestations (Engine v29.6+)"* (`research_docker_containers.json`, PS — 컨테이너 런타임 서술은 `_staleness`에서 최신으로 판정).

| 산출물 | 형식 | 번들 위치 | 요구사항 |
|---|---|---|---|
| SBOM | SPDX (리서치 표기 기준) | `sbom/` | SER-02 |
| provenance | SLSA / in-toto attestation | `attestations/` | SER-03 |

> ⏸ 보류(웹 리서치 필요): SBOM 형식(SPDX / CycloneDX) 선택과 생성 도구 현행 사용법 [B-14]
> ⏸ 보류(웹 리서치 필요): SLSA provenance 생성 옵션과 레벨 표기 [B-15]

## 5. 오프라인 취약점 스캔 (Trivy)

리서치에 기록된 Trivy 범위: *"OS packages, language packages (PyPI/npm/Maven/Go/Cargo/etc.), IaC (Dockerfile/Kubernetes/Terraform), secrets, licenses, SBOM"* · 관련 플래그 `trivy image <image>`, `--pkg-types os,library`, `--detection-priority precise|comprehensive`, `--ignore-unfixed`, `--format sarif`, `--scanners vuln,secret,license,misconfig` (`research_docker_containers.json`, PS).

| 단계 | 위치 | 내용 |
|---|---|---|
| DB 수집 | 빌드 구역 | 취약점 DB를 내려받아 번들 `vulndb/`에 넣는다 |
| 1차 스캔 | 빌드 구역 | 이미지별 스캔(`vuln,secret,license`). 결과를 `scan/`에 저장 |
| 재스캔 | 설치 구역 | 반입된 DB로 같은 스캔을 외부 통신 없이 재실행 → 결과 비교 |
| 판정 | 양쪽 | 심각도 기준(예: Critical 0건)은 측정 후 정한다 — 이 문서에서 임의 기준을 두지 않는다 |

> ⏸ 보류(웹 리서치 필요): Trivy 취약점 DB를 오프라인으로 반입·갱신하는 현행 절차와 플래그 [B-01]

## 6. 베이스 이미지 선택

리서치: 서빙 이미지는 *"Production: pick `runtime` or `cudnn-runtime` (no compiler in container), not `devel`"*. 크기 참고(압축): `13.4.1-cudnn-runtime-ubuntu24.04` 2.28GB · `cudnn-devel` 4.71GB · `tensorrt-devel` 7.33GB (`research_docker_containers.json`, PS).
GPU를 쓰지 않는 서비스(agent-api 등)는 리서치가 언급한 distroless 계열(`python3-debian13`)을 후보로 둔다. 작은 이미지는 번들 크기(NFR-01)와 취약점 수를 함께 줄인다.

> ⏸ 보류(웹 리서치 필요): distroless Python 이미지에서 CUDA 런타임을 쓸 수 있는지 [B-18]

## 7. 키 관리

| 항목 | 설계 |
|---|---|
| 개인키 보관 | 빌드 구역에만. 번들·저장소에 넣지 않는다 |
| 공개키 배포 | 번들 `keys/cosign.pub` + 제안서에 공개키 지문(fingerprint) 별도 전달 절차를 적는다 |
| 키 교체 | 새 키로 서명한 번들과 함께 새 공개키를 반입. 교체 절차의 상세는 운영 문서 영역이라 이 프로젝트에서는 작성하지 않는다 (사용자 제외 지시) |

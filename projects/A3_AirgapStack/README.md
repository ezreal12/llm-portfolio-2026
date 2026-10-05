# A3 AirgapStack — 에어갭 LLM 플랫폼 오프라인 번들

| 항목 | 내용 |
|---|---|
| 문서명 | README (프로젝트 개요·문서 색인·보류 목록) |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `../../PORTFOLIO_PROJECTS.md` §3 A3 · `../../PORTFOLIO_PROJECTS_EXPLAINED.md` · `../../INVESTIGATION_2026-10-05.md` · 이 디렉토리의 모든 문서 |

> **한 줄**: 인터넷이 차단된 환경(폐쇄망, air-gapped)에 LLM 에이전트 플랫폼을 **설치·서명 검증·관측**까지 끝내는 오프라인 번들과, 그것을 고객에게 제안하는 제안서·발표 자료·ROI 계산 구조.

용어:
- **폐쇄망 / 에어갭(air-gapped)**: 외부 인터넷과 물리적·논리적으로 분리된 네트워크. 국방·공공·금융 기관 내부망에서 흔하다.
- **오프라인 번들**: 인터넷 없이 설치에 필요한 모든 것(컨테이너 이미지, 모델 가중치, 취약점 DB, 서명 공개키, 설정)을 하나로 묶은 파일 묶음.
- **서명 검증**: 이미지를 만든 쪽이 개인키로 서명하고, 설치 쪽이 공개키로 "변조되지 않았음"을 확인하는 절차.

---

## 1. 왜 이 프로젝트인가 (요약 — 근거 전문은 `REQUIREMENTS.md` 출처 열)

| 기업 (매칭, 2026-10-05) | 원문 섹션 | 원문 |
|---|---|---|
| 애자일소다 (91.6) | 팀소개 + **주요업무** | *"AgentX팀은 온프레미스·폐쇄망(air-gapped) 환경에서 AI Agent를 개발하고 안정적으로 운영할 수 있는 플랫폼을 책임지는 팀"* / 주요업무 *"폐쇄망 환경에서 안정적으로 동작하도록 개선"* — 자격요건에는 폐쇄망 없음 |
| [주요SI업체] (85.7) | **자격요건** | *"팔란티어 apollo를 통해 클라우드·온프레미스·폐쇄망 어디서든 자동 배포·업데이트 가능 역량"* (헤드헌터 대리 공고, 특정 제품 역량) |
| 퀀텀에이아이 (82.1) | 우대 2) / 주요업무 | 우대 *"금융권의 엄격한 보안 컴플라이언스를 충족하는 폐쇄망(On-premise) 시스템 아키텍처 설계 역량"* / 주요업무 *"기술 제안서(RFP 대응) 작성 주도"*, *"C-Level 대상 기술 프리젠테이션(PT)"* |
| 핀커스코리아 (76.4) | 주요업무 | *"Cloud 및 On-Premise 환경의 AI 솔루션 배포·구축 및 최적화"* (폐쇄망 단어 없음) |
| OpenAI · Anthropic · 복스에이아이 FDE | 자격요건 | 고객 대면(FDE) 역량 — 제안서·PT 산출물의 근거 |

수요 집계(유효 59건, 원문 섹션 대조): 폐쇄망 **자격요건 1 / 우대 1 / 주요업무 2** (`job_market_analysis/CORRECTIONS_2026-10-03.md` §0). 자격요건 수요는 약하지만 사용자 ★★★ 자산 두 개(AIRGAP 로컬 LLM 호스팅, FDE·제안서)를 동시에 쓰는 유일한 프로젝트라 Tier A로 유지한다.

## 2. 범위

| 포함 | 제외 |
|---|---|
| Docker Compose 기반 오프라인 번들(빌드 → 반입 → 설치) | Kubernetes 실구현 (WSL2 동작 리서치 없음 → `ARCHITECTURE.md` 부록의 설계만) |
| 서명(cosign 키 기반) · SBOM · 오프라인 취약점 스캔 | 일정·작업 분해, 위험 관리 문서, 테스트 계획/결과서, 설치·운영 매뉴얼 (사용자 제외 지시) |
| 모델 레지스트리(MLflow + DVC)와 alias 롤백 | S1·S2·A1과의 연동 (A3는 연동 단계 대상이 아님) |
| 셀프호스트 관측(Langfuse + 인프라 관측) | 실제 고객사 대상 영업 (제안서는 **가상 시나리오**) |
| 기술 제안서 · C-Level 발표 아웃라인 · ROI 계산 구조 | |

## 3. 다른 프로젝트와의 관계 (의존 아님)

- **A1 SharedGPU**: A1의 `ENV_CHECK`에서 확정되는 서빙 엔진(vLLM / SGLang / llama.cpp 중 하나)을 번들에 넣는다. 확정 전까지 엔진 선택은 `ADR/ADR-0005` 보류.
- **S2 AgentLedger**: 향후 포함 옵션. S2의 관측·거버넌스 구성요소를 번들에 추가할 수 있다. A3 자체는 S2 없이 완결된다.
- 인터페이스는 통합 계약 v0를 따른다 — OpenAI 호환 API(`LLM_BASE_URL`/`LLM_API_KEY`/`LLM_MODEL`), `X-Tenant-ID`·`X-Request-ID` 헤더, OTLP 4317/4318, Prometheus `/metrics`.

## 4. 대상 환경

RTX 5060 Ti 16GB (Blackwell sm_120, 데스크톱 상시 ~2.8GB 점유 → **실가용 ~13GB**) · Windows 11 + **WSL2 Ubuntu 24.04** · RAM 32GB(WSL 16GB) · NVMe 2TB · WSL에 MPS 없음 · NVML 프로세스별 VRAM N/A(WDDM) — `../../INVESTIGATION_2026-10-05.md` §1.
Docker·CUDA Toolkit은 아직 미설치. WSL2에서 Docker로 GPU를 쓰는 것은 A1 `ENV_CHECK`에서 확인한다.

## 5. KPI (수용 기준의 원천 — `REQUIREMENTS.md`에서 ID로 추적)

| KPI | 목표 | 요구사항 |
|---|---|---|
| 오프라인 설치 | 네트워크 네임스페이스로 외부 통신을 차단한 상태에서 설치 스크립트 `exit 0` | SFR-02, SER-05 |
| 미서명 이미지 차단 | 서명 없는/변조된 이미지는 기동되지 않음 | SER-01 |
| 롤백 | MLflow alias 재지정 후 서빙 모델 교체가 초 단위 | SFR-05, NFR-03 |
| 번들 크기 | 이미지별·전체 크기 실측 보고 | NFR-01 |

## 6. 문서 색인

| 문서 | 내용 |
|---|---|
| `REQUIREMENTS.md` | 요구사항정의서 (SI 표준 형식, ID·수용 기준·JD 출처) |
| `ARCHITECTURE.md` | 구성도, 구성요소, 데이터 흐름, 번들 구조, 부록 K8s 설계 |
| `SUPPLY_CHAIN.md` | 공급망 보안: 서명·SBOM·provenance·오프라인 취약점 스캔 |
| `PROPOSAL.md` | 기술 제안서 (가상 시나리오: 국내 금융기관) |
| `PRESENTATION.md` | C-Level 발표 10장 아웃라인 |
| `ROI.md` · `ROI_INPUTS.csv` | ROI 계산 구조·수식, 입력값 템플릿 |
| `BASELINE.md` | 측정 프로토콜과 기준값 기록 양식 |
| `RESULTS.md` | 결과 보고 양식 (측정 전) |
| `RETROSPECTIVE.md` | 회고 양식 (완료 후 작성) |
| `ADR/` | 설계 결정 기록 7건 |

## 7. 보류 목록 (웹 리서치 필요)

문서 안에서는 `> ⏸ 보류(웹 리서치 필요): …` 로 표시했다. 웹 리서치는 사용자 지시에 따라 나중에 수행한다.

| ID | 확인할 것 | 나오는 문서 |
|---|---|---|
| B-01 | Trivy 취약점 DB를 온라인 측에서 내려받아 폐쇄망에 반입·갱신하는 현행 절차와 명령 플래그 | SUPPLY_CHAIN, ARCHITECTURE |
| B-02 | cosign 키 기반 서명·검증 명령과 플래그, 키 파일 형식, 오프라인 검증 시 투명성 로그(Rekor) 조회를 끄는 방법 | SUPPLY_CHAIN, ADR-0002 |
| B-03 | Docker Compose 환경에서 미검증 이미지 실행을 막는 수단(Compose에는 쿠버네티스 admission controller가 없음) — 검증 래퍼 외의 표준 대안 존재 여부 | SUPPLY_CHAIN, ADR-0002 |
| B-04 | Langfuse v4 셀프호스트의 의존 구성요소(DB·큐·오브젝트 스토리지)와 이미지 목록, 외부 텔레메트리 송신을 끄는 설정 | ARCHITECTURE, ADR-0004 |
| B-05 | OpenObserve AGPL-3.0을 고객 폐쇄망에 함께 배포할 때의 의무 범위, SigNoz(MIT) 대안의 구성요소 | ADR-0004, PROPOSAL |
| B-06 | 번들 구성요소 전체의 현행 버전 고정값 (MLflow·Postgres·MinIO·DVC·Langfuse·OpenObserve/SigNoz·OTel Collector·Prometheus·Trivy·cosign) | ARCHITECTURE |
| B-07 | MinIO의 현행 라이선스와 고객 배포 시 조건, S3 호환 대안 | ADR-0003 |
| B-08 | 국내 금융·공공 분야 망분리·클라우드 이용 관련 규정의 현행 조항 | PROPOSAL, PRESENTATION |
| B-09 | 개인정보보호법(PIPA) 관련 조항의 현행 내용 (리서치에는 "on-shore 선호" 서술만 있음) | PROPOSAL |
| B-10 | 국내 클라우드(NCP·KT Cloud·NHN Cloud) GPU 가격·가용성 (리서치 공백) | ROI, PROPOSAL |
| B-11 | ROI 단가 기준: GPU 서버 구매가, 산업용 전기요금, 직무별 인건비 기준 | ROI |
| B-12 | 후보 모델의 라이선스 원문 재확인 (Phi-4 MIT, Qwen 계열 Apache-2.0, K-EXAONE-2.0 Apache-2.0, EXAONE-4.5 NC)과 재배포 조건 | ARCHITECTURE, PROPOSAL |
| B-13 | Hugging Face 캐시를 사전 적재한 뒤 오프라인 모드로 쓰는 환경변수·디렉토리 규칙 | ARCHITECTURE |
| B-14 | SBOM 형식(SPDX / CycloneDX) 선택과 생성 도구의 현행 사용법 | SUPPLY_CHAIN |
| B-15 | SLSA provenance 생성(docker buildx attestation 옵션)의 현행 사용법과 레벨 표기 | SUPPLY_CHAIN |
| B-16 | `docker network create --internal` 네트워크가 외부 통신(DNS 포함)을 어디까지 차단하는지, `unshare -n` 방식과의 차이 | ARCHITECTURE, BASELINE |
| B-17 | 부록 K8s 경로(k3s + GPU Operator + Cilium + DRA)의 현행 버전과 WSL2 지원 여부 | ARCHITECTURE 부록 |
| B-18 | distroless Python 이미지에서 CUDA 런타임 사용 가능 여부 | SUPPLY_CHAIN |

### 의존 대기 (웹 리서치가 아니라 다른 프로젝트 결과를 기다리는 항목)

| ID | 대기 대상 | 출처 |
|---|---|---|
| D-01 | 서빙 엔진 확정 | A1 `ENV_CHECK.md` |
| D-02 | 번들에 넣을 모델·정밀도 (13GB 안에 들어가는 조합) | A1 밀도 측정 결과 |
| D-03 | S2 관측 구성요소 포함 여부 | S2 완료 후 사용자 결정 |

보류 총 **18건** (B-01~B-18) + 의존 대기 3건.

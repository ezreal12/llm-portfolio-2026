# 아키텍처 설계서 — A3 AirgapStack

| 항목 | 내용 |
|---|---|
| 문서명 | 아키텍처 설계서 |
| 프로젝트 | A3 AirgapStack |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md` (요구사항 ID) · `SUPPLY_CHAIN.md` · `ADR/` · `BASELINE.md` |

---

## 1. 설계 원칙

| 원칙 | 내용 | 관련 요구사항 |
|---|---|---|
| 두 구역 분리 | **빌드 구역**(인터넷 가능)과 **설치 구역**(인터넷 차단)을 나눈다. 두 구역 사이를 오가는 것은 번들 하나뿐이다 | SFR-01, SFR-02 |
| 자기완결 | 설치 구역에서 필요한 모든 것(이미지·가중치·취약점 DB·공개키·설정)이 번들 안에 있다 | SFR-02, SER-05 |
| 검증 후 실행 | 이미지는 서명 검증을 통과해야 로드·기동된다 | SER-01 |
| 엔진 교체 가능 | 모델 호출은 OpenAI 호환 API 주소(`LLM_BASE_URL`) 하나로만 한다. 서빙 엔진이 바뀌어도 에이전트 코드는 그대로다 | SFR-03, IFR-01 |
| 셀프호스트 관측 | 추적·메트릭·로그를 외부 SaaS 없이 설치 구역 안에서 수집한다 | SFR-06, NFR-06 |

## 2. 전체 구성도

```mermaid
flowchart LR
  subgraph BUILD["빌드 구역 (인터넷 가능)"]
    SRC[소스·Dockerfile·Compose 정의]
    PULL[이미지·모델·의존성 수집]
    VDB[취약점 DB 다운로드]
    SCAN[Trivy 스캔]
    SIGN[cosign 서명 · SBOM · provenance]
    PACK[번들 패키저<br/>매니페스트·해시]
    SRC --> PULL --> SCAN --> SIGN --> PACK
    VDB --> SCAN
    VDB --> PACK
  end

  BUNDLE[(오프라인 번들<br/>이미지 tar · 가중치 · 취약점 DB<br/>공개키 · SBOM · 매니페스트)]
  PACK --> BUNDLE

  subgraph AIRGAP["설치 구역 (인터넷 차단)"]
    VERIFY[해시·서명 검증 게이트]
    LOAD[docker load]
    subgraph STACK["Docker Compose 스택 (internal 네트워크)"]
      AGENT[agent-api<br/>FastAPI :8400]
      ENGINE[llm-engine<br/>OpenAI 호환 :8001]
      MLF[mlflow]
      PG[(postgres)]
      MINIO[(minio)]
      LF[langfuse]
      OTEL[otel-collector<br/>:4317/:4318]
      PROM[prometheus :9090]
      OBS[openobserve 또는 signoz]
    end
    BUNDLE --> VERIFY --> LOAD --> STACK
    AGENT -->|LLM_BASE_URL| ENGINE
    ENGINE -->|모델 로드: alias champion| MLF
    MLF --> PG
    MLF --> MINIO
    AGENT -->|OTLP| OTEL
    OTEL --> LF
    OTEL --> OBS
    PROM -->|/metrics| AGENT
    PROM -->|/metrics| ENGINE
  end
```

ASCII 요약:

```
[빌드 구역] 수집 → Trivy 스캔 → cosign 서명/SBOM → 번들(매니페스트·해시)
                                                        │ (물리 반입)
[설치 구역] 해시·서명 검증 → docker load → compose up (internal 네트워크)
            agent-api ──LLM_BASE_URL──▶ llm-engine ◀── mlflow(alias) ── postgres/minio
               │ OTLP                                       
               ▼                                            
          otel-collector ──▶ langfuse (LLM 추적) / openobserve|signoz (메트릭·로그)
          prometheus ──scrape──▶ 각 서비스 /metrics
```

## 3. 구성요소

| 구성요소 | 역할 | 선택 근거 | 요구사항 | 결정 기록 |
|---|---|---|---|---|
| 번들 패키저 (빌드 스크립트) | 이미지 `docker save`, 가중치·의존성·취약점 DB·공개키·SBOM 수집, 매니페스트(파일명·SHA-256) 생성 | 자체 작성 (Python 3.12 또는 Bash) | SFR-01, NFR-05 | — |
| 검증 게이트 (설치 스크립트) | 매니페스트 해시 검증 → 각 이미지 cosign 서명 검증 → 통과한 이미지만 `docker load` | Compose에는 쿠버네티스식 admission controller가 없으므로 **설치 스크립트가 게이트 역할** | SER-01, SFR-02 | ADR-0002 |
| llm-engine | OpenAI 호환 API로 모델 서빙. 포트 8001 | 엔진은 A1 `ENV_CHECK` 결과(vLLM / SGLang / llama.cpp) | SFR-03, NFR-04 | ADR-0005 |
| agent-api | 예시 에이전트(FastAPI). `X-Tenant-ID`·`X-Request-ID` 수용, OTLP 전송 | 사용자 ★★★ FastAPI | SFR-04, IFR-01~03 | — |
| mlflow + postgres + minio | 모델 레지스트리. alias `champion`/`challenger`로 서빙 대상 지정·롤백 | 리서치: MLflow 2.20.x, 승격은 stage가 아니라 alias (`research_docker_containers.json` `_staleness`, PS) | SFR-05, NFR-03 | ADR-0003 |
| DVC | 가중치·데이터 버전 관리, 번들 수집 시 원본 추적 | 리서치 Option C의 `dvc pull` 패턴 | SFR-01 | ADR-0003, ADR-0006 |
| langfuse | LLM 호출 추적 (MIT, 셀프호스트, OpenTelemetry 기반 v4) | `P4_mlops/research_v2_helicone_langfuse_v447.json` (C) | SFR-06 | ADR-0004 |
| openobserve 또는 signoz | 인프라 메트릭·로그 | OpenObserve: Rust 단일 바이너리 + 오브젝트 스토리지, **AGPL-3.0** / SigNoz: MIT (`P6_integration/research_v2_openobserve_signoz_hyperdx.json`, C) | SFR-06 | ADR-0004 |
| otel-collector | OTLP 수신(4317/4318) → langfuse·인프라 관측으로 분기 | 통합 계약 v0 | IFR-03 | — |
| prometheus | 각 서비스 `/metrics` 수집 (9090) | 통합 계약 v0 | IFR-04 | — |

> ⏸ 보류(웹 리서치 필요): Langfuse v4 셀프호스트의 의존 구성요소와 외부 텔레메트리 송신 비활성 설정 [B-04]
> ⏸ 보류(웹 리서치 필요): 각 구성요소의 현행 버전 고정값 [B-06]

## 4. 네트워크와 외부 통신 차단

| 항목 | 설계 | 관련 요구사항 |
|---|---|---|
| Compose 네트워크 | 모든 서비스를 외부 경로가 없는 내부 네트워크(`internal: true`)에 둔다. 사용자 접속이 필요한 포트(agent-api 8400, 관측 UI)만 호스트에 노출 | SER-05 |
| 설치 시 차단 증명 | 설치 스크립트 전체를 **외부 통신이 불가능한 네트워크 네임스페이스**에서 실행해 `exit 0`을 확인한다 (예: Linux `unshare -n`으로 루프백만 있는 네임스페이스 생성) | SFR-02, SER-05 |
| 운영 중 차단 확인 | 각 컨테이너의 외부 연결 시도를 로그로 남기고 0건을 확인 | SER-05 |

> ⏸ 보류(웹 리서치 필요): `docker network create --internal`이 DNS·호스트 경유 통신까지 차단하는 범위와 `unshare -n` 방식의 차이, WSL2 mirrored 네트워킹 모드에서의 동작 [B-16]

## 5. 데이터 흐름

### 5-1. 번들 생성 (빌드 구역)

1. Compose 정의에 적힌 이미지를 다이제스트(이미지 내용의 해시)로 고정해 수집한다.
2. 모델 가중치를 수집한다 — 기본은 이미지에 포함(Option B), 대용량이면 별도 디렉토리 + init 단계에서 볼륨 적재(Option C) (`ADR-0006`).
3. 취약점 DB를 내려받고 Trivy로 각 이미지를 스캔한다. 결과 파일을 번들에 넣는다.
   > ⏸ 보류(웹 리서치 필요): Trivy 취약점 DB의 오프라인 반입·갱신 절차 [B-01]
4. 각 이미지에 SBOM·provenance를 붙이고 cosign 개인키로 서명한다. 개인키는 빌드 구역에만 둔다.
5. 매니페스트(번들 내 모든 파일의 SHA-256)를 만들고 매니페스트 자체도 서명한다.

### 5-2. 설치 (설치 구역)

1. 매니페스트 서명 검증 → 파일별 해시 검증.
2. 이미지별 cosign 서명 검증 (공개키는 번들에 포함). 실패한 이미지가 하나라도 있으면 설치 중단.
3. `docker load` → `docker compose up` (내부 네트워크).
4. MLflow에 번들 동봉 모델을 등록하고 alias `champion` 지정.
5. 헬스체크 전부 통과 시 `exit 0`.

### 5-3. 요청 처리 (운영)

`클라이언트 → agent-api(:8400, X-Tenant-ID/X-Request-ID) → llm-engine(:8001, OpenAI 호환) → 응답`
추적은 agent-api·llm-engine → otel-collector → langfuse / 인프라 관측. 메트릭은 prometheus가 수집.

### 5-4. 롤백

MLflow alias `champion`을 이전 버전으로 재지정 → 엔진이 새 alias 대상 가중치를 다시 로드. 재지정 시각부터 응답 모델이 바뀐 시각까지를 `BASELINE.md` M-05로 측정.

> 엔진이 alias 변경을 감지하는 방식(재시작 vs 동적 로드)은 엔진별로 다르다. 엔진 확정(D-01) 후 결정한다 **(추론)**.

## 6. 번들 구조

```
airgapstack-bundle-<버전>/
├── MANIFEST.json            # 파일 목록 · SHA-256 · 구성요소 버전
├── MANIFEST.json.sig        # 매니페스트 서명
├── keys/
│   └── cosign.pub           # 검증용 공개키 (개인키는 빌드 구역에만)
├── images/                  # docker save 결과 (이미지별 tar)
├── sbom/                    # 이미지별 SBOM
├── attestations/            # provenance
├── scan/                    # Trivy 스캔 결과
├── vulndb/                  # 오프라인 취약점 DB (설치 구역 재스캔용)
├── models/                  # 가중치 (Option C일 때)
├── compose/
│   ├── docker-compose.yml   # 다이제스트 고정
│   └── .env.template        # 비밀정보 없음. 설치 시 주입
└── scripts/
    ├── verify.sh            # 해시·서명 검증 게이트
    └── install.sh           # 검증 → load → up → 헬스체크
```

`scripts/`는 번들 구조 설명을 위한 목록이다. 설치 절차서는 작성하지 않는다(사용자 제외 지시: 운영 문서).

## 7. 모델과 GPU 메모리

| 후보 (리서치 수치) | VRAM | 라이선스 | 비고 |
|---|---|---|---|
| 7–8B AWQ INT4 / GGUF Q4_K_M | ~4.4–6GB | 모델별 | `research_practical_workflows.json` (PS) |
| 7–8B FP8 | ~8–8.5GB | 모델별 | 이 PC(Blackwell)는 FP8 지원 서술 있음 (`research_quantization_techniques.json`, PS) |
| Phi-4 14B Q4_K_M + 4K 컨텍스트 | ~10.2GB | MIT | `research_open_source_models.json` (PS) |
| 7–8B FP16 | ~14GB | — | **실가용 13GB 초과 → 불가** |

모델·정밀도 확정은 A1의 밀도 측정 결과(D-02)를 따른다.

> ⏸ 보류(웹 리서치 필요): Hugging Face 캐시를 사전 적재한 뒤 오프라인 모드로 쓰는 환경변수·디렉토리 규칙 [B-13]
> ⏸ 보류(웹 리서치 필요): 후보 모델 라이선스 원문 [B-12]

## 8. 이 PC 제약과 고객 환경의 차이

| 항목 | 이 PC (증명 환경) | 고객 환경 (가정) |
|---|---|---|
| OS | Windows 11 + WSL2 Ubuntu 24.04 | 네이티브 Linux 서버 **(추론)** |
| GPU | RTX 5060 Ti 16GB, 실가용 ~13GB, WDDM | 데이터센터 GPU 가능 |
| GPU 공유 | MPS 없음, NVML 프로세스별 VRAM N/A | 환경별 |
| 오케스트레이션 | Docker Compose | Compose 또는 Kubernetes (부록) |

## 부록 A. Kubernetes 경로 (클라우드 VM 또는 문서 설계 — 이 PC에서 구현하지 않음)

v1 설계(`../../PORTFOLIO_PROJECTS_EXPLAINED.md` v1, git `6636284`)의 구성을 **설계 문서로만** 남긴다. WSL2에서의 동작은 리서치에 없다(`INVESTIGATION_2026-10-05.md` §4-5).

| 계층 | 구성 | 비고 |
|---|---|---|
| 클러스터 | k3s 단일 노드 | |
| GPU | NVIDIA GPU Operator + DCGM | time-slicing 시 DCGM이 컨테이너별 메트릭을 귀속하지 못함 — *"DCGM-Exporter cannot attribute metrics to containers when time-slicing is active"* (`P4_mlops/research_kubernetes_gpu.json`, PS) |
| 네트워크 | Cilium (kube-proxy 대체, 사이드카 없음) | GPU pod 사이드카(Istio)는 KV 캐시 메모리를 줄이는 구성이라 제외 (`PORTFOLIO_PROJECTS.md` §1) |
| GPU 할당 | DRA(Dynamic Resource Allocation) ResourceClaim | 리서치 공백: end-to-end 예제 YAML 없음 |
| 서명 집행 | admission controller로 미서명 이미지 거부 | Compose 경로의 검증 게이트에 해당 |

> ⏸ 보류(웹 리서치 필요): k3s·GPU Operator·Cilium·DRA의 현행 버전과 WSL2 지원 여부 [B-17]

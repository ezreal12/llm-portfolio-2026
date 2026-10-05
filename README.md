# LLM 포트폴리오 · 이직 리서치

**최종 교정**: 2026-10-05 (채용 집계 재교정 · 포트폴리오 v2) · **리서치 수집**: 2026-09-29
**목적**: 한국 거주 개발자(풀스택 4년 + AI 에이전트 2년)의 LLM/AI 이직 준비

---

## 🚦 먼저 읽을 것 — 참조 순서

이 리포지토리는 **v1 → v2 → v3 → v4 → v4.1** 로 다섯 차례 덮어써졌고, **나중 버전이 앞 버전을 부정한 이력**이 있습니다.
순서를 틀리면 구버전·오판 데이터를 읽게 됩니다.

| 순위 | 대상 | 등급 |
|---|---|---|
| 1 | **`ERRATA_V4_1.md`** | `AUTHORITATIVE` — 충돌 시 이것을 따름 |
| 2 | **`P*/research_v2_*.json`**, **`P*/research_v3_*.json`** (35개) | `CURRENT` |
| 3 | **`P6_integration/INTEGRATION_MAP.md`** | `CURRENT_WITH_CAVEATS` — **§0.1 미검증 항목 표를 먼저 읽을 것** |
| 4 | `P*/research_*.json` (v1 30개) | `PARTIALLY_SUPERSEDED` — 각 파일 `_staleness` 블록 확인 |
| 5 | `job_market_analysis/jd_backups/**` | `PRIMARY_SOURCE` — 채용 판단의 유일한 근거, 수정 금지 |
| 6 | `job_market_analysis/CORRECTIONS_2026-10-03.md` (**§0 = 2026-10-05 추가 교정, 본문보다 우선**) + `user_match_v2.json` | `DERIVED_CORRECTED` |
| — | **`DATA_INDEX.json`** | 전 자산의 등급 색인. **파일을 열기 전에 여기서 등급 확인** |
| — | **`PORTFOLIO_PROJECTS.md`** | 포트폴리오 프로젝트안 **v2 (2026-10-05 재판정, 정본)** |
| — | **`projects/`** | 프로젝트별 착수 전 문서 일체(요구사항·아키텍처·ADR·명세·결과 양식) + 연동 계약. 안내는 `projects/README.md` |
| — | **`HANDOFF_2026-10-05.md`** | **최신 세션 인수인계서 — 대기 중인 결정(§5)부터 읽을 것** |
| — | **`WORKLOG.md`** | 작업 과정·오류·결정 기록 (최신 세션이 맨 위) |
| — | `INVESTIGATION_2026-10-05.md` | 2026-10-05 조사 전문 — PC 실측·채용 수요 재조사·리서치 기반 실행 가능성·JD 인용 대조 |
| — | `PORTFOLIO_PROJECTS_EXPLAINED.md` | v2 판정 해설 (용어·근거·이 PC 실행 가능성) |
| — | `JOB_CHANGE_INSIGHTS_2026-10-03.html` | 인사이트 보고서(브라우저에서 바로 열림, 2026-10-05 개정) |

### ⛔ 사용 금지

| 대상 | 사유 |
|---|---|
| `archive/verification_history_v1_v4/` (25개) | ERRATA가 신뢰 금지 선언. **`fabricated` 판정·`LATEST`/`PARTIAL` 등급·`confidence` 수치 사용 금지** |
| `P1_quantization/research_huggingface_quantization_api.json` | **자기모순 확정** — “AutoAWQ still the canonical path” vs 같은 묶음의 “AutoAWQ archived 2025-05-11”. 툴체인 서술 사용 금지 |
| `job_market_analysis/user_match_detailed.json` | 구 매칭 로직(기술 가중치 0%, 경력 2년 오설정). → `user_match_v2.json` |
| `runs/` | 세션 텔레메트리. 전 내용 SHA-256 리댁션되어 복원 불가 |

---

## 이 리포지토리의 핵심 교훈

> **검증 단계도 틀릴 수 있고, 검증의 오류는 원본의 오류보다 더 위험하다.**

v2 적대적 검증이 **“세션 중 확인하지 못함(could not verify)”을 “날조(fabrication)”와 같은 말로 표기**했습니다.
그 결과 실재하는 2026년 모델명·버전 **25건(고유 14개 항목)이 삭제**됐고, v3가 과잉 삭제를 발견하고
v4가 GitHub API·공식 문서로 직접 교차검증해 **전부 실재(날조 0건)**임을 확인한 뒤 복원했습니다.

**앞으로 검증할 때는 `UNVERIFIED`(확인 실패)와 `FALSE`(사실 아님)를 반드시 분리하십시오.**

같은 일이 2026-10-05에 집계 스크립트에서도 반복됐습니다. 2026-10-03에 만든 채용 집계가 **기술스택 태그를 자격요건으로 세는** 등의 결함 4건을 안고 있었고,
"GPU 자격요건 3건"과 "0건"이 같은 저장소에 함께 적혀 있었습니다(`job_market_analysis/CORRECTIONS_2026-10-03.md` §0).
**숫자가 판단 근거가 되면, 최소 한 항목은 공고 원문의 실제 섹션(자격요건/우대/주요업무)까지 내려가 확인하십시오.**

---

## 디렉토리 구조

```
.
├── README.md                              ← 이 파일 (진입점)
├── DATA_INDEX.json                        ← 전 자산 신뢰도 등급 색인
├── ERRATA_V4_1.md                         ← 최종 교정 기준 (AUTHORITATIVE)
├── JOB_CHANGE_INSIGHTS_2026-10-03.html    ← 최종 인사이트 보고서
├── INTEGRATED_DESIGN.json                 ← 6모듈 통합 설계 (2026-10-03 스택 갱신)
├── HANDOVER.md                            ← v1 인수인계 (설계 의도 파악용)
│
├── P1_quantization/        양자화·모델 압축      (v1 5 + v2 5)
├── P2_gpu_optimization/    GPU 저수준 최적화     (v1 5 + v2 5)
├── P3_evaluation/          LLM/RAG 평가          (v1 5 + v2 5 + v3 1)
├── P4_mlops/               MLOps/LLMOps          (v1 5 + v2 5 + v3 2)
├── P5_streaming/           실시간 스트리밍        (v1 5 + v2 5 + v3 1)
├── P6_integration/         시스템 통합            (v1 5 + v2 5 + v3 1 + INTEGRATION_MAP.md)
│
├── job_market_analysis/
│   ├── CORRECTIONS_2026-10-03.md           ← 교정 전/후 비교, TOP 15, 미해결 13건
│   ├── user_match_v2.json                  ← 신 매칭 (5.9~95.7%)
│   ├── scripts/01~07_*.py                  ← 재산출 전 과정 (07 = 검증, ALL PASSED)
│   └── jd_backups/                         ← JD 원문 76건 (PRIMARY_SOURCE)
│
├── archive/verification_history_v1_v4/     ← ⛔ 신뢰 금지 (이력 보존)
└── research_external/                      ← 부업 리서치 (별개 주제, 교정 범위 아님)
```

---

## 현재 상태 한 줄 요약 (2026-10-05)

- **리서치·설계는 완료, 코드 구현은 0%** — P1~P6 어디에도 `.py`/`Dockerfile`/`.yaml` 없음
- **GPU 커널 최적화(CUDA/Triton)·양자화는 채용 자격요건 0건** (전부 우대, 게이트 기업). 단 **LLM 추론 서빙은 자격요건 3건**(넥스트증권·세종분석연구원·모레) — 셋 다 사용자에게 경력/언어 게이트
- **최대 기회는 여전히 Evaluation** — 자격요건 8건 / 우대 3건 / 주요업무 6건, 한국어 심판 정렬 공개 데이터 0건
- **희소 자산은 자격요건보다 주요업무에 있다** — MCP 자격 1(신입)·주요업무 4(점수 1·3위 기업 포함) / 폐쇄망 자격 1·우대 1·주요업무 2
- **관측·보안·감사는 자격요건에 반복 등장** — Observability 5건, audit logging·tenant 격리·governance 3~4건
- **장비**: RTX 5060 Ti 16GB(실가용 ~13GB) + WSL2. MPS 없음, NVML 프로세스별 메모리 N/A (WDDM)
- **학사·코테는 실질 제약이 아님.** 진짜 제약은 **영어**(글로벌 최상단 5건)와 **경력 연수**(서빙 직군 4~5년↑)

포트폴리오 실행 계획은 `PORTFOLIO_PROJECTS.md` v2를 보십시오.

---

## 재현

```bash
# 채용시장 매칭 재산출 (01~06) + 검증 (07)
cd job_market_analysis
# 새 환경이면 먼저 베이스라인 스냅샷 복원 (scripts/_baseline/ 은 gitignore 대상)
mkdir -p scripts/_baseline
for f in user_match_detailed gap_analysis INTEGRATED_INSIGHTS; do git show bf71f92:job_market_analysis/$f.json > scripts/_baseline/$f.json; done
git show bf71f92:job_market_analysis/jd_backups/master_index.json > scripts/_baseline/master_index.json
python scripts/01_build_corpus.py && python scripts/02_profile.py && \
python scripts/03_score.py       && python scripts/04_company_size.py && \
python scripts/05_regenerate.py  && python scripts/06_report_data.py
python scripts/07_validate.py    # JSON 93개 + 건수 산술 + 공식 재현 + 원본 무변경

# 데이터 인덱스 재생성
python - <<'EOF'
import json; print(len(json.load(open('../DATA_INDEX.json',encoding='utf-8'))['modules']))
EOF
```

교정 내역 전체는 `git log` 와 베이스라인 커밋(`chore: 교정 전 베이스라인`) 대비 diff로 검토할 수 있습니다.

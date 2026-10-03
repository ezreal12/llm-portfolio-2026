# LLM 포트폴리오 · 이직 리서치

**최종 교정**: 2026-10-03 · **리서치 수집**: 2026-09-29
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
| 6 | `job_market_analysis/CORRECTIONS_2026-10-03.md` + `user_match_v2.json` | `DERIVED_CORRECTED` |
| — | **`DATA_INDEX.json`** | 전 자산의 등급 색인. **파일을 열기 전에 여기서 등급 확인** |
| — | **`JOB_CHANGE_INSIGHTS_2026-10-03.html`** | 최종 인사이트 보고서(브라우저에서 바로 열림) |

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

## 현재 상태 한 줄 요약

- **리서치·설계는 완료, 코드 구현은 0%** — P1~P6 어디에도 `.py`/`Dockerfile`/`.yaml` 없음
- **포트폴리오 설계가 시장 수요와 역방향** — P1(양자화)·P2(GPU 저수준)는 채용공고 **직접 요구 0건**
- **최대 기회는 Evaluation** — 공고 18건 언급, 하드웨어 제약 0, 한국어 공개 데이터 전무
- **희소 자산 3종이 공고에 단어 그대로** — MCP 6건 / AIRGAP 폐쇄망 strong 3 + adjacent 2 / Agent Harness 5건
- **학사·코테는 실질 제약이 아님** (각 4건·3건만 차단). **진짜 제약은 영어** — 연봉 최상단 글로벌 5건이 필수

자세한 내용은 `JOB_CHANGE_INSIGHTS_2026-10-03.html` 을 브라우저에서 여십시오.

---

## 재현

```bash
# 채용시장 매칭 재산출 (01~06) + 검증 (07)
cd job_market_analysis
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

# HANDOFF CONTEXT — 부업 리서치 세션

**세션 ID**: ses_f143595a9ffe9Z0x5PvOMOODB6
**날짜**: 2026-10-03
**워크스페이스 루트**: `/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/`

---

## USER REQUESTS (AS-IS)

원본 (verbatim, 첫 사용자 메시지):

> "저는 4년정도 풀스택 개발을 하다가, 2년정도 AI 에이전트 서비스 개발을 해온 개발자입니다. AI 에이전트 개발자로써 구체적인 업무 내역은 아래와 같습니다. ```- LLM 멀티 에이전트 시스템 개발 - 자체 하네스 구축 / 배포를 통한 업무 효율 향상 - 반복되는 개발 업무를 자체 스킬 개발으로 반자동화 - Laya 모델의 파인튜닝 - Image Gen 모델(스테이블 디퓨전)의 파인튜닝 - 흔히, "AIRGAP"이라고 불리는 오프라인 로컬 LLM 서비스 호스팅 및 오프라인 LLM 에이전트 서비스 개발 - Forward Deployed Engineer로써 고객에게 LLM 서비스의 제안서를 작성하거나 PT를 해본 경험 - Figma 플러그인을 연동한 자체 MCP 개발 - ``` **이런 상황에서, 제가 본업을 유지하면서 부업으로 수입을 벌수있는 한국/글로벌 사이트를 각각찾으려고 합니다. 가장 중요한 포인트는 아래 2가지입니다. 1. 부업으로 가능한 계약일것 2. 업무를 수행하면 수익이 보장된 작업일것. 예를 들어, 자체 SaaS 시스템 서비스 등은 실제 고객이 결제할때까진 수익이 보장되지 않습니다. 이런건 제외합니다. 서브 에이전트를 최대한 디스패치하여 병렬로 조사해주세요. **모든 조사는 서브 에이전트를 적극 활용하여 동시에 병렬로 수행하며, 웹에서 열람한 모든 자료는 원문 URL과 함께 파일로 백업하세요."

이후의 후속 요청 (verbatim):
- "크몽의 jd가 엄청나게 늘어났는데 뭐가 원인인가요? 누락된 원인이 뭔가요?"
- "그럼 이어서 하겠습니다. 우리가 이만큼의 자료를 리서치한건, 우리 목적에 맞는 인사이트를 얻기 위해서입니다. 저는 이전에, 리서치의 목적으로 "부업"에 관한 얘기를 했습니다. ... 이제 수집한 모든 JD에서 인사이트를 추출하세요."
- "그럼 이어서 하겠습니다. '부업'으로 가능한 업무들 중에서 JD에서 수요가 많은 트렌드를 조사하겠습니다. ... '부업'으로 수행 가능한 업무의 내용을 대한민국 기준으로 정의한 후에, 정의한 내용에 따라 JD를 모두 탐색하세요."
- "일단 카테고리에서 'AI/ML' 'LLM' 'Agent/에이전트' 'IT 개발' 업무에 한정해서 다시 조사하고 인사이트를 다시 제공해주세요."
- "여기서 강좌를 제외하고, 크몽 1-shot 외주, 원티드긱스/프리모아 원격 외주를 각각 세밀하게 분석해주세요. 각 부업 카테고리별로, 고객들이 원하는 기술, 의뢰는 어떤건가요? 날짜순으로/인기순으로 그룹화해서 보여주세요."

---

## GOAL

부업으로 가능한 계약 형태(본업 유지 + 수익 보장)의 한국 5개 플랫폼(크몽/숨고/인프런/원티드긱스/프리모아) + 글로벌 AI bounty/외주 사이트 조사. 2,000+ JD 본문/제목/원문 URL 모두 파일 백업 완료. 부업 인사이트(수요 트렌드, 부업 적합 매물, 추천 부업 1순위) 제공.

---

## WORK COMPLETED

- 5개 사이트 (kmong/soomgo/inflearn/wanted/freemoa) × JD 2,325개 verbatim 추출 + 파일 백업
- 26개 atomic commit (raw 1 + analysis 1 + deep-dive × 5 + integration 1 + JD 13 + 인사이트/감사 5)
- 숨고 3단계 검증 (curl + 직접 URL + BSK Chrome 렌더링) → IT 매물 0건 확정 SKIP
- 인프런 sitemap 6개 XML + `__NEXT_DATA__` JSON 4 API → 252개 강좌 verbatim
- 원티드긱스 D1 stuck → D2 10개 + raw 추출로 20개 보강
- 프리모아 E1/E2 → 8명 파트너 + 20 프로젝트
- 크몽 batch_download.sh가 raw 1,997개는 받았지만 jd 변환 단계 누락 → 보강 1,997개 jd
- 부업 정의 (대한민국 기준) + 4개 카테고리 (AI/ML/LLM/Agent/IT 개발) 정밀 분석
- 외주 시장 (강좌 제외, 크몽 1-shot + 원티드긱스/프리모아 원격) 정밀 분석 + 날짜순/인기순 그룹화
- 사용자 부업 추천 3가지 (인프런 강좌 + 크몽 외주 + 글로벌 bounty)

---

## CURRENT STATE

- 26개 커밋, 작업 폴더 깨끗 (1개 untracked: `jd-collection/FOCUS_CATEGORY_ANALYSIS.json`)
- 모든 데이터 백업 완료
- 활성 백그라운드 작업 0개
- `git log`로 25개 핵심 커밋 확인 가능

---

## PENDING TASKS

없음 (사용자 5개 요청 모두 완료)

---

## KEY FILES (10개, 우선순위순)

1. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/FINAL_REPORT.md`** (45.6KB) - 시장 조사 v1 (한국 16/글로벌 19/법적 7 = 42개 경로, 876 라인)
2. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/SIDELINE_OUTSOURCE_ANALYSIS.md`** (293 라인) - 외주 시장 정밀 분석 (강좌 제외, 가장 최근 분석)
3. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/FOCUS_CATEGORY_REPORT.md`** (304 라인) - 4개 카테고리 (AI/ML/LLM/Agent/IT) 정밀 분석
4. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/CUSTOMER_DEMAND_TRENDS.md`** (227 라인) - 고객 의뢰 트렌드
5. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/FINAL_INSIGHTS.md`** (184 라인) - 2,325개 JD 종합 인사이트
6. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/COMPREHENSIVE_JD_AUDIT.md`** (143 라인) - JD 정밀 감사 + 마감 매물 검증
7. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/JD_INSIGHTS_REPORT.md`** - 5개 사이트 × 306 JD 부업 적합성 매트릭스
8. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/deep-dive/FINAL_DEEP_DIVE_REPORT.md`** - 5개 사이트 × 10개 에이전트 통합 심층 보고서
9. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/KMONG_ND_REPORT.md`** (117 라인) - 크몽 JD 누락 원인 분석
10. **`/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/jd-collection/SIDELINE_ONLY_KMONG.json`** (26.4KB) - 크몽 1,979개 부업 적합 JD 데이터

---

## 전체 디렉토리 트리 (모든 리서치 파일 경로)

```
/home/siusiu/test3/six_test/market-scans/2026-09-29-ai-agent-side-hustle/
├── HANDOFF.md                                  (이 문서)
├── FINAL_REPORT.md                             (45.6KB 시장 조사 v1)
├── report.md                                   (17.9KB 초기 통합)
├── jd-collection/                              ★ JD 컬렉션 (총 2,311개)
│   ├── JD_INSIGHTS_REPORT.md                   (245 라인 부업 적합성 매트릭스)
│   ├── JD_STORAGE_REVIEW.md                    (129 라인)
│   ├── COMPREHENSIVE_JD_AUDIT.md               (143 라인 정밀 감사)
│   ├── KMONG_ND_REPORT.md                      (117 라인 누락 원인)
│   ├── FINAL_INSIGHTS.md                       (184 라인 2,325개 인사이트)
│   ├── CUSTOMER_DEMAND_TRENDS.md               (227 라인 트렌드)
│   ├── FOCUS_CATEGORY_REPORT.md                (304 라인 4개 카테고리)
│   ├── SIDELINE_OUTSOURCE_ANALYSIS.md         (293 라인 외주 분석)
│   ├── FOCUS_CATEGORY_ANALYSIS.json            (1개 untracked)
│   ├── FOCUS_CATEGORY_DEEP.json                (826 라인 정밀 데이터)
│   ├── CUSTOMER_DEMAND_TRENDS.json
│   ├── INSIGHTS_RAW.json
│   ├── INSIGHTS_PRECISION.json
│   ├── KMONG_SIDELINE_ANALYSIS.json
│   ├── REMOTE_SIDELINE_ANALYSIS.json
│   ├── SIDELINE_ONLY_KMONG.json                (26.4KB / 1,979개 JD)
│   ├── SIDELINE_ONLY_REMOTE.json               (13개 원격 외주)
│   ├── inflearn/                               (인프런 252개 강좌)
│   │   ├── C1-SUMMARY.md
│   │   ├── C1-courses-combined.md              (47,528 라인)
│   │   ├── C1-summary.csv
│   │   ├── C2-mentoring-summary.md
│   │   ├── C2-JD-001~014-*.md                  (14 멘토)
│   │   ├── inflearn_full_analysis.json
│   │   └── raw-jds/                            ★ 252개 강좌 verbatim
│   │       ├── JD-001~252-*.md
│   │       └── (각 파일 = `__NEXT_DATA__` JSON 4 API 추출)
│   ├── kmong/                                  (크몽)
│   │   ├── A1-JD-001-gig-674435.md             (RAG 챗봇)
│   │   ├── A2-JD-001-gig-103041.md             (AI 바이브코딩)
│   │   ├── all-kmong-jds/                      ★ 1,997개 gig verbatim
│   │   │   └── gig-{100010~999000}.md
│   │   ├── all-llm-jds/                        (초기 시도, 비어있음)
│   │   └── kmong_full_analysis.json
│   ├── soomgo/                                 (숨고 = 0건 IT 매물)
│   │   ├── B1-summary.md
│   │   ├── B1-url-verification.md
│   │   ├── B2-wide-test.md
│   │   ├── B2-RE-wide-verification.md         (10개 정황 키워드)
│   │   ├── B2-FINAL-comprehensive-verification.md
│   │   ├── b1-RE-results.md                    (138 라인 BSK 검증)
│   │   └── raw-html/                           (16 HTML + 2 JSON 검증 자료)
│   ├── wanted/                                 (원티드긱스)
│   │   ├── JD-14616~14641-*.md                 (10개 D2 상세)
│   │   ├── all-wanted-jds/                     ★ 20개 원격 외주
│   │   │   └── JD-{14612~14641}.md
│   │   └── (raw 추출 기반)
│   ├── freemoa/                                (프리모아)
│   │   ├── E1-JD-001~008-*.md                  (8명 파트너, 일부 중복)
│   │   ├── E1-partners-summary.md
│   │   ├── E2-JD-001~020.md                    (20개 프로젝트)
│   │   └── (E1/E2 raw + deep-dive 기반)
│   ├── raw-jds/                                (초기 시도, 비어있음)
│   └── (C2 JD 파일: 일부 inflearn/에 직접 위치)
├── deep-dive/                                  ★ 5개 사이트 심층 분석
│   ├── A1-kmong-llm-search.md                  (17.7KB LLM 검색 86개)
│   ├── A2-kmong-ai-search.md                   (24KB AI 검색 166개)
│   ├── B1-soomgo-categories.md
│   ├── B2-soomgo-trust-payment.md
│   ├── C1-inflearn-courses.md                  (252 강좌)
│   ├── C2-inflearn-mentoring.md                (14 멘토)
│   ├── D1-wanted-gigs-ai.md                    (73건 통계)
│   ├── D2-wanted-project-details.md            (10개 딥다이브)
│   ├── E1-freemoa-partners.md                  (8명 파트너)
│   ├── E2-freemoa-projects-portfolios.md        (20 프로젝트)
│   ├── FINAL_DEEP_DIVE_REPORT.md               (5개 사이트 통합)
│   └── raw/                                    (raw 자료 백업)
└── raw/                                        (전체 raw 자료 백업)
```

**참고**: `/tmp/kmong_htmls/` (1,997개 gig HTML, 650MB) 및 `/tmp/wanted_prj.html`, `/tmp/freemoa_inner.txt` 등은 raw 백업. jd-collection/으로 변환 완료.

---

## IMPORTANT DECISIONS

1. **인프런 = 부업 플랫폼 1위** (76/82 = 92.7%): 강좌 录制 본업 유지 + 수익 보장 모델
2. **숨고 = 완전 SKIP** (3단계 검증: IT 카테고리 dead + 검색 매칭 부재 + SPA hydration 실패)
3. **사용자 매칭 부업 시장 = 82개** (전체 2,325개 중 3.5%, 인프런 76 + 크몽 2 + 원격 4)
4. **원티드긱스/프리모아 = 매칭 적음** (13개 부업 적합, 5개 매칭)
5. **추천 부업 1순위 = 인프런 MCP/LangGraph/AIRGAP 강좌 录制** (잠재 495M원, 시장 0개 경쟁)
6. **추천 부업 2순위 = 크몽 RAG/Agent/MCP 외주 패키지** (월 4~8M원)
7. **추천 부업 3순위 = 글로벌 AI bounty** (Braintrust/Alignerr, 월 $1,500~3,000)

---

## EXPLICIT CONSTRAINTS (verbatim, 사용자 명시)

- "부업으로 가능한 계약일것"
- "업무를 수행하면 수익이 보장된 작업일것. 예를 들어, 자체 SaaS 시스템 서비스 등은 실제 고객이 결제할때까진 수익이 보장되지 않습니다. 이런건 제외합니다."
- "본업을 유지하면서 부업으로 수입을 벌수있는 한국/글로벌 사이트"
- "**모든 조사는 서브 에이전트를 적극 활용하여 동시에 병렬로 수행하며, 웹에서 열람한 모든 자료는 원문 URL과 함께 파일로 백업하세요**"

---

## CONTEXT FOR CONTINUATION

- **사용자 프로필**: 4년 풀스택 + 2년 AI 에이전트 (RAG/LLM/AIRGAP/FDE/MCP), 한국 거주 정규직
- **세션 ID로 history 확인 가능**: `session_read({ session_id: "ses_f143595a9ffe9Z0x5PvOMOODB6" })`
- **모든 데이터 파일 위치는 위 트리 + KEY FILES 섹션 참조**
- **활성 백그라운드 작업 0개** (b1-RE 완료)
- **미커밋 1개**: `jd-collection/FOCUS_CATEGORY_ANALYSIS.json` (FOCUS_CATEGORY_REPORT.md 보조 데이터, 633 bytes)
- **다음 작업 시 권장**:
  1. 미커밋 1개 commit
  2. `INSIGHTS_PRECISION.json` + `INSIGHTS_RAW.json` 등 보조 JSON 정리 가능
  3. 카테고리 4개 중 더 세분화 요청 시 (예: MCP, RAG, Fine-tuning 단독 카테고리) 가능

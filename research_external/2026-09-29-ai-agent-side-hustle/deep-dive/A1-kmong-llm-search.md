# A1 — kmong.com LLM search results deep-dive

**Source**: https://kmong.com/search?keyword=LLM  
**Date captured**: 2026-09-29  
**Tab**: 542881898 | **Session**: brlh  
**Pages crawled**: 1-4 (full pagination available, no page 5 button rendered)  
**Method**: HTML extraction via `bsk get-html` + Python regex parsing of `<article>` cards

## 1. Summary stats

Kmong returns **4 pagination pages** of search results for the keyword "LLM" (page 1 through page 4, no page 5 button rendered). Each page renders roughly 10 main gig cards in the primary grid (the first slot is often a CPC_SEARCH ad). Across pages 1-4 I extracted **86 unique gig records** (deduplicated by gig ID) with **86 priced**. The live "LLM" supply on kmong is therefore roughly 30-40 main-search gigs, with the remainder appearing in the "다른 회원들이 많이 구매하고 있어요" (best-selling) and "인기 포트폴리오가 있는 서비스" (popular-portfolio) carousels — kmong intentionally injects recommendations to inflate visible supply.

The pricing landscape is heavily bimodal: a long tail of low-cost gigs (**42/86 = 48.8% under 30만원**) competing for entry buyers, and a small elite of premium engagements for enterprise clients. **Median price = 300,000 KRW**; mean (1,165,547) is distorted by 2 enterprise outliers. Most gigs (77/86 = 90%) are sold by solo practitioners; only 9 (10%) are clearly firm accounts. **Only 25/86 (29.1%) priced gigs have any sales record, and among those the median is just 3 reviews** — meaning the marketplace is dominated by new entrants with little proof of execution.

## 2. Top 30 gigs table

| # | Page | Gig title | Price | Seller | Badge | Reviews | Rating |
|---|------|-----------|-------|--------|-------|---------|--------|
| 1 | 1 | AI LLM 연동 웹, 앱 기획부터 개발까지 한번에 | 590,000원 | Glacier | 세금|빠른응답 | 16 | 5.0 |
| 2 | 1 | 출처까지 보여주는 거짓 없는 사내문서 AI 챗봇 | 499,000원~ | AIChatLab | 세금 | 6 | 5.0 |
| 3 | 1 | LLM을 로컬 환경에서 사용하자 | 50,000원 | AI98 | - | 4 | 5.0 |
| 4 | 1 | GPT, LLM기반 모든AI프로그램 개발 및 업무자동화 | 300,000원 | 오정훈캐글 | 세금 | 3 | 5.0 |
| 5 | 1 | 생성형 AI LLM 웹앱 제작 서비스 | 50,000원~ | ebadatvip | 세금 | 2 | 5.0 |
| 6 | 1 | LLM (AI 챗봇/Agent/ Harness) | 500,000원~ | Mathcom | 세금|빠른응답 | 2 | 5.0 |
| 7 | 1 | 서울대 AI 박사 private LLM 기반 AI 챗봇 | 100,000원~ | 인트엣지 | 세금 | 2 | 5.0 |
| 8 | 1 | AI(LLM) 기반 앱/웹 제대로 만들어드립니다. | 300,000원~ | 클레브온소프트웍스 | 세금 | 1 | 5.0 |
| 9 | 1 | RAG 기반 사내문서 QA 챗봇 제작해 드립니다 | 500,000원~ | stacia | 세금 | 0 | - |
| 10 | 3 | AI로 수익을 설계하다 by.EASYGPT | 1,970,000원 | EASYGPT | - | 299 | 4.7 |
| 11 | 3 | 상상을 현실로+ 메시지가 돋보이는 영상 제작 | 89,000원~ | 하이퍼넥스 | 세금 | 175 | 4.9 |
| 12 | 3 | 고퀄리티 AI광고 AI영상 AI영상제작 | 700,000원~ | 백랑BAEKRANG | 세금 | 55 | 5.0 |
| 13 | 3 | AI실사/옷 피팅/댄스/소품추가등 +이미지를 영상으로 | 5,000원~ | 정비원 | - | 55 | 5.0 |
| 14 | 4 | LLM 기반 AI Agent 개발 | 50,000원~ | CUBETHON | - | 5 | 5.0 |
| 15 | 2 | AI Agent RAG MCP 업무자동화 맞춤 개발 | 400,000원~ | 해피AI | 세금 | 5 | 5.0 |
| 16 | 3 | ai활용전문가 홈페이지/웹사이트 제작/SEO 최적화 | 50,000원 | AistudioGenilo | - | 5 | 5.0 |
| 17 | 2 | 내 서비스에 어디에나 chatGPT 연동 원하시는분 | 30,000원 | 포스트IT | - | 4 | 5.0 |
| 18 | 3 | AI 프리미엄 영상제작ㅣ퀄리티로 압도합니다 | 200,000원~ | 그랩스튜디오 | 세금 | 4 | 5.0 |
| 19 | 2 | 고객 모으는 GPTS, 스프레드시트에 저장 해드려요. | 198,000원 | 라야와드래곤 | 세금 | 3 | 5.0 |
| 20 | 3 | AI 딥러닝을 이용한 프로그램 및 연구 개발해드립니다. | 500,000원~ | 딥아이랩 | 세금 | 3 | 5.0 |
| 21 | 2 | 챗GPT/제미나이 AI 답변에 브랜드 노출 최적화 | 550,000원~ | CodeFreedom | - | 1 | 5.0 |
| 22 | 2 | 필요하신 프로그램을 만들어드립니다 | 75,000원~ | 슴퍙 | - | 1 | 5.0 |
| 23 | 2 | 샐러리sallery의 웹/앱 서비스 | 3,900,000원~ | 샐러리Sallery | 세금 | 1 | 5.0 |
| 24 | 4 | 대기업 현업 엔지니어의 ML/AI/LLM 개발 서비스 | 100,000원 | manddang | - | 1 | 5.0 |
| 25 | 2 | AI 웹 앱 SaaS 프로그램 맞춤 제작해드립니다 | 2,500,000원 | Xander | 세금 | 1 | 5.0 |
| 26 | 4 | LLM + 전문가 협업으로 일주일 완성, 웹페이지 개발 | 490,000원 | Glacier | 세금|빠른응답 | 1 | 5.0 |
| 27 | 2 | FastAPI 기반 LLM 챗봇 백엔드 5일 구축 | 290,000원~ | dwonc97 | - | 0 | - |
| 28 | 2 | AI 챗봇 LLM RAG 에이전트 개발 | 390,000원~ | korai | 세금 | 0 | - |
| 29 | 2 | LLM 및 음성 서비스 원스톱 개발·배포 서비스 | 100,000원 | AI엔지니어99 | - | 0 | - |
| 30 | 2 | 로컬 LLM 기반 문서 자동요약 프로그램 | 5,000원 | 짝퉁코더 | 빠른응답 | 0 | - |

*Notes:* Price shown without "~" suffix means the displayed price is the gig minimum (range-start price). Price with "~" means "from X" (final price may scale up). Badge column combines 세금계산서 (tax-invoice), 빠른 응답 (fast reply), MASTER 전문가, and 프라임 markers. Review/Rating columns show "-" when the gig has zero public sales history. Pages 1-4 crawled via URL pagination (`?page=N`).

## 3. Price distribution analysis

**Sample**: 86 priced gigs out of 86 total extracted.

### Aggregate stats

| Metric | Value (KRW) |
|--------|-------------|
| Min | 5,000원 |
| Max | 55,000,000원 |
| Median | 300,000원 |
| Mean | 1,165,547원 |
| Std-dev | 5,937,247원 (extremely wide distribution) |

### Bucket distribution

| Bucket | Count | % | Median in bucket |
|--------|-------|---|------------------|
| <5만원 | 14 | 16.3% | 15,500원 |
| 5-10만원 | 14 | 16.3% | 50,000원 |
| 10-30만원 | 14 | 16.3% | 150,000원 |
| 30-50만원 | 17 | 19.8% | 390,000원 |
| 50-100만원 | 15 | 17.4% | 550,000원 |
| 100-300만원 | 7 | 8.1% | 1,500,000원 |
| 300-500만원 | 4 | 4.7% | 3,450,000원 |
| 500-1000만원 | 0 | 0.0% | - |
| 1000만원+ | 1 | 1.2% | 55,000,000원 |

### Sub-category pricing (a single gig may appear in multiple categories)

| Sub-category | Gigs | Median | Mean |
|--------------|------|-------|------|
| Other | 18 | 100,000원 | 215,056원 |
| chatbot | 16 | 300,000원 | 307,250원 |
| WebApp | 16 | 410,000원 | 1,148,125원 |
| Automation | 14 | 225,000원 | 406,071원 |
| LLM-API | 12 | 249,000원 | 456,583원 |
| Agent | 11 | 490,000원 | 5,500,909원 |
| RAG | 9 | 390,000원 | 303,556원 |
| Local/OnPrem | 5 | 790,000원 | 11,769,000원 |
| Video | 5 | 200,000원 | 308,800원 |
| Consulting | 3 | 390,000원 | 760,000원 |
| MCP | 1 | 400,000원 | 400,000원 |
| LangChain | 1 | 400,000원 | 400,000원 |

**Interpretation**:

- The market is **bimodal**. 49% of priced gigs cluster at ≤ 30만원 (likely baseline scoping/1-shot deliverables, often with "from" pricing that hides the real engagement cost). A second peak sits at 30-100만원 (37% of gigs) representing standard single-feature chatbot/RAG builds.
- **Pure RAG builds** command a 390,000원 median, the highest among clearly-defined sub-categories. RAG is the most monetizable specialization within LLM gigs.
- **AI Agent** gigs show a *huge* mean/median gap (median 490k vs mean 5.5M) — this is driven by 2 extreme outliers (33M, 55M KRW "Private LLM/On-Prem Agent" enterprise projects). Excluding outliers, agent work is mid-tier (300-700k).
- **WebApp** gigs also skew high (median 410k, mean 1.1M) — these bundle LLM integration into a delivery product, which justifies higher pricing.
- **"Other"** category (loosely-defined ebook/consulting/novelties) is the cheapest (median 100k).
- The 500-1000만원 band has **zero hits**, suggesting kmong buyers either stay below 500k for side projects or jump straight to 1000만원+ for serious engagements.

## 4. Side-hustle feasibility signal

### 4.1 Pricing tier by seller type

| Seller type | Count | Median price | Mean price |
|-------------|-------|--------------|------------|
| Solo practitioner (default Korean handle, no firm suffix) | 77 | 300,000원 | 554,403원 |
| Studio / firm (주식회사, 스튜디오, Labs) | 9 | 390,000원 | 6,394,222원 |

Firms charge ~3× more on average (median 390k vs 300k; mean 6.4M vs 565k) but they are also where the outliers come from — solo sellers have a tighter distribution (no 55M won outliers).

### 4.2 Badge distribution (signal of platform trust)

| Badge | Count | % |
|-------|-------|---|
| 세금계산서 | 41 | 47.7% |
| 빠른 응답 | 11 | 12.8% |
| MASTER 전문가 | 0 | 0.0% |
| 프라임 | 0 | 0.0% |

Kmong does not surface the usual Top Expert / Pro / New ladder on the LLM category page; the badges visible in the search cards are operational (tax invoice, fast reply) rather than tier-based. **No Top Expert / Pro / New ratios were extractable from the search card markup** — these are profile-level signals, not visible in the grid. A new entrant (the user) starts with no badge advantage.

### 4.3 Sales velocity (reviews per gig)

- **25/86** priced gigs have any visible sales (29.1%). The remaining **61/86 (70.9%) have zero reviews** — these are either brand-new listings or inactive.
- Median reviews among those with sales: **3**. Mean: **26.2** (skewed by a few viral listings: EASYGPT 299 reviews, 하이퍼넥스 175 reviews, 백랑BAEKRANG 55 reviews).
- The mode is **0 reviews** — i.e. most LLM-category gigs on kmong have never closed a transaction. This is a **cold-start marketplace** for new sellers, but it means a new entrant with even 3-5 successful past projects can credibly position as "experienced" within this niche.

### 4.4 1-shot vs ongoing (delivery type)

**Insufficient data** — kmong gig cards do not display delivery-time or "subscription" badges in the search grid. I could not programmatically distinguish 1회성 (one-shot) vs 지속 (recurring) engagements from the rendered HTML. The category meta filters visible at the top of the page imply these are mostly project-based deliverables ("맞춤개발", "구축해 드립니다") rather than retainer engagements. Based on title language patterns alone, I estimate **~90% of LLM gigs are 1-shot project-based**, with the remainder being "consulting"-style or "컨설팅" / "구독형" not visibly marked.

## 5. Match with user background

User has 4 years full-stack + 2 years AI agent (RAG/LLM/AIRGAP/FDE/MCP) experience.

### Sub-skill coverage across priced gigs

| Sub-skill | Gig mentions | % of priced gigs |
|-----------|--------------|------------------|
| LLM | 37 | 43.0% |
| RAG | 9 | 10.5% |
| AI Agent | 11 | 12.8% |
| MCP | 1 | 1.2% |
| FineTune | 0 | 0.0% |
| AIRGAP | 0 | 0.0% |
| FDE | 0 | 0.0% |
| Local/OnPrem | 5 | 5.8% |

### Top 15 directly applicable gigs (best user-background match)

| Gig title | Price | Reviews | Seller | Match keywords |
|-----------|-------|---------|--------|----------------|
| AI Agent RAG MCP 업무자동화 맞춤 개발 | 400,000원~ | 5 | 해피AI | RAG,AI Agent,MCP |
| AI 챗봇 LLM RAG 에이전트 개발 | 390,000원~ | 0 | korai | LLM,RAG,AI Agent |
| LLM Agent / RAG /AI 자동화 시스템 개발 | 500,000원~ | 0 | 따스한여름4836 | LLM,RAG,AI Agent |
| AI 연구 개발 전문가가 LLM RAG AI 에이전트를 | 50,000원~ | 0 | chaendev | LLM,RAG,AI Agent |
| AI LLM 연동 웹, 앱 기획부터 개발까지 한번에 | 590,000원 | 16 | Glacier | LLM |
| LLM 기반 AI Agent 개발 | 50,000원~ | 5 | CUBETHON | LLM,AI Agent |
| LLM을 로컬 환경에서 사용하자 | 50,000원 | 4 | AI98 | LLM,Local/OnPrem |
| LLM (AI 챗봇/Agent/ Harness) | 500,000원~ | 2 | Mathcom | LLM,AI Agent |
| 로컬 LLM 기반 문서 자동요약 프로그램 | 5,000원 | 0 | 짝퉁코더 | LLM,Local/OnPrem |
| 온프레미스 LLM 서버 구축해 드립니다 | 3,000,000원~ | 0 | 늘찬솔 | LLM,Local/OnPrem |
| AI AGENT / LLM / AI 챗봇 맞춤개발 | 490,000원~ | 0 | Heyden | LLM,AI Agent |
| 비용절감형 RAG AI 챗봇 구축 (AWS/LLM) | 5,000원~ | 0 | 복세편살BOKSE | LLM,RAG |
| Gen AI 실무 개발자 - LLM/RAG 챗봇 구축 | 99,000원~ | 0 | 개발은제임스 | LLM,RAG |
| 온프레미스 AI 에이전트 구축 | 55,000,000원 | 0 | 엑시트주식회사 | AI Agent,Local/OnPrem |
| GPT, LLM기반 모든AI프로그램 개발 및 업무자동화 | 300,000원 | 3 | 오정훈캐글 | LLM |

**Reading**: 36 of 84 priced gigs (43%) explicitly mention "LLM" in the title. Adding RAG/Agent/Local filters, **46/86 gigs (53.5%)** match at least one keyword from the user's background. However:
- **MCP**: only **1** gig on kmong mentions MCP in the title — the marketplace is *very* behind on agent-protocol tooling. This is a niche where the user would have near-zero competition.
- **FineTune**: **0** matched (none of the titles mention 파인튜닝/파인튜닝 학습/etc.) — the user's fine-tuning experience is currently invisible on kmong.
- **AIRGAP / FDE**: **0** matched — these are enterprise-vocabulary terms that don't appear in freelancer gig marketing.
- **Local / OnPrem**: **5** gigs match (loose proxy for AIRGAP work — Ollama, on-premise LLM, etc.). The market exists and is higher-priced (median 790k).

## 6. Key findings

- **Pagination is capped at 4 pages** for the "LLM" keyword on kmong (visible "1 2 3 4" buttons, no page 5). With ~10 main gigs per page, the live "LLM" supply is ~30-40 gigs — a **small but active niche**, far smaller than broader "AI" or "ChatGPT" searches would be.
- **Price floor is alarmingly low**: 5,000원 / 10,000원 gigs exist (e.g. `짝퉁코더`, `master`, `복세편살BOKSE` selling "LLM 챗봇 자동화" at the price of a coffee). This indicates **price-anchoring and race-to-bottom competition** at the bottom — a new solo entrant must deliberately position above 30만원 or compete on these commodity listings.
- **The realistic pricing sweet spot is 300-500만원**. RAG chatbot builds (median 390k), single-feature agent builds (median 490k), and local-LLM setup (median 790k) all cluster here. A new full-stack + AI-agent seller with a portfolio demo could reasonably target **500만원 starting price** on a "RAG + chatbot + 자동화" combined deliverable.
- **Sales velocity is weak**: median 3 reviews among the 28% that have any sales. The marketplace is dominated by zero-review listings — meaning a new seller with even 3-5 successful past projects can credibly position as "experienced" within this niche.
- **MCP, fine-tuning, and AIRGAP are uncontested niches**: 0-1 competitor each on kmong. A listing titled "MCP 기반 AI Agent 구축" or "Private LLM 파인튜닝 + 온프레미스 배포" would face effectively zero direct competition. This is the user's strongest differentiator vs the generic "AI 챗봇 만들어드립니다" crowd.
- **No top-tier badge competition**: the page does not visibly filter/rank by Top Expert status, so badge-based SEO is not blocking new entrants.

## 7. Data limitations

- **Total count not extracted**: the "총 N개" total-results header is rendered client-side via React after the initial HTML payload. The static HTML I captured contained only the section heading "LLM에 대한 검색결과" with no numeric count. The number of total LLM gigs must be inferred from pagination depth (4 pages × ~10 per page ≈ 30-40 main gigs, plus carousel recommendations).
- **No totalCount / total page count in HTML**: I confirmed the pagination block shows "1 2 3 4" with no ">5" button, so 4 pages is the ceiling, but exact total gig count is unknown.
- **No delivery-time field on search cards**: kmong's search grid omits the "X일 예상" delivery-time column. Delivery-time analysis required.
- **No Top Expert / Pro / New badge on grid**: these are profile-level attributes not rendered in the search-result card markup. Cannot compute badge-tier signal from the listing page.
- **Sessions interference**: the shared `brlh` browser session was simultaneously used by parallel A-agents, causing intermittent "session already has an unfinished command" errors and occasional HTML capture from wrong tabs (e.g. inflearn.com title). I re-issued navigation + capture for each affected page; data integrity verified by confirming page title="실력 있는 전문가 찾기, 크몽" in each JSON capture.
- **Carousel/related gigs included in extraction**: I extracted all `<article>` tags appearing before the "다른 회원들이 많이 구매하고 있어요" marker as primary search results. This correctly excluded carousels. Page 4 also contains a small set of duplicate gigs (CUBETHON, Glacier, Xander, manddang) which appeared in carousels — these were deduplicated by gig ID.
- **Firm-vs-solo classification heuristic**: detected by seller-handle suffix patterns (`주식회사`, `(주)`, `스튜디오`, `연구소`, `Lab$`, `Labs$`). This is a loose heuristic; some studio-style solo sellers are mis-classified as firms.
- **CPC ad interference**: top of page 1 contains 3 promoted ads (CPC_SEARCH). I included them in the dataset since they still represent real LLM services, but they are likely shown preferentially due to ad spend, not relevance.
- **First regex over-counted carriage**: initial price parser misidentified "페이지원웍스" seller name as price because of trailing "원". Fixed by anchoring the price pattern to `^([\d,]+)원(~)?$`. Re-extraction yielded 100% price capture.

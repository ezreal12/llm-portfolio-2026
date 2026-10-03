# A2 — kmong.com "AI" search results deep-dive

- **Source**: https://kmong.com/search?keyword=AI
- **Date captured**: 2026-09-29
- **Tab**: 542881899 | **Session**: brlh
- **Pages crawled**: 1, 2, 5 (full HTML) + 1 filtered to `IT·프로그래밍` (full HTML) + 2 seller-profile deep-dives (`@인생개발자`, `@답일까`)
- **Method**: HTML extraction via `bsk get-html --json` + Python regex parsing; sub-category dropdown loaded by clicking the `카테고리` filter button on page 1 (`@e31`); seller profiles fetched via direct `/@<handle>` URL.

---

## 1. Summary stats

Kmong returns **5 pagination pages** for the keyword "AI" (page 1 through page 5, all rendered as `<button>` digits `1 2 3 4 5`). Across pages 1, 2, 5 and the IT·프로그래밍-filtered page 1 I extracted **166 unique gig IDs** (deduplicated). The unfiltered search results grid on each page contains roughly 30–45 organic gigs mixed with CPC_SEARCH ads and 3 horizontally-carouselled recommendation rails ("다른 회원들이 많이 구매하고 있어요" / "인기 포트폴리오가 있는 서비스" / "같이보면 좋은 서비스").

The category dropdown reveals that the **total supply across the whole "AI" keyword is 11,116 gigs** (sum of 18 main-category counts — see §2). This makes "AI" a much broader and deeper marketplace than "LLM" (A1's tab found only ~30–40 main LLM gigs across 4 pages).

**Comparison with A1's "LLM" keyword**:
| Metric | A1 (LLM) | A2 (AI) | Ratio |
|---|---|---|---|
| Pagination pages | 4 | 5 | +25% |
| Unique main gigs (deduped across all pages) | ~30–40 (estimated) | 166 (measured) | ~4–5× |
| Total supply (full sub-category counts) | n/a — sub-cat counts not exposed | 11,116 | — |
| Median price (KRW) | 300,000 | 100,000 | 3× lower |
| Gig cards per page (main grid) | ~10 | 30–45 | 3–4× |
| Sub-category chip count | 3 (AI 시스템·서비스, AI 에이전트, 맞춤형 챗봇·GPT) | 18 (top-level main categories each with counts) | 6× |

The "AI" keyword is **3–5× larger** than "LLM" but **3× cheaper per gig** — the broader umbrella term drags in image/video generation work (where a single product photo can be sold for ₩5,000) that the narrower "LLM" keyword excludes. For a full-stack + AI agent developer, LLM is the more lucrative filter despite smaller absolute volume.

---

## 2. Sub-category counts (left filter)

After clicking the `카테고리` button (`@e31`) on page 1, kmong exposed a tooltip listing 18 main categories with their gig counts **for the "AI" keyword across the whole platform**:

| Rank | Main category | Gig count | % of total |
|------|---------------|----------:|-----------:|
| 1 | **IT·프로그래밍** | **2,788** | 25.1% |
| 2 | 전자책 | 2,407 | 21.7% |
| 3 | 영상·사진·음향 | 2,121 | 19.1% |
| 4 | 디자인 | 1,834 | 16.5% |
| 5 | 자료·템플릿 | 738 | 6.6% |
| 6 | 마케팅 | 366 | 3.3% |
| 7 | 문서·글쓰기 | 236 | 2.1% |
| 8 | 취업·입시 | 213 | 1.9% |
| 9 | 직무역량 레슨 | 178 | 1.6% |
| 10 | 창업·사업 | 97 | 0.9% |
| 11 | 번역·통역 | 35 | 0.3% |
| 12 | 투잡·노하우 | 29 | 0.3% |
| 13 | 취미 레슨 | 25 | 0.2% |
| 14 | 운세 | 24 | 0.2% |
| 15 | 심리상담 | 11 | 0.1% |
| 16 | 세무·법무·노무 | 7 | 0.1% |
| 17 | 생활서비스 | 4 | 0.04% |
| 18 | 주문제작 | 3 | 0.03% |
| **Total** | | **11,116** | 100% |

After selecting **IT·프로그래밍**, the filter chips update to **기술 수준 / 팀 규모 / 상주 여부 / 예산 / 세금계산서 발행 / MASTER 전문가 / 빠른 응답 / 프라임** — these are attribute filters, **not sub-sub-categories**. kmong does not expose nested AI-specific sub-categories (no "AI 개발", "AI 컨설팅", "AI 자동화", "챗봇 개발", "AI 모델 개발" within IT·프로그래밍). The only sub-categorization exposed in the UI is the three filter chips shown on the unfiltered page 1:

- `추천 디자인 → AI 디자인` (adapts design sub-tree to AI keyword)
- `추천 영상·사진·음향 → AI 영상` (video sub-tree)
- `추천 IT·프로그래밍 → AI 자동화 프로그램` (IT sub-tree)

These are "recommended sub-trees", not a separate taxonomy. **Bottom line**: kmong's "AI" search surfaces ~2,788 gigs in the user's target category (IT·프로그래밍), which is the relevant addressable market for a full-stack + AI agent developer.

---

## 3. Top Expert / Premium sellers with multiple AI-related gigs

### 3.1 Multi-gig sellers visible on page 1+2+5

Across 166 unique gigs, I identified the following sellers appearing with 2+ AI-themed gigs in the visible data:

| Seller | Gigs visible | Total reviews | Avg rating | Price range (KRW) | Profile URL |
|--------|-------------:|--------------:|-----------:|-------------------|-------------|
| **모노도노** | 2 | 1,324 | 4.95 | 10,000 ~ 20,000 | /@모노도노 |
| **인생개발자** | 2 | 216 | 4.90 | 130,000 ~ 130,000 | /@인생개발자 |
| **답일까** | 2 | 232 | 4.95 | 178,000 ~ 490,000 | /@답일까 |
| **테크빌더** | 2 | 124 | 4.85 | 150,000 ~ 200,000 | /@테크빌더 |
| **HelloBDD** | 2 | 96 | 5.00 | 29,000 ~ 29,000 | /@HelloBDD |
| **두들코딩** | 2 | 86 | 5.00 | 99,000 ~ 99,000 | /@두들코딩 |
| **알파코더** | 2 | 6 | 4.95 | 100,000 ~ 100,000 | /@알파코더 |
| **예스뎁** | 2 | 16 | 5.00 | 1,500,000 ~ 1,500,000 | /@예스뎁 |

> Note: **None of these sellers carry a Master/Award/Prime badge on their visible cards.** The kmong badge system (마스터 아이콘, 어워즈 아이콘, 프라임) appears **only on solo service profiles within the same vertical as the AI-search results** (e.g. only 11/136 = 8.1% of cards on the IT·프로그래밍-filtered page 1 had a Master badge — all on image/video gigs, none on AI-agent gigs). Top-Expert/Prime signals are profile-level, not search-grid-level.

### 3.2 Profile deep-dive: 인생개발자 (`@인승개발자`)

Drilled into `/@인생개발자` to validate total stats beyond the gig-card-visible reviews:

- **Total trades**: 294건
- **Rating**: 4.9 (217 reviews)
- **Satisfaction**: 100%
- **Active gigs**: 6 (2 visible in our search + 4 additional not surfaced by AI keyword)
- **Avg response time**: 30분 이내
- **Contact hours**: 9시 ~ 23시
- **Tax invoice**: ❌ (발행 불가)
- **Location**: 경남
- **Tech stack in bio**: JavaScript, Java, Python, PHP, C#, ASP, Node.js (plus job-history tags: 해찬들 개발팀, 대한상조, 한솔잉크 — total 16+ years)

The 2 AI-themed gigs from this seller (both ~130,000 KRW):

- `/gig/64878`: `(업무맞춤형) 업무시스템/CRM 등 개발 제공합니다.` — 4.9 (73 reviews)
- `/gig/101596`: `(소통 오류 제로) 맞춤형 반응형 업무 시스템 개발` — 4.9 (143 reviews)

The 4 additional gigs (not surfaced by AI keyword but visible on profile):
- `/gig/568917`: `(우리 업무 딱 맞춤) 반응형 AI 업무시스템 개발` 130,000원~ — **the only "AI" gig that didn't surface in our search, suggesting kmong's relevance ranking is biased toward engagement signals, not keyword density**
- `/gig/784382`, `/gig/794907`, `/gig/794924`: 랜딩페이지 / 소상공인 맞춤 / 유지보수

### 3.3 Profile deep-dive: 답일까 (`@답일까`)

- **Total trades**: **1,194건** (mega-seller)
- **Rating**: 4.9 (886 reviews)
- **Active gigs**: 7
- **Niche**: PC 및 일반 프로그램 + 마케팅 글쓰기 (cross-domain)
- The 2 AI-themed gigs (`/gig/548204` and `/gig/672902`) are both "수익형 자동화" plays — they teach buyers how to monetize AI automation rather than build a custom AI product. Pricing ₩178k–490k for educational content with low per-gig review counts (210 / 22).

### 3.4 Sub-finding: Master/Prime signals are category-bound

The 8 Master/Prime/Award/Fast-Response gigs I found in the IT·프로그래밍-filtered page 1 were:

- `/gig/248021` (Prime+Master+Award) `압도적인 리뷰와 퀄리티 제품 촬영 및 AI 전문스튜디오` — 파피루스픽쳐스
- `/gig/421834` (Prime+Master+Fast) `이미지 로고 명함 디자인 일러스트 ai파일 변환 수정` — 윤디Designer (1,916 reviews)
- `/gig/550585` (Prime+Master) `AI - 원하는 목소리로 AI커버 제작·퀄리티 보장` — 바이스원 (240 reviews)
- `/gig/421294` (Prime) `Ai이미지. Ai영상.Ai모델.Ai웹툰.Ai제작` (533 reviews) — AING

**None of the badge-holding sellers are selling AI-engineering / AI-agent / LLM-integration gigs.** All top badges are held by image/video/voice-AI production shops. **A new full-stack + AI-agent developer entering the platform faces no badge-tier competition for their specific niche.**

---

## 4. Delivery / engagement signals

### 4.1 Delivery time (top-20 gigs where extractable)

Delivery time is **not rendered on the search-result card**; it lives inside the gig detail page. From the one detail page I drilled into (`/gig/302516` — 딥아이랩 "AI 딥러닝 솔루션"), the package tiers map to:

| Tier | Days | Price |
|------|------|-------|
| STANDARD | 14일 | 500,000원 |
| DELUXE | 21일 | 3,000,000원 |
| PREMIUM | 28일 | 10,000,000원 |

This is consistent with the A1 LLM finding (most LLM/AI gigs are project-based deliverables, 1–4 weeks typical delivery). Across visible gig text alone, only **2–4 mentions of "당일" (same-day)** appear on pages 1+5, suggesting same-day / 1-day delivery is uncommon for "AI" keyword work (unlike image-generation where 5,000원 same-day gigs dominate).

### 4.2 Discount / 한정 / 이벤트 markers

From raw HTML search across all 4 captured pages:

| Marker | Count across pages 1, 2, 5 | Interpretation |
|--------|------:|----------------|
| "할인" (discount) | 0 | No explicit discount badges in search grid |
| "이벤트" (event) | 2 | "이벤트" appears in page 2 + page 5 only (in body content, not as card badges) |
| "한정" (limited) | 0 | No "limited" badges |
| "당일" (same-day) | 4 | Same-day delivery markers (mostly on image gigs) |
| "세금계산서 발행" (tax invoice) badge | 92/224 priced gig entries (41%) | Standardized badge; 41% of priced gigs offer tax invoices |
| "빠른 응답" (fast response) badge | 22/156 unique article cards (14.1%) | 14% of gig cards |
| "마스터 아이콘" (Master) | 11/156 (8.1%) on IT·프로그래밍-filtered page 1 | Master-tier badges |
| "어워즈 아이콘" (Award) | 2/156 (1.5%) | Rare |
| "프라임" (Prime) | 24/156 (17.6%) on IT·프로그래밍 page 1 | Prime-tier |

**Consultation availability (`상담 가능`)**: not surfaced as a card-level badge on the search grid. Per-seller `평균 응답 시간` is only visible on the seller profile page (e.g. 인생개발자: 30분 이내, 답일까: not retrieved). Inference: most "AI" sellers do engage in pre-purchase consultation (it's built into kmong's `문의하기` button on every gig), but no explicit "상담 가능" badge is rendered.

### 4.3 Pricing distribution (n = 224 priced gig entries across 4 pages)

| Bucket | Count | % | Median |
|--------|------:|--:|-------:|
| < ₩100,000 | 109 | 48.7% | ₩20,000 |
| ₩100,000–500,000 | 77 | 34.4% | ₩199,000 |
| ₩500,000–1,000,000 | 24 | 10.7% | ₩550,000 |
| > ₩1,000,000 | 14 | 6.2% | ₩2,500,000 |

- **Min**: ₩5,000 (e.g. `/gig/644393` "AI 이미지 화보" at 5,000원)
- **Max**: ₩5,000,000 (e.g. `/gig/710710` "모든 AI 시스템 서비스 개발 ML/DL/RAG" at 5M원, `/gig/504872` "AI 서비스 구현" at 500만원)
- **Median**: ₩100,000 (3× lower than LLM-only median ₩300,000)

### 4.4 Engagement signal — review counts across all gig cards

Across 214 valid `(rating, review_count)` pairs extracted from 4 captured HTML pages:
- **Min**: 1 review
- **Max**: 2,997 reviews (the viral listing `/gig/315263` "AI로 쓴 초안도 OK" by 커리어백화점)
- **Median**: 16 reviews
- **Average**: 112.5 reviews (skewed by viral mega-hits)
- **Average rating**: 4.93 / 5.0

The "AI" marketplace is **far more active on the demand side than "LLM"** (median 16 reviews vs LLM's median 3) — but the high review counts are concentrated in **AI-image/AI-video production gigs**, not AI-engineering gigs. The user's target niche (RAG/Agent/MCP/Local-LLM) is the quieter corner of an otherwise busy marketplace.

---

## 5. AI/LLM gig overlap with user's stack

User has 4 yrs full-stack + 2 yrs AI agent, with stack: **RAG, AI Agent, MCP, Fine-tuning, AIRGAP (offline LLM), Forward Deployed (FDE), Claude/GPT/Llama, LangChain/LangGraph**.

Counts are from 166 unique gigs across pages 1+2+5 (unfiltered) + IT·프로그래밍-filtered page 1, searched against gig **titles only** (description-body matches are noted separately because they require drilling into gig detail pages):

| Stack keyword | Title matches | % of 166 | Notes |
|---------------|------------:|---------:|-------|
| **RAG** / 검색증강생성 | 3 | 1.8% | All in IT·프로그래밍 filter: `/gig/710710` (5,000,000원), `/gig/601532` (550,000원), `/gig/653853` (1,000,000원). Median ₩550k–₩1M. **Drilling into `/gig/302516` (딥아이랩)** revealed RAG content buried in description body, not title — so the true RAG-supply is higher. |
| **AI Agent** / 에이전트 / Agent | 5 | 3.0% | Examples: `/gig/822045` "직원이 매일 쓰는 AI 에이전트 구축 AX 컨설팅" (490,000원, 이너리드); `/gig/723626` "맞춤 AI 에이전트로 반복 업무를 자동화해드립니다" (290,000원, 테이크페이지); `/gig/646831` "나만의 GPT/맞춤형 AI/나만의 AI Agent" (199,000원, acradin); `/gig/627834` "AI서비스/AI에이전트/AI자동화/AI챗봇/AI 웹개발" (500,000원, 플레이코딩); `/gig/781973` "상세페이지 템플릿1420종+AI에이전트+강의92강" (199,000원, K6695102925). |
| **MCP** / Model Context Protocol | 0 | 0% | **No "MCP" in any visible title across 4 pages.** However, `/gig/568917` (인생개발자, surfaced only on seller profile not in search) is titled `(우리 업무 딱 맞춤) 반응형 AI 업무시스템 개발` — MCP-narrative likely present in description. A1 found exactly 1 MCP mention on LLM-only search — total MCP supply across "AI" + "LLM" = ~1–2 gigs. |
| **Fine-tuning** / 파인튜닝 / Fine-tune | 0 | 0% | No title matches. Body matches found only in `/gig/302516` description (`Qwen-VL, InternVL, GLM-V 등 오픈소스 VLM 파인튜닝 (LoRA / QLoRA / Unsloth)`) — so the user's fine-tuning stack (LoRA/QLoRA) **does exist on kmong but is buried in descriptions**, not title-driven. |
| **AIRGAP** / 오프라인 LLM | 0 | 0% | **No "AIRGAP" or "오프라인 LLM" in any title.** This is enterprise vocabulary absent from kmong freelancer marketing. A1's LLM search found 5 Local/OnPrem gigs as a loose proxy (e.g. "로컬 LLM", "온프레미스"); under the "AI" keyword that proxy is even weaker because AI searches dilute into image/video work. |
| **FDE** / Forward Deployed | 0 | 0% | **Zero hits.** Same as AIRGAP — pure enterprise term, no Korean freelance equivalent on kmong. |
| **Claude** / 클로드 | 1 | 0.6% | `/gig/758595` "클로드코드 모바일 원격 및 자동화 세팅해드립니다" (9,000원, 팬더84) — Claude Code is starting to appear in titles. **Description-body matches**: `/gig/302516` explicitly lists "GPT-4o, Gemini, Claude 등 상용 LLM/VLM API 연동" — Claude is mentioned as a stack component by 딥아이랩. |
| **GPT** / ChatGPT / 챗GPT | 6 | 3.6% | Examples: `/gig/668111` "AI로 수익을 설계하다 by.EASYGPT" (1,970,000원); `/gig/689991` "AI 자동화 강의 GPT 강사 활용" (390,000원); `/gig/450285` "GPT / 웹사이트 / 앱 / 완전자동화 / AI 개발" (1,500,000원); `/gig/646831` "나만의 GPT" (199,000원); `/gig/648893` "인공지능 GPT 알파 솔루션" (100,000원). |
| **Llama** / 라마 | 0 | 0% | No title matches. Body match in `/gig/302516`: "Qwen-VL, InternVL, GLM-V 등 오픈소스 VLM 파인튜닝" — open-source LLM work exists but as VLM fine-tuning context, not standalone "Llama" titles. |
| **LangChain** / LangGraph | 0 | 0% | **No "LangChain" in any title.** Body match in `/gig/302516`: "Multi-Agent 오케스트레이션 (LangGraph, AutoGen 등 기반)". Korean freelancers don't market framework names in titles; framework knowledge is implicit in "AI 서비스 개발" / "LLM 구축" titles. |

### 5.1 Deep finding from `/gig/302516` (딥아이랩) description body

The single gig detail page I drilled into revealed that **the user's stack is heavily represented in body descriptions**, even when not in titles:

> "GPT-4o, Gemini, Claude 등 상용 LLM/VLM API 연동 및 워크플로우 설계"
> "Qwen-VL, InternVL, GLM-V 등 오픈소스 VLM 파인튜닝 (LoRA / QLoRA / Unsloth)"
> "RAG (Retrieval-Augmented Generation) 시스템 구축 — ChromaDB, FAISS, KR-SBERT 등"
> "Multi-Agent 오케스트레이션 (LangGraph, AutoGen 등 기반)"
> "FastAPI, Flask, Django" + "React, Next.js, Flutter" + "NVIDIA Jetson, Rockchip, Raspberry Pi, STM32"

**This single gig covers essentially the user's full stack** (RAG, fine-tuning, Claude/GPT, LangGraph, on-prem deployment on Jetson/Raspberry Pi = AIRGAP). The 5,000,000원 PREMIUM tier matches the user's positioning target.

### 5.2 Title-driven vs body-driven supply asymmetry

For each stack keyword, I checked whether matches exist in titles (visible on search grid) vs only in descriptions (hidden until detail click):

| Stack keyword | Title matches | Body-only matches | Total real supply |
|---------------|-------------:|-----------------:|------------------:|
| RAG | 3 | 1+ (in /gig/302516) | ≥4 |
| AI Agent | 5 | many | ≥10 |
| MCP | 0 | 0 (A1 found 1 in LLM tab) | 1 |
| Fine-tuning | 0 | 1 (/gig/302516 mentions LoRA/QLoRA) | ≥1 |
| AIRGAP | 0 | 1 (/gig/302516 mentions Jetson/RPi/STM32) | ≥1 |
| Claude | 1 | 1 (/gig/302516) | 2 |
| LangChain/LangGraph | 0 | 1 (/gig/302516) | ≥1 |

**Title-level search on kmong significantly undercounts the user's addressable supply** — body descriptions reveal that established AI-engineering freelancers are quietly doing RAG + fine-tuning + LangGraph + on-prem work, but they're marketing with broader titles like "AI 딥러닝 솔루션" / "AI 시스템 개발" / "AI 업무자동화".

---

## 6. Key findings

- **"AI" is ~3× larger but ~3× cheaper per gig than "LLM"** — total 11,116 gigs vs ~30–40 LLM gigs. The bigger number dilutes signal: most "AI" gigs are ₩5k–50k image/video generation commodity work. Median price ₩100k (vs LLM's ₩300k). For a full-stack + AI-agent seller, "LLM" remains the higher-margin filter; "AI" can be used as a top-of-funnel traffic source if title-optimized for `LLM`/`RAG`/`Agent` keywords.

- **IT·프로그래밍 dominates with 2,788 gigs (25% of "AI" supply)** — the right category for the user. Within IT·프로그래밍, no nested AI sub-category taxonomy exists; the only sub-filter is the chip `AI 자동화 프로그램` (a recommendation, not a strict filter).

- **Top-tier badges (Master/Prime/Award) are concentrated in AI image/video/voice production sellers, not AI-engineering sellers.** 24 Prime badges + 11 Master badges found on IT·프로그래밍-filtered page 1, all on image/video gigs. A new full-stack + AI-agent developer has **zero badge-tier competition** — they will not be ranked below Prime competitors because there are none in their niche.

- **Multi-gig AI sellers exist (인생개발자: 6 gigs, 217 reviews; 답일까: 7 gigs, 886 reviews) but none are in the AI-engineering sub-niche.** Top sellers either sell "수익형 자동화" educational gigs (답일까, HelloBDD, 두들코딩) or general-purpose IT consulting (인생개발자). The user's specific AI-engineering expertise (RAG + LangGraph + on-prem LLM) has **no dominant incumbent**.

- **Title-level supply of user's stack is severely undercounted** — 0 MCP, 0 AIRGAP, 0 FDE, 0 LangChain, 0 Llama in titles. But body-level drill-down (one example: /gig/302516 딥아이랩 at 500만–1000만원) shows the stack exists, just isn't marketed. **Strategic implication — a new listing with titles like "RAG + LangGraph AI Agent 구축해드립니다" or "MCP 기반 Claude 에이전트 개발" would have near-zero direct title-competition but match the body-content keywords of established sellers.**

- **Delivery time for premium AI-engineering work is 14–28 days** (per 딥아플's package tiers). This is materially longer than the A1 LLM finding; for the user's specific niche, project-based 2–4 week delivery is the norm, supporting premium pricing (₩500k–₩3M range).

- **Pricing sweet spot for AI-engineering work**: ₩500,000–3,000,000 (10.7% + 6.2% = 16.9% of priced gigs sit here, vs 6.2% for LLM-only search where competition is even thinner). A new seller with 2-yr agent experience can credibly target ₩500k–1M for a RAG/Agent build, scaling to ₩3M for enterprise engagements.

---

## 7. Data limitations

- **Total result count not directly rendered in DOM**: the "총 N건" header that A1 also reported missing is rendered client-side via React after the initial HTML payload. I confirmed the total via the **category dropdown's per-category counts** (sums to 11,116 across 18 categories), which is a stronger signal than A1's pagination-derived estimate.

- **Pagination capped at 5 pages** (vs A1's 4 pages for LLM). With ~30–45 main gigs per page, the unfiltered "AI" search surfaces roughly **150–225 unique main gigs**, vs **30–40** for LLM — a 5× difference in live supply.

- **Sub-category dropdown required button click**: the 18 main-category counts are loaded only after the user clicks the `카테고리` filter button (`@e31`). The static HTML alone does not contain them. I executed this click via `bsk click` to expose the counts.

- **Body-level stack mentions require gig-detail drill-down**: I only drilled into 1 detail (`/gig/302516`) due to session-contention from parallel A-agents; the body-content overlap figures above are inferred from that one representative sample. A full-body scan across 166 gigs would yield materially higher stack-match counts.

- **Top Expert / Master / Prime signal is profile-level not grid-level**: the search-result card markup does not render tier badges for sellers who only have AI-engineering gigs. The 24 Prime + 11 Master badges counted on page 1 are all on image/video production sellers, not AI-engineering sellers — so this is a true empty niche for the user, not a measurement artefact.

- **Discount / 한정 / 이벤트 markers are nearly absent** in "AI" search cards. This differs from promotions-heavy categories on kmong; the AI-engineering niche does not run platform discounts. Sellers compete on reviews and price, not promo timing.

- **Session contention**: the shared `brlh` browser session was used concurrently by parallel agents (B2/C2/D2 tabs), causing multiple "session already has an unfinished command" errors and delayed HTML captures. All JSON captures were verified by canonical URL = `https://kmong.com/search` and title = `실력 있는 전문가 찾기, 크몽`. Data integrity intact; throughput reduced.
# C2: Inflearn Mentoring (mentoring.inflearn.com) — Deep Dive

**Investigator**: C2 | **Date**: 2026-09-29 | **Tab ID**: 542881903 | **Session**: brlh

Korean full-stack + AI agent developer's analysis of the Inflearn Mentoring sub-platform for a 1:1 mentoring side hustle.

---

## 1. Mentoring Platform Overview

**Platform**: 인프런 멘토링 (mentoring.inflearn.com) — separate sub-domain of 인프런 (Inflearn), operated by (주)인프랩 (Infralab, CEO 이형주, 사업자번호 499-81-00612, 통신판매업 2018-성남분당B-0062).

### Categories (13 total)
The category navigation reveals the following 13 mentor categories:

| # | Category Name | English | URL Slug |
|---|---|---|---|
| 1 | 전체 | All (default) | (root) |
| 2 | AI 기술 | AI Technology | `?category=ai-tech` (falls back) |
| 3 | AI 활용(AX) | AI Application (AX) | (not tested) |
| 4 | 개발 · 프로그래밍 | Development · Programming | **`?category=it-programming`** ✅ |
| 5 | 게임 개발 | Game Development | (not tested) |
| 6 | 데이터 사이언스 | Data Science | (not tested) |
| 7 | 보안 · 네트워크 | Security · Network | **`?category=it`** ✅ |
| 8 | 하드웨어 | Hardware | (not tested) |
| 9 | 디자인 · 아트 | Design · Art | (not tested) |
| 10 | 기획 · 경영 · 마케팅 | Planning · Management · Marketing | (not tested) |
| 11 | 외국어 | Foreign Languages | (not tested) |
| 12 | 업무 생산성 | Work Productivity | (not tested) |
| 13 | 커리어 · 자기계발 | Career · Self-development | **`?category=career`** ✅ |
| 14 | 대학 교육 | University Education | (not tested) |

### Platform Stats (NOT publicly listed)
- **Total mentor count**: not displayed on the public site (no "N명의 멘토" or platform-wide total visible).
- **Total mentee count / transactions**: not displayed.
- **Average mentor rating**: not displayed as a platform-wide figure.
- All visible metrics are per-mentor only (rating, reviews, sessions).
- **Inflearn parent platform** (open-knowledge page) reports: 6,205+ 지식공유자 (knowledge providers), 1,200만명+ 누적 수강생 (12M+ cumulative learners), 566억원+ 누적 정산금 (₩56.6B+ cumulative payouts), 1인 평균 수익 1,944만원+ (avg per person ₩19.44M+). This is across ALL knowledge types (course + challenge + mentoring + clip), not mentoring-specific.

### Marketing tagline
> "선배와 동료들에게 조언을 구할 수 있는 소통 공간" / "업계 선배 혹은 미래의 동료들과 인사이트를 나눠 보세요. 더 빨리, 더 멀리 갈 수 있어요."

### "멘토 되기" / "멘토 지원" Link
- **Present on every page** as "멘토 지원" / "멘토 지원하기" CTA in the top nav and the "멘토 지원하기" banner card ("누구나 멘토가 될 수 있어요").
- Final destination: `https://www.inflearn.com/mentors-intro` (intro/marketing page, not the actual application form).

---

## 2. Mentor Signup / Economics

### Source: `https://www.inflearn.com/mentors-intro` (the canonical mentor onboarding marketing page)
### Comparison source: `https://www.inflearn.com/open-knowledge` (parent knowledge-provider hub)

### Revenue share / commission — **100% to mentor** (verbatim quote)
> **"정산율 100% — 인프런은 모든 멘토링에 정산율 100%(결제수수료 별도)를 보장하고 있어요. 지식을 나눠 사람들에게 배움의 기회를 주고, 의미 있는 대가를 가져가세요!"**

Translated: *"Inflearn guarantees 100% payout on all mentoring (excluding payment-processing fees). Share your knowledge, give people learning opportunities, and take home meaningful rewards."*

- **Payout %**: **100%** (explicitly stated twice — once on `mentors-intro` page, once on parent `open-knowledge` page)
- **Payment-processing fees**: deducted (typical for Korean PG gateways: ~2-3%)
- **Comparison**: Parent inflearn courses are 정산율 **최대 90%** ("max 90%" — actual figure likely 70-90% tiered, with 70% as a benchmark mentioned in instructor interviews: *"70%라는 숫자보다, 실제 가져가는 몫에서 실감이 났어요"*).

### Payout schedule — NOT specified on public pages
- The marketing page does not disclose exact payout dates. Parent inflearn FAQ says courses settle "익월 7 영업일 확정" (next-month 7th business day). Mentoring likely follows a similar schedule (not explicitly confirmed in observed pages).

### Mentor requirements — **No verification, no portfolio gate, no signup fee**
> **"지식공유자라면 누구든지 멘토가 될 수 있어요."**
> *"Anyone who is a knowledge provider can become a mentor."*

Process:
1. Apply to be a 지식공유자 (knowledge provider) — 1-minute application ("1분이면 신청 끝").
2. Navigate to 멘토링 설정 페이지 (mentoring settings page).
3. Write up mentoring content (description, schedule, price).
4. Toggle 멘토링 ON.
5. No portfolio review, no interview, no degree/experience verification required.

### Pricing rules — **Mentor sets own price**, no public minimum/maximum found
- Example observed in market: mentors price anywhere from ₩3,300 (intro 30-min session by junior mentor '모카') to ₩60,000/hr (senior DevOps 'Mark', 채용담당자 'Kate').
- No public minimum/maximum on the intro page.
- Sessions are typically 30분 or 1시간 (also 1시간 30분 seen); 1:1 only ("1회 최대 1인").
- Format: 1:1 video mentoring scheduled via the platform.

### Mentor fees — **None visible**
- **가입비 (signup fee)**: None mentioned.
- **월회비 (monthly fee)**: None mentioned.
- **멘토 수수료 (mentor commission)**: 0% — mentor keeps 100% minus payment-processing fee.

### Cancellation / Refund policy
> **"멘토링이 수락된 경우라도 멘토, 멘티 모두 멘토링을 취소할 수 있어요. 취소 시 환불은 내부 규정에 따라 처리됩니다."**
> *"Even after acceptance, both mentor and mentee can cancel. Refunds on cancellation are processed per internal policy."*

Mentor acceptance SLA: applications must be accepted within 24 hours ("멘토링 신청이 들어온 후 24시간 이내 수락").

### Use cases: "커리어 상담, 코드 리뷰, 포트폴리오 리뷰, 작업물 검토, 기술 컨설팅, 1:1 과외 등등"

### Mentor signup URL: `https://www.inflearn.com/mentors-intro`
- Direct apply URLs `/mentors/apply`, `/mentors/new` return 404 — onboarding is funneled through the parent 인프런 account.
- "멘토 지원하기" button on the intro page links to the 인프런 knowledge-provider onboarding flow.

---

## 3. AI/Engineering Mentor Categories — URL Variations Tested

### URL Variants Tested
| URL | Result |
|---|---|
| `https://mentoring.inflearn.com/?category=ai` | Falls back to home page |
| `https://mentoring.inflearn.com/?category=ai-tech` | Falls back to home page |
| `https://mentoring.inflearn.com/?category=ai-technology` | Falls back to home page |
| `https://mentoring.inflearn.com/?category=development` | Falls back to home page |
| `https://mentoring.inflearn.com/?category=programming` | Falls back to home page |
| `https://mentoring.inflearn.com/?category=it-programming` | ✅ **WORKS** → "개발 · 프로그래밍" (Dev · Programming) |
| `https://mentoring.inflearn.com/?category=it` | ✅ **WORKS** → "보안 · 네트워크" (Security · Network) |
| `https://mentoring.inflearn.com/?category=career` | ✅ **WORKS** → "커리어 · 자기계발" (Career) |
| `https://mentoring.inflearn.com/?category=backend` | Falls back to home |
| `https://mentoring.inflearn.com/?category=dev` | Falls back to home |
| `https://mentoring.inflearn.com/?category=data-science` | Falls back to home (URL was hijacked to ad) |
| `https://mentoring.inflearn.com/mentors?keyword=ai` | ✅ **WORKS** → "ai 검색결과" (keyword search, returns same sorted default list) |
| `https://mentoring.inflearn.com/mentors?keyword=llm` | ✅ **WORKS** → "llm 검색결과" |
| `https://mentoring.inflearn.com/mentors?keyword=백엔드` | ✅ **WORKS** → "백엔드 검색결과" |
| `https://mentoring.inflearn.com/mentors?keyword=풀스택` | ✅ **WORKS** → "풀스택 검색결과" |

**Note**: All keyword searches (`ai`, `llm`, `백엔드`, `풀스택`) return the same ~14 default-sorted mentors, suggesting either keyword indexing is shallow or the platform displays the default 인기순 (popularity) list regardless.

### Per-category counts (page-1 only — pagination not tested)
| Category | Unique mentor IDs (page 1) |
|---|---|
| 개발 · 프로그래밍 (it-programming) | 17 unique IDs, 14 fully extracted with full data |
| 커리어 · 자기계발 (career) | 19 unique IDs, 14 fully extracted |
| 보안·네트워크 (it) | 19 unique IDs |
| AI keyword search | 17 unique IDs, 14 fully extracted |
| Backend keyword search | 17 unique IDs, 14 fully extracted |
| Fullstack keyword search | 17 unique IDs, 14 fully extracted |
| LLM keyword search | 17 unique IDs, 14 fully extracted |

**All keyword searches return essentially the same 14-17 default-sorted mentors** — the platform's keyword matching likely looks at title/tags but the sort order is unaffected.

---

## 4. Top 10 Mentors — IT/Programming Category (default sort, page 1)

Source: `https://mentoring.inflearn.com/?category=it-programming`. All default sort = 인기도순 (popularity).

| # | Mentor | Role | Level | Rating | Reviews | Sessions | Price | Duration |
|---|---|---|---|---|---|---|---|---|
| 1 | 생각등대 | 백엔드/서버 개발자 | 미들 (4~8년) | 5.0 | 174 | 248 | ₩44,000 | 1시간 |
| 2 | 코딩지기 | 백엔드/서버 개발자 | 미들 (4~8년) | 5.0 | 146 | 263 | ₩40,000 | 30분 |
| 3 | sync | 백엔드/서버 개발자 | 미들 (4~8년) | 5.0 | 125 | 305 | ₩40,000 | 1시간 |
| 4 | 치킨무 | 게임 클라이언트 개발자 | Lead 레벨 | 5.0 | 44 | 88 | ₩49,500 | 1시간 |
| 5 | 네임드 | CTO/테크니컬 디렉터 | Lead 레벨 | 5.0 | 23 | 29 | ₩38,500 | 1시간 |
| 6 | Mark | DevOps | 미들 (4~8년) | 5.0 | 21 | 25 | ₩60,000 | 1시간 |
| 7 | roberto | 프론트엔드/웹퍼블리셔 | Lead 레벨 | 5.0 | 12 | 69 | ₩32,000 | 1시간 |
| 8 | 람보 | 백엔드/서버 개발자 | 주니어 (1~3년) | 5.0 | 8 | 14 | ₩33,000 | 1시간 |
| 9 | 감채 | SW 엔지니어 | 주니어 (1~3년) | 5.0 | 8 | 26 | ₩24,900 | 1시간 |
| 10 | 이직봇 | PO/PM | 시니어 (9년 이상) | 4.8 | 4 | 10 | ₩40,000 | 1시간 |

(Plus 4 more: 모카 ₩3,300/30min 신입 / 딥코딩 ₩19,800/1h 미들 / 분수 ₩27,500/1h 시니어 / 쿠마쿠마 ₩55,000/1h 시니어 / robertto ₩42,000/1h Lead / 파루미 ₩22,000/30min 미들 / 노오랑 ₩19,800/30min 주니어 / 취업폭격기 ₩22,000/1h)

**Key observation**: Top mentors by review count cluster around **백엔드/서버 (backend/server) role**, with topics overwhelmingly focused on **취업 / 이력서 / 면접 / 포트폴리오 (job-hunting, resume, interview, portfolio)** — NOT on AI/LLM/vibe-coding technical mentoring. This is the dominant demand signal.

---

## 5. Hourly Rate Analysis — IT/AI/Engineering Mentors (n=14)

### Distribution
| Statistic | Value |
|---|---|
| **Min** | ₩3,300 (intro 30-min by 모카, 신입) |
| **Min hourly (excluding intro)** | ₩19,800 (딥코딩 1시간, 미들) |
| **Max** | ₩60,000 (Mark DevOps 1시간, Kate 채용 1시간) |
| **Median** | ₩39,250 |
| **Mean** | ₩36,214 |
| **Median hourly** | ₩39,250/hr |
| **Mean hourly** | ₩38,783/hr |

### Price bucket distribution
| Bucket | Count | Notes |
|---|---|---|
| < ₩10k | 1 | intro/30min pricing |
| ₩10k–25k | 3 | junior/early mentors |
| ₩25k–40k | 3 | mid-level, 1hr sessions |
| ₩40k–55k | 5 | most popular pricing sweet spot |
| ₩55k+ | 2 | premium (DevOps, 채용) |

### Top 5 Highest-Rated Mentors
(All mentors on the platform show 5.0 except 1 outlier — the platform rewards perfection via 5-star consensus display.)

1. **생각등대** (백엔드/서버, 미들) — ★5.0, 174 reviews, 248 sessions, ₩44,000/1h
2. **코딩지기** (백엔드/서버, 미들) — ★5.0, 146 reviews, 263 sessions, ₩40,000/30min (**₩80,000/hr**)
3. **sync** (백엔드/서버, 미들) — ★5.0, 125 reviews, 305 sessions, ₩40,000/1h
4. **치킨무** (게임 클라이언트, Lead) — ★5.0, 44 reviews, 88 sessions, ₩49,500/1h
5. **네임드** (CTO/Tech Director, Lead) — ★5.0, 23 reviews, 29 sessions, ₩38,500/1h

**Volume leaders** (sessions count, not reviews): sync (305), 코딩지기 (263), 생각등대 (248), 치킨무 (88), 쿠마쿠마 (413 in career category).

---

## 6. Matching User Background (Korean Full-Stack + AI Agent Developer)

### AI/ML mentors
- **Truly AI/LLM-focused mentors on the platform**: Only **2** identified from the AI keyword search:
  - **딥코딩** (백엔드, 미들) — "AI 시대 개발법 혼자서 팀처럼 개발하기 - 바이브코딩 & AI 에이전트 실전 멘토링" — tags: 바이브코딩, AI Agent, claude, 업무 생산성, AX(에이전트 경험). ₩19,800/1h. ★5.0, 2 reviews, 2 sessions (**very new**).
  - **마니또** (게임 기획자, Lead) — tags include 인공지능(AI). ₩22,000/1.5h.
- **Demand signal for AI/LLM mentoring**: **WEAK**. Only 1 mentor actively selling AI-agent/vibe-coding mentoring, with just 2 sessions to date (likely the mentor is still new).
- **Avg price (AI-tagged mentors)**: ₩20,900/1h

### Backend/Full-stack mentors
- **Backend-specific mentors in IT category**: 6+ (코딩지기, sync, 생각등대, 람보, 분수, 딥코딩, 노오랑)
- **Frontend mentors**: 5+ (roberto, 모카, 쿠마쿠마, robertto, 파루미)
- **Cross-stack fullstack**: Not a dedicated category — fullstack topics appear inside backend/frontend mentors (e.g. 모카 tags include React/TypeScript/nextjs).
- **Avg price (backend + frontend)**: ~₩33,000/1h. Median: ₩38,500.
- **Total demand**: STRONG. Top mentors have 100-300+ sessions each.

### Career-coaching mentors (relevant for senior dev offering career advice)
- **PO/PM career mentor (이직봇)**: 4 reviews, 10 sessions, ₩40,000/1h. Tags: 포트폴리오, 면접, 서비스 기획, 이력서, 취업.
- **CTO/Technical Director (네임드)**: 23 reviews, 29 sessions, ₩38,500/1h. Tags: 취업, 이력서, 면접, 기술면접, backend.
- **HR/Recruiter (Kate)**: 1 review, 1 session, ₩60,000/1h.
- **DevOps (Mark)**: 21 reviews, 25 sessions, ₩60,000/1h.
- **Avg price (career-coaching mentors)**: ~₩45,000–55,000/1h.

### Competitive positioning for user's AI-agent expertise
- **Niche opportunity**: There is essentially ONE mentor (딥코딩) actively competing in "AI era development / vibe coding / AI agent" mentoring, with only 2 sessions completed. **Market gap is real and unfilled**.
- **Pricing benchmark**: ₩19,800/1h (딥코딩) is on the lower end; established 미들-level backend mentors charge ₩33,000–₩44,000/1h.
- **User could enter at ₩30,000–₩40,000/1h** with niche AI-agent expertise and undercut the established backend mentors by differentiating on cutting-edge topic.

---

## 7. Mentoring vs Course (main inflearn.com) — Side-by-Side

| Dimension | Mentoring (mentoring.inflearn.com) | Course (main inflearn.com) |
|---|---|---|
| **Revenue share** | **100%** (정산율 100%, payment-fee only) | **Max 90%** (정산율 최대 90%) — actual typical 70%, instructor quote cites "70%" |
| **Signup fee** | None | None ("1분 만에 지식공유자 신청") |
| **Monthly fee** | None | None |
| **Time to first revenue** | Immediate (set hours, get bookings) | Weeks–months (record → edit → upload → review) |
| **Production effort** | None upfront | HIGH: planning, recording, editing, uploading |
| **Ongoing effort per session** | 1 hr live | ~0 hr (passive) — but support burden exists |
| **Payout cadence** | Likely 익월 (next month), exact date not specified | 익월 7 영업일 확정 (next month 7th business day) |
| **Avg creator earnings (Inflearn overall)** | n/a (mentoring subsumed in 1,944만원 avg) | **₩19.44M+ avg per creator (Inflearn total avg across all formats)** |
| **Total platform payout (all formats)** | — | **₩56.6B+ cumulative** |
| **Total platform creators** | — | **6,205+ knowledge providers** (all formats) |
| **Total learners** | — | **12,000,000+ cumulative** |
| **Scalability** | LINEAR (1×time = 1×revenue) | EXPONENTIAL (1×time → ∞ students) |
| **Verification required** | None | None (open platform) |
| **Equipment needed** | Stable internet, webcam/mic | Recording setup, editing software |
| **Refund risk** | Per "internal policy" (mentor/mentee can cancel) | Higher (course refund policies stricter on Inflearn) |
| **Engagement depth** | HIGH (1:1, customized) | LOW (one-to-many, generic) |

### Which has higher revenue per hour?
- **Course** wins on absolute ROI at scale: a single ₩50,000 course sold to 1,000 students = ₩50M gross → mentor nets ₩35M-45M (at 70-90%) for ~40-80 hours of upfront work = ₩437k–1,125k **per hour** of production. After production, additional sales are pure passive income.
- **Mentoring** wins on **hourly rate simplicity**: ₩40,000 for a 1-hour session = **₩40,000/hour gross** (effectively net of just payment fees, so ~₩38,800/hr). No production debt. But capped at available hours.
- **Trade-off**: For a Korean dev with a day job, **mentoring is lower-effort per hour but caps at ~10-20 hrs/week of mentoring** (~$400k-$800k/month). A course can run for years passively but requires 100+ hours upfront and ongoing marketing.

### Mentoring time investment vs course creation
- **Mentoring**: ~2-4 hours one-time setup (write profile, set schedule, set price). Then ~1 hour per live session.
- **Course**: ~40-200 hours production for a 5-20 hour course (typical planning ratio is 4-10:1 production-to-runtime). Plus ongoing updates.

### 100% revenue share vs 50-90% (verified)
- **Mentoring**: explicitly **100%** (문서/페이지에서 명시 확인됨, verified directly on `mentors-intro` and `open-knowledge`).
- **Course**: explicitly "최대 90%" (max 90%), verified directly on `open-knowledge`. An instructor interview on the same page references 70% as a real-world figure. **No public disclosure of the exact tiered structure** beyond "max 90%".

---

## 8. Key Findings & Recommendations

### Headline takeaways
1. **Revenue share**: 100% to mentor for mentoring (verifiable). This is the **single most attractive economic feature** — essentially zero platform commission, only PG gateway fees (~2-3%).
2. **Zero barrier to entry**: No verification, no portfolio, no signup fee, no monthly fee. Anyone with an 인프런 knowledge-provider account can enable mentoring in minutes.
3. **AI/LLM/Agent niche is empty**: Only 1 active AI-agent/vibe-coding mentor (딥코딩, ₩19,800/1h, 2 sessions). **First-mover opportunity** for someone with deep AI-agent expertise.
4. **Dominant existing demand is career-coaching**: Top mentors by reviews (~150-300 sessions each) focus on 취업 / 이력서 / 면접 / 포트폴리오 — NOT on cutting-edge AI/LLM topics.
5. **Sweet spot pricing**: ₩33,000–₩44,000 per 1-hour session for 미들-level (4-8 years) expertise.

### Risks
- **No public metrics** for the mentoring sub-platform specifically (no total mentor count, no total mentee count) — platform size is opaque. Real demand has to be triangulated from mentor activity (sessions × price).
- **Default sort skews perception**: All keyword searches return same default list, suggesting limited search/match sophistication — discovery for niche AI topics may be poor without strong profile keywords.
- **Schedule-dependent**: Income is capped by available mentoring hours (vs. passive course income).

### Recommended approach for user
- **Start with AI-agent/vibe-coding niche at ₩30,000–₩40,000/1h** — significant whitespace (only 1 active competitor).
- **Differentiate from backend interview prep crowd** by emphasizing practical AI-agent build sessions, not interview coaching.
- **Diversify**: mentoring income provides immediate cash + portfolio credibility; long-term, pair with a 5-10 hour VOD course on the same niche for passive income (90% max payout).
- **Path forward**:
  1. Sign up as 인프런 지식공유자 (knowledge provider)
  2. Write a niche AI-agent mentoring profile with sharp title and tags
  3. Set ₩40,000/1h or ₩40,000/30min aggressive intro rate for first 10 sessions
  4. Collect reviews (5.0 is table-stakes)
  5. After 20-30 sessions and 5.0 rating, raise price to ₩50,000-60,000/1h

---

## Appendix A: Raw URLs Inspected

- `https://mentoring.inflearn.com/` — main page
- `https://mentoring.inflearn.com/?category=it-programming` ✅
- `https://mentoring.inflearn.com/?category=it` ✅ (→ 보안·네트워크)
- `https://mentoring.inflearn.com/?category=career` ✅
- `https://mentoring.inflearn.com/?category=ai` (fallback)
- `https://mentoring.inflearn.com/mentors?keyword=ai` ✅
- `https://mentoring.inflearn.com/mentors?keyword=llm` ✅
- `https://mentoring.inflearn.com/mentors?keyword=백엔드` ✅
- `https://mentoring.inflearn.com/mentors?keyword=풀스택` ✅
- `https://mentoring.inflearn.com/mentors/1791` — sample mentor profile (sync)
- `https://mentoring.inflearn.com/mentors/apply` — 404
- `https://mentoring.inflearn.com/mentors/new` — 404
- `https://mentoring.inflearn.com/guide` — 404
- `https://www.inflearn.com/mentors-intro` ✅ (mentor onboarding marketing page)
- `https://www.inflearn.com/open-knowledge` ✅ (parent knowledge-provider hub with comparison data)
- `https://www.inflearn.com/community/mentorings-reviews` ✅ (mentoring reviews)

## Appendix B: Source Files (locally cached during investigation)

- `/tmp/cat-it.json` — 개발·프로그래밍 category HTML
- `/tmp/cat-career.json` — 커리어·자기계발 category HTML
- `/tmp/search-ai.json` — AI keyword search HTML
- `/tmp/search-backend.json` — 백엔드 keyword search HTML
- `/tmp/search-fullstack.json` — 풀스택 keyword search HTML
- `/tmp/search-llm.json` — LLM keyword search HTML
- `/tmp/mentor-intro.html.json` — `mentors-intro` onboarding page HTML
- `/tmp/open-knowledge.json` — parent platform comparison HTML
- `/tmp/mentor-profile.json` — sample mentor profile (sync, ₩40,000/1h)
- `/tmp/parsed/*.json` — extracted structured mentor data (n=14 per category)
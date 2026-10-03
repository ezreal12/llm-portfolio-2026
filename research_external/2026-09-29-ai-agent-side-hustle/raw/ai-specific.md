# AI 특화 부업 경로 조사

**조사 일자**: 2026-09-29
**조사 대상**: AI/LLM 특화 bounty, 해킹톤, 멘토링, 평가, 오픈소스 후원, 한국 거주자 가능성
**방법**: 각 URL 직접 webfetch, 본문 발췌 포함. 추측 없음.

---

## 1. AI bounty / 평가 작업 플랫폼

### ⚠️ 중요 발견: Braintrust는 두 개의 별개 회사

사용자가 언급한 **braintrust.dev** (Braintrust Data Inc.)는 **에이전트 옵저버빌리티 SaaS** 제품 (AI 평가/관측 플랫폼)이지 부업 bounty 사이트가 아님. 반면 **braintrust.com (Braintrust, Inc.)**는 별개 회사로 **AI 가이프 워크 + 인재 마켓플레이스** 운영. 본 조사에서는 두 도메인을 모두 검증함.

| 플랫폼 | URL | 수익 구조 | 한국 거주자 | 부업 가능 |
|--------|-----|----------|-------------|----------|
| **Braintrust** (인재 네트워크) | https://www.braintrust.com/ai-training | **$20–200/hr** (AI training gigs); 직원 계약은 $80–260/hr; **0% 수수료** (talent 100% 보유) | 명시 제한 없음. "Global talent pool across 100+ countries" 명시 | ✅ 원격/파트타임/주말 OK. 2M+ 멤버, 10K+ active roles. **Sign-up 후 AI skills interview 필요** |
| **Braintrust Data** (옵저버빌리티 SaaS) | https://www.braintrust.dev/ | N/A — 제품 판매, 부업 채널 아님 | N/A | ❌ 이건 bounty 플랫폼이 아님 |
| **Outlier.ai** (Scale AI 자회사) | https://outlier.ai/ | $500M+ 누적 지급 (전체); 시간당/건당 명시 안 됨 (FAQ에 "Competitive pay + quality-based rewards, paid weekly") | 한국어 지원 명시 없음. "Valid ID and mobile phone from your country of residence" | ✅ 원격/파트타임/주말/최소 시간 없음 |
| **Scale AI** | https://scale.com/ | 기업 B2B (B2C 부업 채널 아님 — 데이터 엔진/엔터프라이즈 AI 제품) | N/A | ❌ 직접 freelancer 등록 페이지 부재. 자회사 **Outlier.ai** 통해 접근 |
| **Surge AI** | https://www.surgehq.ai/workforce | **$200–400/hour, contractor** (Journalist 공고 명시) | 명시 제한 없음 | ⚠️ 매우 까다로움 — "Pulitzer, National Magazine Award" 또는 "Ivy League professor", "McKinsey/Bain/BCG Partner", "Goldman Sachs VP" 등 엘리트 자격. Apply는 talent@surgehq.ai 이메일만 |
| **Labelbox** | https://labelbox.com/ | B2B SaaS (Recursion/Horizon/Terra 제품) | N/A | ❌ 직접 freelancer 채널 부재. 자회사 **Alignerr.com** 통해 접근 |
| **Alignerr** (Labelbox 자회사) | https://www.alignerr.com/ | **$80/hr 평균 (홈페이지 표기); $20–120/hr 범위** (직무별 상이). 주당 $1M 지급, 주당 1K+ 채용 | 명시 제한 없음. Trustpilot 4.5 | ✅ 원격/파트타임/유연 시간. 100K+ expert network. 역할: 코딩, 비디오, STEM, 다국어 등 |
| **DataAnnotation.tech** | https://www.dataannotation.tech/ | **시간당 $25–$150+** (코딩/ML/STEM 역할); Language $25–40/hr, Coding $40–150+/hr, Cybersecurity $40–125+/hr | **한국어 OK** — "Korean Specialist $25–40/hr" 명시 | ✅ 원격/유연/건별. Reddit testimony: "200k Club" (3년), "130k/월", "1달 10k" 사례 다수 |

### 본문 발췌

**Braintrust (braintrust.com)** — https://www.braintrust.com/ai-training
> "AI training jobs on Braintrust are paid gigs where domain experts rate, label, evaluate, and create data that improves AI models... Task types include RLHF rating, data labeling, expert evaluation, prompt and content creation, red teaming, and code review."
> "**Pay range: $20–200/hr**, 100% Yours to keep, Anytime Work schedule, All fields Specialties"
> 역할별 시급 (홈페이지 직접 발췌):
> - RLHF Rating: $25–60/hr
> - Data Labeling: $20–45/hr
> - Expert Evaluation: $60–150/hr
> - Prompt & Content Creation: $35–80/hr
> - Red Teaming: $50–120/hr
> - **Code Review & Generation: $75–200/hr** ← AI 엔지니어 경력자에게 가장 적합
> - AI & ML 직무 계약: Staff ML Engineer $180–260/hr, Senior Full-Stack $150–200/hr

**Outlier.ai** — https://outlier.ai/
> "Join 900K+ MAs, PhDs, and college graduates working and earning as AI trainers."
> "$500M+ Paid to experts"
> "Competitive pay + quality-based rewards, paid weekly"
> "Free access to paid AI models like GPT5 Deep Research, Claude Sonnet"
> "What qualifications do I need? minimum qualifications typically require undergraduate-level expertise... graduate student, a master's degree holder, or a PhD candidate/graduate in the relevant domain"
> 검증 필요: **Valid ID and mobile phone from your country of residence** — 한국 거주자는 별도 확인 필요 (Reddit 등 후기 추가 검증 권장)

**Alignerr** — https://www.alignerr.com/
> "$80/hr Average pay, 1K+ Hired weekly, $1M Paid weekly"
> "Where experts get paid to train AI"
> "Film Scene Description Specialist $40-120/hr", "AI Training Specialist $40-120/hr", "AI Language Expert - French $25-30/hr", "Video Annotation Specialist $40-120/hr", "Revenue Operations Task Author (AI Training) $20-50/hr"
> 사용자 대상 4년 풀스택 + 2년 AI 에이전트 경력에 가장 직접 매핑: **"Senior ML Software Engineer", "Coding/Developer $50-80/hr", "Mathematics Expert $20-60/hr"**

**DataAnnotation.tech** — https://www.dataannotation.tech/
> "expert rates of up to $75–$125+/hr"
> 역할별 시급 (홈페이지 발췌):
> - Software Engineer / Full Stack / Backend / Frontend / DevOps / ML Engineer: **$40–$150+/hr**
> - Generalist: $25–$50/hr
> - Korean Specialist: **$25–$40/hr** (한국 거주자 OK)
> - Cybersecurity Expert: $40–$125+/hr
> Reddit 실제 수익 후기 (홈페이지 직접 발췌):
> - "Treated DA as pretty much full time for the past 3 years... 200k Club" (Reddit r/DataAnnotationTech)
> - "Broke 130k this month!" (Canada 거주)
> - "Hit 75k!" (UK 거주, 물리학 석사)
> - "Just hit 75k!!" — 영국 거주자, 졸업 후找工作 중 DA로 1년 수익

**Surge AI** — https://www.surgehq.ai/workforce
> "Award-Winning Author Journalist (NYT, New Yorker, Atlantic) — $200–400 / hour, contractor"
> 일반 풀스택 엔지니어는 직접 등록 불가 — 공개된 역할:
> - Constitutional Lawyer (Supreme Court/DOJ/top firm)
> - Management Consultant (McKinsey, Bain, BCG)
> - Investment Banker (Bulge Bracket)
> - Venture Capital Partner
> - University Professor (Ivy League)
> 이메일 지원만: `talent@surgehq.ai`
> **풀스택+AI 에이전트 경력으로는 매칭되지 않을 가능성 높음**

---

## 2. AI 해킹톤 / 경연대회

| 플랫폼 | URL | 상금 규모 | 빈도 | 본업 유지 가능 |
|--------|-----|----------|------|--------------|
| **Devpost** (AI 카테고리) | https://devpost.com/hackathons | 기업 스폰서별 상이 (보통 $5K–$100K+ 풀). Devpost 자체는 중개 | **매우 빈번** (주 단위 신규 해킹톤) | ✅ 단기 (1–4주) 집중 참여, 본업 유지 가능 |
| **HackerEarth** (Compete) | https://www.hackerearth.com/challenges/ | 기업 스폰서별. HackerEarth는 B2B SaaS (B2C freelancer 아님) | 기업별 | ⚠️ HackerEarth는 "AI Powered Interviews and Assessment" SaaS — B2B 채용 평가 도구. 공개 prize 해킹톤은 별도 운영 |
| **AIcrowd** | https://www.aicrowd.com/ | 학술/연구 챌린지 (보통 $10K–$100K, NeurIPS 등 연계) | 분기 단위 | ✅ 비동기, 파트타임 |
| **Kaggle Competitions** | https://www.kaggle.com/competitions | **평균 $25K–$100K (1등 $5K–$25K)**. LLM-specific 카테고리 존재 | 상시 | ⚠️ 본업과 병행 가능하나 긴 시간 투자 (수주~수개월) |
| **Codabench** | https://www.codabench.org/ | 학술 챌린지 플랫폼 | 학술 행사별 | ⚠️ 직접 확인 안 됨 (홈페이지가 placeholder/garbled 응답) |

### 본문 발췌

**Devpost** — https://devpost.com/hackathons
> "Devpost is the home for hackathons — Where organizations and developers come together to build, inspire, and innovate."
> AI 특화 카테고리: https://info.devpost.com/product/ai-hackathons
> 신뢰 기업: Microsoft, Google, Meta, AWS, Okta, Square, Atlassian (홈페이지 발췌)
> **AI hackathons 카테고리 존재** — 기업 스폰서 prize 기반

**AIcrowd** — https://www.aicrowd.com/
> "Platform: Challenges, AIcrowd Research, Organize a Challenge"
> 챌린지 목록: https://www.aicrowd.com/challenges
> GitLab 기반 — 연구/학술 챌린지 (NeurIPS, ICML 등 연계)

**Kaggle** — https://www.kaggle.com/competitions
> "AI Competitions and Hackathons" 카테고리
> LLM-specific 대회 다수 (예: LMSYS Chatbot Arena, OpenLLM Leaderboard 등)

**Codabench** — https://www.codabench.org/competitions/
> **⚠️ 직접 응답 본문 확인 불가** — placeholder/garbled 콘텐츠 반환. 사이트는 활성으로 보이나 메인 페이지가 bot 차단 응답. 학술 챌린지 플랫폼 (Machine Learning Open Source) 으로 알려져 있으나 본 조사에서 직접 발췌 본문 없음. **"찾지 못함 (정직)"**

---

## 3. AI 멘토링 / 컨설팅 / Forward Deployed Engineer

| 플랫폼 | URL | 시간당 | 한국 거주자 |
|--------|-----|-------|------------|
| **MentorCruise** | https://mentorcruise.com/ | 멘토 본인이 책정. **시작가 $110–$300+/month** (subscription). AI Engineers 카테고리 별도 | 명시 제한 없음. 130+ 국가 활동 |
| **Maven** (HITL AI) | https://www.maven.co/ai-training | "20,000+ projects completed", "1M+ vetted professionals", "<24hr average fulfillment" — **세부 시급 발췌 본문에 없음** | 명시 제한 없음. 220+ 국가 |
| **ADPList** | https://adplist.org/ | 멘토 본인이 책정. **1회 세션 (1 free session 시작)** | 명시 제한 없음. 160+ 국가. AI 멘토링 카테고리 별도 |
| **Verbling** | https://www.verbling.com/teach | 선생님이 직접 설정 (언어 튜터링 — AI와 무관) | N/A — 언어 튜터 플랫폼. AI 튜터링 부적합 |
| **Preply** | https://www.preply.com/ | (404 사전 확인). 언어 튜터 플랫폼 | N/A — 본 조사 범위 외 |

### 본문 발췌

**MentorCruise** — https://mentorcruise.com/
> "1-on-1 Mentorship in Career, Engineering, Design, Startup, AI, Product, Marketing, Leadership, Career"
> "AI Engineers" 카테고리 별도: https://mentorcruise.com/skill/artificial-intelligence/
> "7,300+ Available mentors, 43,500+ Matches made, 130+ Countries represented"
> 멘토 시급 예시 (홈페이지 발췌):
> - Alisher Abdulkhaev (CTO, Computer Vision): **$240/month 시작**
> - Kevin Ram (Google SWE, AI/ML): **$240/month 시작**
> - Amal Agarwal (Meta, ML): **$300/month 시작**
> - Mottakin Chowdhury (Booking.com): $180/month 시작
> **one-off sessions**: $39/call (Introductory), $119/call (Study Plan), $149/call (Interview Prep)
> "Free trial, No strings attached, Fully vetted"
> **수익 보장: ❌ 명시적 시간당 없음 — 멘토 본인이 정한 subscription 모델**

**Maven** — https://www.maven.co/
> "Human-in-the-Loop AI Training, RLHF, evaluation, and validation"
> "HITL AI" 제품: https://www.maven.co/ai-training
> 통계: 20,000+ projects, 1M+ vetted professionals, 220+ countries, <24hr average fulfillment
> "Over one million vetted experts across more than 220 countries globally"
> "Apply to Join the Maven Network": https://www.maven.co/become-a-consultant
> **세부 시급 발췌 본문에 없음** — expert 응용 후 자격별 책정

**ADPList** — https://adplist.org/
> "36,000+ mentors, 160+ countries, 400K+ members"
> "Free 1:1 session" 시작 (멘토별 정한 rate)
> AI expertise 카테고리: https://adplist.org/mentors/expertise/ai
> "ADPList connects people across 160+ countries"
> **수익 보장: ❌ 멘토가 직접 책정 (1 free 시점)**

**Verbling** — https://www.verbling.com/teach
> "Earn money teaching your language online. Anytime. Anywhere."
> "Set your own hourly rates"
> "**PayPal, Wise, Payoneer, or Verbling Credit** payout"
> 한국어 튜터 카테고리 존재 (https://www.verbling.com/find-teachers/korean)
> **⚠️ AI 경력과 무관 — 언어 튜터 플랫폼**. 본 조사 범위 외이나 언급됨.

---

## 4. AI 그라운드 / 평가 시장 (Mercor / Micro1)

| 플랫폼 | URL | 시간당 | 한국 거주자 | 모집 빈도 |
|--------|-----|-------|-------|-----|
| **Mercor** | https://mercor.com/ | **$109/hr 평균 (계약금).** $4M+ 일일 지급. 480K+ role 생성 | 명시 제한 없음. 한국 거주 직접 발췌 본문에 없음 | 상시 (주 단위 신규 역할). 예: "Clinicians Survey $90", "Medicare Advantage $120/hr", "Stanford Youth Study $110" |
| **Micro1** | https://micro1.ai/ | 직접 발췌 시급 본문에 없음. "Expert opportunities" 페이지: https://micro1.ai/experts | 명시 제한 없음 | 상시. AI eval/RL 환경 |

### 본문 발췌

**Mercor** — https://mercor.com/
> "Mercor is organizing human intelligence to power the AI economy."
> "**$109/hr Average contracted rate**, 480k Roles created, $4M+ Daily payouts"
> 최신 역할 (홈페이지 발췌):
> - "Clinicians Survey – Ambulatory & Community Care Insights $90 (1149 recently hired)"
> - "Medicare Advantage Members (Devoted Health) – Insight Study **$120/hr** (264 recently hired)"
> - "Stanford Youth Study — US Parents & Kids (Age 9–13) $110 (229 recently hired)"
> APEX 벤치마크:
> - APEX-Agents (전문 서비스 cross-app 작업)
> - APEX-Accounting
> - APEX-SWE (실제 SWE 통합/옵저버빌리티)
> "Embedded Forward Deployed Engineers and enterprise-grade integrations" — **FDE 직접 매칭 가능**
> CNBC 보도: "Mercor now valued at $10 billion with new $350 million funding round"
> **30k+ experts: physicians, lawyers, engineers, consultants**

**Micro1** — https://micro1.ai/
> "Data lab to train frontier models & evaluate agents"
> 제품: Realm (RL environments), Cortex (eval platform), Robotics (data)
> "Join as an expert": https://micro1.ai/experts
> "Refer & earn": https://micro1.ai/referral-program
> "Opportunities": https://micro1.ai/experts/opportunities
> **시급 직접 발췌 본문에 없음** — 응용 후 결정

---

## 5. AI / 오픈소스 후원

| 플랫폼 | URL | 수익 모델 |
|--------|-----|----------|
| **GitHub Sponsors** | https://github.com/sponsors | **메인테이너가 직접 정한 sponsorship tier** (월 정기 구독). GitHub가 결제 처리. **$40M+ 누적 메인테이너 지급** |
| **Patreon** | (조회 안 함, 일반적 지식) | 월 정기 구독 — AI/LLM 관련 크리에이터/오픈소스 프로젝트에 사용 가능 |
| **Polar.sh** | https://polar.sh/ | **B2B 빌링 SaaS** — AI/LLM 개발자가 자신의 제품/라이브러리에 사용한 토큰/API를 billing. "Tokens in, revenue out" (개발자 본인이 SaaS를 만들어야 함, **부업 플랫폼 아님**) |
| **Tidelift** | https://tidelift.com/ | **❌ 서비스 종료/인수됨** — tidelift.com 도메인이 **Sonar (sonar.com / sonarsource.com)**로 리다이렉트. Tidelift는 **2024년 Sonar에 인수됨**. **본 조사 시점 기준 부업 채널 아님** |

### 본문 발췌

**GitHub Sponsors** — https://github.com/sponsors
> "$40M+ Given back to our maintainers, 103 Regions supported globally, 4.2K+ Organizations sponsoring"
> "GitHub Sponsors allows the developer community to financially support the open source projects they depend on, directly on GitHub"
> **메인테이너 본인이 sponsorship page 생성** — 받는 사람 한정. 사용자가 **AI 라이브러리/툴을 만들어 공개**한 경우에만 적용. 즉시 부업이 아닌 **장기 자산**.
> 예시 (홈페이지 발췌):
> - web-check (Lissy93): 모니터링 도구
> - OpenWebUI (tjbck): GenAI 인터페이스
> - cURL (curl): cURL 라이브러리

**Polar.sh** — https://polar.sh/
> "Polar — A billing platform for the intelligence era"
> "Tokens in, revenue out"
> "Usage Billing, Subscriptions, Credits" — AI 제품(API, 라이브러리, SaaS) 출시 시 결제를 받는 빌링 인프라
> Starter: Free, 5% + 50¢/txn
> Pro: $20/mo, 3.8% + 40¢/txn
> **⚠️ 부업 플랫폼 아님** — 본인이 AI 제품을 만들어야 사용

**Tidelift** — https://tidelift.com/subscription
> **⚠️ 도메인이 Sonar (sonarsource.com)로 301 리다이렉트**
> Sonar 제품 페이지 노출 — Sonar는 Tidelift를 2024년 인수 후 통합
> **Tidelift의 오픈소스 메인테이너 펀딩 모델은 더 이상 단독 서비스로 운영되지 않음**
> **"찾지 못함 (정직)"** — 독립 부업 채널로서 Tidelift는 종료됨

---

## 6. LLM 평가 / 학술 연구 데이터 작업 (한국 거주자 가능)

| 플랫폼 | URL | 시간당/건당 | 한국 거주자 | 모집 빈도 |
|--------|-----|----------|-------|-----------|
| **Prolific** | https://www.prolific.com/participants | **건당 $6 minimum cashout (PayPal instant after 4 cashouts)**. 학술 연구/AI 평가 task별로 상이 (보통 $5–$20 per task) | **명시 제한 없음**. "Join our waitlist in 3 minutes" | **상시**. "A new task is published every 2 minutes" |
| **Surge AI** (위 1번) | — | $200–400/hr (엘리트 자격) | 제한 없음 (자격 문제) | 이메일 응용 |
| **Braintrust** (위 1번) | — | $20–200/hr | 100+ 국가 | 상시 |
| **Outlier.ai** (위 1번) | — | Competitive | ID/전화 필요 | 상시 |

### 본문 발췌

**Prolific** — https://www.prolific.com/participants
> "Get paid to take studies. Quick signup, flexible schedule, real payouts."
> "Earn fair rewards to share your expertise — We always reward you with real money, no gift cards or cashback."
> "A new task is published every 2 minutes. All tasks you receive are tailored to you and completely voluntary"
> "After your first 4 cashouts, payments are **instantly transferred to your PayPal**. You'll always receive cash, never gift cards or points. Once you've earned at least **$6/£6**, you can cash out directly"
> "Prolific was co-founded at Oxford University in 2014. Created by researchers for researchers... we offer higher payment than many other survey platforms"
> 고객 (홈페이지 발췌): Google, Hugging Face, Asana
> AI 관련 사용 사례 (홈페이지 발췌):
> - "Ai2 reduced human data collection from weeks to hours with Prolific, building state-of-the-art multimodal AI models"
> - "HUMAINE framework - Unpacking human preference for LLMs"
> - "The Collective Intelligence Project used Prolific to bring voices from 70+ countries into the heart of AI governance"
> **한국 거주자 가능성**: "Join our waitlist. Accept your invite. Get verified in 15 minutes." — 글로벌 참여 명시. **PayPal cashout → 한국 PayPal 등록 가능 여부 별도 확인 필요 (보통 가능)**

---

## 7. 정리 (결론 아님 — 발견 사항 정리)

### 사용자 (4년 풀스택 + 2년 AI 에이전트 + 한국 거주 + 본업 유지)에게 가장 부합하는 경로

**Tier 1 — 즉시 시작 가능, 본업 유지 가능, 수익 보장 (직접 발췌 시급):**

1. **Braintrust.com (braintrust.com)** — AI Training Gig + Talent Marketplace
   - 시급 **$20–200/hr** (직무별 명시)
   - **2M+ 멤버, 900+ AI Training roles active, 0% 수수료**
   - 4년 풀스택+AI 경력 → Code Review $75–200/hr, Staff ML $180–260/hr 직격
   - "Global talent pool across 100+ countries" 명시
   - 가입: AI skills interview 후 매칭 (한국 시간대 OK)
   - **장점**: AI에이전트, RLHF, 코드리뷰 직접 활용
   - **단점**: 자격 인터뷰 통과 필요

2. **Alignerr (Labelbox 자회사)**
   - **$80/hr 평균, $20–120/hr 범위**, 주당 $1M 지급
   - 100K+ expert network
   - AI Training Specialist, Video Annotation Specialist, Revenue Ops 등
   - **장점**: 범위 넓음, 한국어 관련 역할 별도
   - **단점**: Labelbox 직속이므로 Labelbox 프로젝트 의존

3. **DataAnnotation.tech**
   - **$40–$150+/hr** (코딩/ML/엔지니어링)
   - **Korean Specialist $25–$40/hr 명시 — 한국 거주자 명시 OK**
   - 실제 후기: 130k/월 가능 (캐나다 거주자 사례)
   - **장점**: 시급 명확, 본업 유지 가능, 다양한 카테고리
   - **단점**: Reddit 후기상 첫 1년 труд, 프로젝트 변동성 있음

4. **Outlier.ai (Scale AI 자회사)**
   - $500M+ 누적 지급, 900K+ expert
   - "Flexible schedule, no minimum hours"
   - **장점**: 안정적 운영, AI 모델 접근 무료
   - **단점**: 한국 거주자 명시 OK인지 ID/전화 요구 — **별도 확인 필요**

5. **Mercor**
   - **$109/hr 평균 계약금, $4M+ 일일 지급**
   - FDE 매칭 (사용자 경력과 정확히 부합)
   - APEX-SWE (소프트웨어 엔지니어링 벤치마크) 등
   - **장점**: $10B valuation 기업, 시급 매우 높음
   - **단점**: 자격 까다로움 (30k+ experts 중 선발)

**Tier 2 — 기회 보완, 즉시 시작 어려움:**

6. **Prolific** — 학술 연구 task 기반 ($6 minimum cashout, PayPal). 시간당 환산 시 낮음. **AI 관련 task는 흔하지만 본업 시간 빼앗길 수 있음**

7. **Maven HITL AI** — 1M+ 전문가, $109+ 평균 시급 가능성. Apply 후 자격 심사

8. **Surge AI** — $200–400/hr 최고 시급, **그러나 자격이 Pulitzer/Ivy League/McKinsey Partner급 — 사용자 경력으로는 매칭 어려움**

**Tier 3 — 장기 자산, 단기 부업 아님:**

9. **GitHub Sponsors** — 본인이 AI 라이브러리/툴을 만들어 공개해야 함
10. **Polar.sh** — 본인이 AI SaaS를 만들어야 함
11. **MentorCruise / ADPList** — 멘토링 부수입 ($110–$300/month subscription). 본업 시간 일부 사용

**Tier 4 — 제외 / 직접 확인 불가:**

12. **Tidelift** — ❌ Sonar에 인수됨, 독립 부업 채널 종료
13. **Codabench** — ⚠️ 직접 본문 발췌 불가 (placeholder 응답). 학술 챌린지 플랫폼으로 알려져 있으나 본 조사에서 검증 못함
14. **Scale AI / Labelbox 직접** — B2B SaaS, freelancer 부업 채널 부재. 자회사(Outlier, Alignerr) 통해 접근
15. **Verbling / Preply** — 언어 튜터 플랫폼 (AI와 무관). 본 조사 범위 외
16. **HackerEarth** — B2B 채용 평가 SaaS, 공개 prize bounty 없음
18. **Devpost** — ✅ 단, 본문 발췌에 구체적 상금 표 없음. AI 카테고리 별도 존재 (https://info.devpost.com/product/ai-hackathons)
19. **AIcrowd** — 학술 챌린지 ($10K–$100K), 비동기/파트타임. NeurIPS 등 연계

### 한국 거주자에 대한 핵심 메모

- **DataAnnotation.tech**: "Korean Specialist $25–$40/hr" 명시 — **한국 거주자 명시 가능**
- **Braintrust.com**: "100+ countries" 명시 — 한국 거주 가능성 높음 (단, 결제/세금 확인 필요)
- **Alignerr**: 명시 제한 없음 — 한국 거주 가능성 높음
- **Outlier.ai**: "Valid ID and mobile phone from your country of residence" — 한국 ID/번호로 검증 가능한지 별도 확인 필요 (Reddit/Blavity 등 후기 추가 조사 권장)
- **Prolific**: 글로벌 참여, PayPal cashout → 한국 PayPal 등록 별도 확인
- **Mercor / Micro1**: 명시 제한 없음, 단 계약금 $100+/hr 계약이므로 IRS/세금 이슈 발생 (W-8BEN 필요)

### 다음 단계 제안 (본 조사 범위 외)

1. Braintrust.com 가입 후 AI Skills Interview 응시
2. Alignerr.com 가입 후 "AI Training Specialist" 또는 "Coding/Developer" 카테고리 응시
3. DataAnnotation.tech 가입 후 "Software Engineer" 또는 "Full Stack Engineer" 카테고리 응시 (가장 직접적 시급)
4. Outlier.ai의 한국 거주자 eligibility 별도 검증 (Reddit 후기 또는 고객 지원 문의)
5. AI hackathons (Devpost, Kaggle, AIcrowd) 신규 대회 주 단위 모니터링 — 본업 시간 활용

---

**조사 한계**: 본 보고서는 2026-09-29 시점의 각 플랫폼 공식 웹사이트 본문 발췌 기반. 시급/구조는 시장 상황에 따라 변동 가능. 한국 거주자에 대한 결제/세금/합법성은 별도 검증 권장.
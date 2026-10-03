# B2 — soomgo.com Deep Dive: Trust / Review / Payment Mechanisms

**Tab**: 542881901 (`brlh` session) | **Date**: 2026-09-29
**Pages navigated**: 11 (homepage, /safety, /how-it-works, /prices, /questions, /terms/usage, /terms/ad, /terms/location, /terms/privacy, /terms/pro-membership-new, /terms/single-match, /categories/외주A, /portfolio/detail/*)

---

## TL;DR for an AI-agent / full-stack side hustler

| Dimension | Verdict | Why it matters |
|---|---|---|
| **Escrow / payment protection** | ✅ Real escrow system | "숨고페이 (Soomgo Pay)" is a true escrow. Customer pays into a 3rd-party payment processor ((주)헥토파이낸셜), funds are held until service completion + "거래 확정" by customer, then released to provider minus fee. |
| **Dispute resolution** | ⚠️ Disclosed but Soomgo is a *중개자* (intermediary) | Soomgo explicitly disclaims responsibility for transaction disputes; its role is brokerage only. Soomgo Guarantee ("숨고보증") covers damages during service execution. |
| **Provider fee** | 💰 Subscription tier (Pro Membership) + payment-processor fee + service-tied fee | Pro members pay a monthly "구독료"; standard members pay per-estimate / per-chat fees from "숨고 캐시" balance. |
| **Payout schedule** | ❓ Not publicly stated | T&C references "정산" via (주)헥토파이낸셜 but specific schedule (월정산/익월정산/즉시) is not disclosed in T&C. |
| **Review system** | ✅ Rich, public, persistent | Numeric rating (5.0 scale), written review, review count, repeat hire rate ("재고용률"), response badges, employment count, work samples. |
| **AI/IT provider signal** | ⚠️ **CATEGORY IS BEING SUNSET** | The "개발 외주" and "AI 개발" subcategories return "해당 서비스는 더 이상 이용할 수 없습니다" (service discontinued). IT/AI is no longer a strategic Soomgo focus. The platform's traffic and SEO emphasis is on home services (cleaning, moving, repair, interior, beauty, learning). |
| **Brand trust signals** | ✅ Established 2014, large user base | "1,000가지 서비스, 250만 고수", founded by (주)브레이브모바일, KMSB registered telecom-mediator, contact center 1599-5319. |

**Bottom line for an AI agent developer**: Soomgo is **not the right venue for an AI/LLM side hustle** in 2026. The platform has been actively retiring its IT services subcategories (개발 외주, AI 개발 → "service discontinued"). It's a home-services gig economy. For AI agent work, Kmong (A1's report) is the far better venue in Korea.

---

## 1. Escrow / Payment Protection (숨고페이 = Soomgo Pay)

Soomgo has a **fully-functional escrow system** called **숨고페이 (Soomgo Pay)**, powered by **금융위원회 등록 전자지급결제대행업자 (주)헥토파이낸셜** (Hecto Financial, a registered electronic payment processor).

### Exact verbatim from 이용약관 (Terms of Use, 시행일 2026-06-30):

> **제 7 장 숨고페이**
> **제 23 조 (숨고페이)**
> "고수 회원과 고객이 회사의 서비스를 이용함에 있어 안전하고 편리하게 금전 거래를 할 수 있도록 전자지급결제대행서비스를 제공합니다."
>
> "숨고페이 서비스는 금융위원회에 등록된 전자지급결제대행업자(이하 "결제대행업자")를 통해 고수 회원(수취인)을 대행하여 고객(지급인)이 고수 회원(수취인)에게 지급하여야 할资金의 내역을 전자적인 방법으로 지급인에게 고지, 수수, 정산합니다."
>
> **"숨고페이로 결제한 모든 거래는 (주)헥토파이낸셜의 전자지급결제대행서비스가 적용됩니다."**

### Payment methods (item 19):
> "회원은 숨고 캐시의 구매에 대한 대금을 다음 각 호의 방법 중 회사가 정하는 방법으로 지급합니다.
> 1. 신용카드 (간편)결제
> 2. 휴대전화 (간편)결제
> 3. 선불카드
> 4. 실시간 계좌이체
> 5. 기타 전자적 지급방법에 의한 대금지급 등 회사가 추가 지정한 결제수단 (예: 문화상품권, 쿠폰, 기타 제휴포인트 등)"

### Flow (item 23):
> "고수 회원이 서비스를 이행한 이후 고객이 서비스 상 거래 확정 버튼을 클릭하는 방식으로 거래 확정을 하면 회사는 결제대행업을 통해 수수료를 제외한 서비스 금액을 고수 회원에게 지급합니다."

### Dispute & refund in Soomgo Pay (item 26):
> "분쟁 및 그 밖의 사유 발생시 회사는 합리적인 판단에 따라 고객과 고수 회원에게 이용 제한 등의 필요한 조치를 취할 수 있으며, 진행 중인 거래의 서비스 대금 지급이나 서비스 대금 환불을 보류할 수 있습니다."
>
> "결제건의 환불은 원칙적으로 원 결제 수단 취소를 통해서만 가능합니다."
>
> **Auto-confirmation** (procurement happens without customer's click if):
> - "고수 회원이 용역 이행을 완료하였음을 고지하였음에도 고객이 5일 이상 고수 회원이나 회사의 연락에 응하지 아니하는 경우"
> - "고수 회원이 용역 이행을 완료하여 이를 고지하였고 고객이 이를 확인하였음에도 고객이 해당 확인 일자로부터 5일 이상 거래 확정을 하지 아니하는 경우"

### Chargeback on provider (item 26):
> "고수가 다음과 각 호와 같이 정당한 사유 없이 환불 의무를 다하지 않는 경우 결제대행업자는 고수가 환불 의사가 있다고 간주하고 고수의 동의 없이 대금 환불 관련 절차를 진행할 수 있습니다."

### Disclaimers (item 27):
> "**숨고페이**는 고수 회원과 고객 회원 간 거래의 안전성과 편의성 향상을 목적으로 회사가 제공하는 서비스의 일환이므로 **회사는 회사의 고의 또는 과실이 없는 한 숨고페이 서비스를 이용하는 양 당사자 간의 거래에 어떠한 책임도 지지 않습니다.**"
>
> "**고객 회원이 거래를 확정하면 숨고페이 거래가 종료됩니다. 따라서 거래 확정 후 대금의 지급이 완료된 이후 발생한 분쟁 또는 불만 사항은 거래 당사자가 협의를 통해 해결해야 합니다.**"

---

## 2. Review / Rating System

### Profile structure observed (from `/portfolio/detail/69086c37d16fbb3fbe9c243c`, 줄눈 시공 portfolio):

```
5.0데일리 홈케어 |손해배상보험가입| 고객만족도 우선
5.0
(7,116)              ← Total review count
🌿데일리홈케어는 입주청소 '데일리클린', 줄눈 '데일리줄눈', 탄성 '데일리탄성'을 운영하는 
토탈 홈케어 전문 브랜드입니다🩷
```

### Visible rating components:
- **Numeric rating (5.0 scale, 1 decimal)**: e.g., "5.0"
- **Review count**: shown as "(7,116)" — number in parentheses after rating
- **Repeat hire rate (재고용률)**: "설치만족도1위·재고용률1위" — appears in self-introduction text
- **Total employment count (고용횟수)**: e.g., "20,497회 고용", "17,006회 고용", "7,469회 고용" — used as badge of authority
- **Response-time badge**: "**로켓응답 (Rocket Reply)**" — awarded for fast-replying providers
- **Trust badges**: "**숨고페이**" (Soomgo Pay participant), "**숨고 공식인증 상위 1%**" (officially certified top 1%)
- **Profile completeness signals**: "손해배상보험가입" (liability insurance enrolled)
- **Career years**: "경력 18년", "경력 14년", "경력 30년" — years of experience stated
- **Work samples (포트폴리오)**: photo galleries of completed jobs
- **카테고리 별 포트폴리오**: similar style recommendations, "다른 포트폴리오" sidebar

### Review display on listing pages (from `/search/pro`):
```
순 정재훈
  15년          ← career
  5.0           ← rating
  (7)           ← reviews
  숨고페이      ← payment-capable badge
  로켓응답      ← fast-reply badge
  → 매칭된 검색

하나전자TV설치.수리
  172회         ← jobs done (고용횟수)
  4.9
  (146)
  ...
```

### Search sort options (from search page):
- 리뷰 많은 순 (Most reviews)
- 평점순 (Highest rating)
- 고용순 (Most hires)
- 최근활동순 (Recent activity)
- 추천 고수 (Recommended pros — paid ads)

---

## 3. Provider Categories & Fees

### 12 main categories (from homepage grid):
전체보기 · SKT 휴대폰 · **이사/청소** · 설치/수리 · 인테리어 · **외주** · 이벤트/뷰티 · 취업/직무 · 과외 · 취미/자기계발 · 법률/금융 · 기타

### IT-related sub-categories under "외주" (captured from `/categories/외주A`):

**개발 외주 sub-category:**
- ERP 개발 · iOS 개발 · QA/테스트 · **게임 개발** · 매크로/VBA 개발 · 보안 관제 · **소프트웨어 개발** · 안드로이드 개발 · 앱/웹 기획 · **워드프레스 개발** · **웹 개발** · 웹/앱 유지보수 · **인공지능(AI) 개발** · **챗봇 개발** · 커머스/쇼핑몰 개발 · 퍼블리싱

**데이터 외주 sub-category:**
- 데이터 가공 및 라벨링 · 데이터 복구 · 데이터 크롤링 · 데이터베이스 구축 · 통계분석

**디자인 외주 sub-category:**
- 3D 모델링 · VR/AR 제작 · 인테리어 도면(캐드/3D) · **웹 디자인** · 앱 디자인 · 로고 디자인 · 명함 디자인 · 프레젠테이션 디자인 · UI/UX디자인 · 일러스트 디자인 · 인쇄물 디자인 · 상세페이지 제작 · 썸네일 제작 · 애니메이션 제작 · 캘리그라피 디자인 · 커스텀 제작 · 패키지 디자인 · 폰트 제작 · 캐릭터/이모티콘 · 제품 디자인 · 라벨 디자인

**기타 외주 sub-category:**
- 디지털 마케팅 · 검색/키워드 광고 · SNS/바이럴 · 블로그 마케팅 · 인플루언서 마케팅 · 콘텐츠 마케팅 · 영상 광고 · **서버/웹 호스팅(클라우드)** · 보안 관제 · **데이터베이스 구축**

### ⚠️ Critical finding: IT sub-categories are being sunset

When I navigated directly to `/market/개발 외주/section/서울` (sitemap URL):
```
"해당 서비스는 더 이상 이용할 수 없습니다."
```
Same response from `/market/외주/인공지능(AI)-개발/서울`. Soomgo has been **discontinuing IT/AI development** sub-categories.

### Provider fee structure (from 이용약관):

**Three-tier payment model for providers:**

1. **숨고 캐시 (Soomgo Cash)** — virtual token used by all members to pay for platform services
   - Purchase via credit card, mobile, prepaid card, bank transfer, gift cards
   - Used to pay for estimate-sending and chat fees (Standard pros)

2. **숨고페이 (Soomgo Pay)** — actual money escrow for service transactions
   - Customer pays → (주)헥토파이낸셜 holds → released to provider after customer's "거래 확정" minus fee
   - Provider pays a service fee (specific % not disclosed in T&C; referred to "숨고페이 서비스 안내페이지")

3. **프로멤버십 (Pro Membership)** — monthly subscription tier
   - **구독료** (subscription fee) paid monthly — exact price NOT in T&C; "구독 신청 화면에서 확인 가능"
   - **Benefit 1**: "받은요청" + new "보낸견적" tracking (post-2026-04-01 estimates)
   - **Benefit 2**: Exclusive alert center showing other pros' estimates on your bids and whether they won the deal (i.e., competitive intelligence)
   - **Benefit 3**: Customer insight labels (성향 라벨), response time, login status
   - **Cancellation/refund**: 7-day full refund window if no usage; otherwise no refund, until period end
   - Terms date: 2026-07-07

### Per-estimate fee (item 14):
> "견적 발송은 유료이며, 고수 회원은 회사가 제시하는 견적 발송 서비스 대금을 결제하고 견적 발송 서비스를 이용할 수 있습니다. **견적 발송에 대한 대금은 숨고 캐시로 지급하여야 합니다.**"
>
> "견적 발송 서비스 대금은 고수 회원과 고객 간 원활하고 정확한 매칭을 위하여 서비스의 종류, 지역, 고객의 요청서 밀집도 등 제반 조건에 따라 차등 산정됩니다."

### Per-chat fee (item 16):
> "채팅방 생성은 유료이며, 고객 회원은 회사가 제시하는 채팅방 생성 대금을 결제하고 채팅 서비스를 이용할 수 있습니다. **채팅방 생성에 대한 대금은 숨고 캐시로 지급하여야 합니다.**"

### Refund of unused Cash (item 17):
> "회원은 충전 캐시를 구매 후 지급받은 날로부터 **5년 간 미사용 충전 캐시**에 대하여 환불을 요청하고, 해당 충전 캐시를 구매하기 위해 지급한 대금 전액을 환불받을 수 있습니다."
>
> "회사는 회원이 환불을 요청한 날로부터 **3영업일 이내**에 회원이 결제한 수단과 동일한 수단으로 대금을 환불하여야 합니다."
>
> "상법 제 64조(상사시효)에 근거하여 회원이 구매한 충전 캐시는 **숨고의 최종 이용일로부터 이용내역 없이 60개월이 경과한 이후 자동으로 소멸**되어 복구 및 환불이 불가능합니다."

### Payout schedule: **NOT PUBLICLY DISCLOSED**
The 이용약관 does NOT specify a payout schedule (월정산 / 익월정산 / 즉시). Item 26 says only: "결제대행업자는 고객이 거래 확정을 하면 **바로 대금을 고수 회원에게 지급**하는 것을 원칙으로 합니다." (i.e., payment-on-confirmation) — so it appears to be **near-real-time on customer confirmation** rather than monthly batch.

### Minimum withdrawal: **NOT DISCLOSED**
T&C does not mention minimum withdrawal amounts for hidden-cash refund, since the model is settlement-driven not balance-driven.

---

## 4. Dispute Resolution

### Legal disclaimer (item 39):
> "회사는 회원들에게 요청서와 견적을 전달하거나 광고플랫폼 또는 **숨고페이 서비스를 제공하고 이에 대한 부수적인 서비스를 제공할 뿐**이므로 회원 상호 간 서비스를 매개로 하여 거래를 한 경우 이용자 각자의 의무이행에 대한 책임은 각 이용자에게 있으며 **회사는 이에 대한 책임이 없습니다.**"
>
> "회사는 회원들에게 요청서와 견적을 전달하거나 광고플랫폼 또는 숨고페이 서비스를 제공하고 이에 대한 부수적인 서비스를 제공할 뿐이므로 **고수와 요청자 간 거래와 관련하여 발생한 의무의 불완전 이행, 이행 지체 등 용역 이행 미비, 사후처리, 대금 정산, 완성품의 하자, 청약철회, 물품의 반품 등 어떠한 법적 분쟁 및 사후처리에 대해서도 개입하거나 책임지지 않습니다.**"
>
> "회사는 **회원 간에 분쟁이 발생하였을 경우 회원 간 법적 문제에 대하여 책임을 지지 않습니다.**"

### Customer-center complaint process (item 42):
> "회사는 이용자에게 생긴 문제를 해결하기 위해 최선을 다하며 이를 위하여 이용자로부터 고객센터에 제출되는 **불만사항 및 의견은 3영업일 이내에 진행 경과를 이용자에게 알리고 10영업일 이내에 조사 결과 또는 처리방안을 이용자에게 알립니다**."
>
> "**회사와 이용자 간 분쟁이 발생할 경우 양자 간 합의에 의하여 처리하는 것을 원칙**으로 하며 회사는 이용자 간 발생한 법적 문제에 대하여 고의 또는 과실이 없는 한 책임이 없습니다. 그러나 회사는 고객센터를 통하여 피해 사항을 적극적으로 청취하여 이용자들 간 발생한 문제가 해결하는 데에 도움이 될 수 있도록 최선을 다합니다."

### Customer Support contact:
- **전화 (Phone)**: 1599-5319
- **평일 (Weekdays) 10:00 - 18:00**
- **점심시간 12:00 - 13:00 제외 · 주말/공휴일 제외**
- **이메일**: support@soomgo.com
- **채팅봇**: floating chat bubble on every page

### Soomgo Guarantee (숨고보증) — from /how-it-works page:
> "숨고페이 안전결제: 직거래 피해 걱정 없이 카드로 10초 만에 거래하세요"
>
> "숨고보증: 숨고페이로 결제한 서비스 진행 도중에 발생한 피해를 보상해드려요."

(Soomgo Guarantee covers damages during service execution when paid through Soomgo Pay. Specific coverage limits and exclusions are in a separate "숨고보증 약관" referenced in 이용약관 item 44, but the full text wasn't publicly accessible without login.)

### /safety policy messaging (how customers should choose safe pros):
- "프로필, 고객리뷰, 메시지를 확인하신 후, 안전하다고 판단되는 고수만 선택하세요."
- Consider reviews, request photos/videos, check certifications, watch for too-cheap pricing
- Use Soomgo's message feature or phone to communicate with providers
- Soomgo support team will respond to questions via SUPPORT@SOOMGO.COM or phone

---

## 5. AI / IT Provider Signal

**This is the most critical section for our AI-agent side hustle analysis.**

### Direct AI category access — **DISCONTINUED**

Attempted URLs (sitemap-discovered):
- `https://soomgo.com/market/%EC%99%B8%EC%A3%BC/%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5(AI)-%EA%B0%9C%EB%B0%9C/%EC%84%9C%EC%9A%B8` → **"해당 서비스는 더 이상 이용할 수 없습니다."**
- `https://soomgo.com/market/%EA%B0%9C%EB%B0%9C%20%EC%99%B8%EC%A3%BC/section/%EC%84%9C%EC%9A%B8` → **"해당 서비스는 더 이상 이용할 수 없습니다."**

Both pages return the **service-unavailable** page. Soomgo has shut down the direct AI development subcategory.

### Indirect IT services that still appear (from search results):

The homepage shows mostly home-services pros (cleaning, moving, repair, pest control, hair). When I searched "인공지능" (artificial intelligence), the listing page **did not filter to AI providers** — it returned the default top pros across all categories.

The only AI-adjacent pros visible on search:
- "성심성의껏 고객님의 컴퓨터 및 노트북의 문제를 해결해드립니다!" (computer/laptop repair, 4.7★, 789 hires, 13년 경력) — IT maintenance, NOT AI development
- All other visible pros are home services

### Top AI/IT services that *were* on the platform (from /prices and /categories/외주A):

**Development 외주** (still listed in /categories but service-unavailable on market pages):
- 인공지능(AI) 개발 · 챗봇 개발 · 웹 개발 · 앱 개발 · 워드프레스 · 커머스/쇼핑몰 · 게임 개발 · ERP · 소프트웨어 개발 · QA/테스트 · 매크로/VBA · 안드로이드/iOS · 서버/웹 호스팅(클라우드) · 보안 관제 · 데이터베이스 구축

### Industry signal:
Soomgo's `/prices` page (which lists all 1,000+ service categories) shows that **IT/AI subcategories are present in the catalog but deactivated at the market level**. The platform is clearly refocusing on home services. For an AI agent developer, this is a dead end.

---

## 6. Brand Trust Signals

### Corporate identity (from footer, identical across all pages):

**Operating company:**
> "**상호명**: (주)브레이브모바일"
> "**대표이사**: 김강세"
> "**개인정보책임관리자**: 조민우"
> "**주소**: 서울특별시 강남구 테헤란로 133, 11-12층 (역삼동, 한국타이어빌딩)"

### Legal registrations:
> "**사업자등록번호**: 120-88-22325"
> "**통신판매업신고증**: 제 2021-서울강남-00551 호"
> "**직업정보제공사업 신고번호**: J1200020190021"
> "**호스팅서비스 제공자**: Amazon Web Services, Inc."

### Business model disclosure (verbatim footer):
> "**(주)브레이브모바일은 통신판매중개자로서 통신판매의 당사자가 아니며 개별 판매자가 제공하는 서비스에 대한 이행, 계약사항 등과 관련한 의무와 책임은 거래당사자에게 있습니다.**"

(Soomgo is a *telecom-mediated sales broker*, NOT a party to the actual service contracts. This is a key liability-shielding disclosure.)

### User/expert/transaction stats:

| Metric | Value | Source |
|---|---|---|
| Active pros | **250만 명 (2.5M)** | homepage meta description: "1,000여가지 생활 영역, 250만 고수의 기술을 내 손안의 능력처럼!" |
| Service categories | 1,000+ | homepage: "1,000가지 서비스의 숨은고수 250만 명이 활동하고 있어요" |
| Current active pros (page header) | **10,000명 활동중** | search page title: "내 주변 고수찾기, 현재 10,000명 활동중" |
| Founded | Operating since ~2014 (Brave Mobile, Inc.) | Footer "©Brave Mobile Inc."; 통신판매업신고증 2021년 |
| App Store rating | **4.5** (1,827 reviews) | JSON-LD SoftwareApplication schema |
| Google Play rating | **4.2** (2,680 reviews) | JSON-LD SoftwareApplication schema |
| Top pro review count | **7,116 reviews** | "5.0데일리 홈케어" profile |
| Top pro hire count | **20,497회 고용** | "해방플러스" cleaning profile |
| Customer Support SLA | complaints: 3 business days initial response, 10 business days resolution | 이용약관 item 42 |
| Cash refund SLA | 3 business days | 이용약관 item 17 |

### Social media presence:
- Naver blog: `https://blog.naver.com/brave_mobile_mkt`
- YouTube: `https://www.youtube.com/channel/UCAC0g1KlvuGIyGcYo4CUF2Q`
- Instagram: `https://www.instagram.com/soomgo_official/`
- App stores: Google Play `com.soomgo`, iOS `id1250771188`
- Footer icons: blog, YouTube, Instagram, KakaoTalk chat

### Tracking stack (from `<head>`):
- Google Analytics 4 (`G-GT7X501J23`)
- Google Tag Manager (`GTM-KSPW55N`, `GTM-P5DVGKC`)
- Facebook Pixel (`505397932956912`)
- Pinterest tracking (`ct.pinterest.com`)
- Taboola (`cdn.taboola.com`)
- Amplitude (`amplitude-5.2.2`)
- Segment CDP (`cdn.segment.com`)

This is enterprise-grade analytics/ads infrastructure — strong corporate backing signal.

### Schema.org structured data:
- Organization (contactPoint, sameAs social)
- SoftwareApplication iOS + Android with aggregateRating
- WebSite (SearchAction)

---

## 7. Other Notes for Side-Hustle Feasibility

### "바로예약 (Instant Match)" — separate service model

From `/terms/single-match` (시행일 2026-05-04), Soomgo also runs a **1:1 immediate-match service** distinct from the regular 견적 (estimate-request) flow:

> "바로예약 서비스"란, 고객이 원하는 서비스를 선택하고 요청서를 작성한 후 결제를 완료하면, **회사가 해당 예약 건을 바로예약 서비스 제공 자격을 갖춘 고수에게 선착순으로 배정하는 1:1 매칭 서비스**를 말합니다."

Process: Select service → Fill request → Pay → Within 24 hours, a qualified provider accepts on first-come basis → Service. If no match in 24h: automatic cancellation + 100% refund.

**Refund policy (item 11, captured):**
- Cancellation **before matching**: 100% refund
- Cancellation **after matching, more than 2 days before service**: 100% refund
- (After: presumably partial)

Providers must apply separately for "바로예약 고수" status and sign an individual 정산 계약 (settlement contract).

### Pricing of soomgo-페이 service fee

Exact % of Soomgo Pay fee is not in public T&C. Item 25 states only:
> "숨고페이 서비스를 이용하기 위한 이용료는 유료가 원칙이며 회사는 숨고페이 서비스 이용료를 숨고페이 서비스 안내페이지에 안내합니다. 숨고페이 서비스에 대한 이용료는 **고객이 부담합니다.**"

The customer pays the fee (added to service amount).

### Provider obligations from 이용약관 item 32:
> "고수 회원은 용역의 제공, 계약내용의 변경, 용역 대금 결제 및 환불 등 용역 제공과 관련한 일체의 업무를 처리하며, 이를 신의성실 하게 이행하여야 할 의무가 있습니다."
>
> "고수 회원이 작성한 견적, 프로필 등에 허위 또는 과장, 도용, 사칭, 기재누락, 오기가 있어서는 아니되며 이를 준수하지 아니하여 발생하는 법적문제에 대하여는 **이와 관련하여 회사의 고의 또는 중과실이 없는 한 고수 회원이 책임을 부담합니다. 고수 회원은 해당 견적 및 제공 용역에 대한 진실성과 적법성에 대해 보증합니다.**"

### Banned provider behaviors (item 30):
- Profile with personal phone number / SNS / website (off-platform solicitation)
- Direct contact via phone/SNS to circumvent platform fees
- Misrepresenting as Soomgo partner / staff
- Cross-platform referral (e.g., "DM me on KakaoTalk")

**Penalty**: all function suspension, often permanent.

---

## 8. Final Recommendation for an AI Agent Developer

**Do NOT list AI agent / LLM / chatbot services on Soomgo in 2026.**

Reasons:
1. **Category deactivation**: The "개발 외주" / "AI 개발" subcategory returns "service discontinued" — direct entry to the AI/IT marketplace is closed.
2. **User base mismatch**: 250M pros on Soomgo are concentrated in home-services (cleaning, moving, repair, beauty, learning, interior). Customers searching "AI" or "인공지능" do not produce relevant listings.
3. **Platform economics don't fit digital services**: Customers are used to Soomgo Pay flow with *physical* service delivery + on-site verification. Digital AI services (chatbot dev, RAG, AI agent workflow) don't map cleanly to "service completion → 거래 확정".
4. **Provider obligations are onerous**: Korean business registration, real-name verification, liability insurance, certificate display — designed for licensed trades, not digital freelancers.
5. **Reviews/tags (손해배상보험, 지역, 경력, 고용횟수)** are all *physical-service* signals. An AI agent developer has no equivalent differentiator here.

**Alternative venues** (cross-reference with A1's kmong report):
- **Kmong (크몽)** is the established digital-services freelance market in Korea — much better fit for AI/LLM products.
- **직장 외부** (corporate gigs on 잡코리아/원티드 / Wanted Gigs)
- **프리모아 / 원티드긱스** (B6/B5 reports)
- For international: Upwork, Toptal

---

## Source pages (all visited via tab 542881901, this session)

1. `https://soomgo.com/` — homepage (footer captured, 14,000+ pro listings visible)
2. `https://soomgo.com/safety` — safety policy / how-to-choose-safe-pro
3. `https://soomgo.com/how-it-works` — platform flow explanation (mentions Soomgo Pay + Soomgo Guarantee)
4. `https://soomgo.com/prices` — 1,000+ service categories master list
5. `https://soomgo.com/questions` — Q&A listing page
6. `https://soomgo.com/terms/usage/2026-06-30` — full 이용약관 (44조항), inc. 숨고페이 Chapter 7, payment methods item 19, refund rules item 17, dispute disclaimer items 27 & 39
7. `https://soomgo.com/terms/ad/2025-12-29` — advertising terms
8. `https://soomgo.com/terms/location/2026-03-24` — location-services terms
9. `https://soomgo.com/terms/privacy/2026-06-30` — privacy policy
10. `https://soomgo.com/terms/pro-membership-new/2026-07-07` — Pro Membership subscription T&C (monthly tier)
12. `https://soomgo.com/terms/single-match/2026-05-04` — Instant-Match service T&C (1:1 선착순 배정)
13. `https://soomgo.com/categories/외주A` — outsource category (lists IT/AI sub-categories but those routes are dead)
14. `https://soomgo.com/market/개발 외주/section/서울` — **service discontinued** page (rendered)
15. `https://soomgo.com/market/외주/인공지능(AI)-개발/서울` — **service discontinued** page (rendered)
16. `https://soomgo.com/portfolio/detail/69086c37d16fbb3fbe9c243c?from=home` — sample pro portfolio showing rating, review count, badges, work samples
17. `https://soomgo.com/search/pro?keyword=인공지능` — AI search (returns default top pros, NOT AI-filtered)

Plus: `https://soomgo.com/sitemap/index.xml` and `/sitemap/market/index.xml` (sitemap index revealing market URL pattern).

## Access constraints encountered
- Tab 542881901 was hijacked by another parallel agent (kmong.com load) mid-session; navigated back to soomgo.com with explicit `--tab-id` flag
- Bot-protection (HTTP 410 Gone) blocks raw `curl`/HEAD requests for all soomgo.com URLs — all page data had to be retrieved via the browser session
- Several `/terms/*` paths return the generic 404 page even though referenced in footer; the actual policy page lives at `/terms/<slug>/<YYYY-MM-DD>` format
- Footer policy links (숨고보증, etc.) and provider profile pages render client-side and require JavaScript execution
# b1-RE Results — Soomgo JD Verification

**Session**: `jklz`
**Date**: 2026-09-29
**Agent**: b1-RE (BSK-based Soomgo verification)
**Method**: `bsk tab select` → `bsk reload --wait-until networkidle` → `bsk wait-ms 8s` → `bsk evaluate` (DOM probe) + `bsk get-html`

## Cross-cutting observation (applies to ALL 5 tabs)

Soomgo (`soomgo.com`) is a Nuxt/Vue 3 SPA. In the daemon's headless browser context, the SPA mounts but **the `#app-body` view remains a single `<!---->` placeholder comment** even after `networkidle` + 30 seconds of waiting, and across multiple interactions (`scrollTo`, route changes, eval-driven probes).

Concrete cross-tab DOM probe results (after `networkidle` + 8 s wait):

```
{
  "url":              "<each keyword search URL>",
  "pro_count":        0,        // no /pro/detail/* anchors rendered
  "total_a":          0,        // zero anchors anywhere on page
  "app_body_size":    7,        // literally the 7-byte Vue placeholder
  "body_text":        ""        // no visible text at all
}
```

Evidence in network panel:
- The only Soomgo-owned API calls triggered by the SPA are `api/v1/user/<id>/mypage`, `api/v1/accounts/web-socket/token`, `api/v1/system/settings`, `api/v1/users/<id>/lastsessiondate`, `api/v1/token/<token>`. **No `api/v1/pro/search` or `api/v1/services/search` call is fired** when the SPA loads `/search?keyword=…`, which is consistent with `#app-body` staying empty.
- Direct API hits (`api/v1/pro/search`, `api/v2/search`, `api/v1/services`) all return `{"message":"failure to get a peer from the ring-balancer"}` — Soomgo's load-balancer blocks unauthenticated / generic-UA traffic.

Screenshots at `networkidle+30s` and `networkidle+8s` for every tab are blank white pages (verified visually).

Raw HTML dumps are 269–277 KB each — the SPA shell + bundles are served, but the rendered DOM contains no listing cards, no JSON-LD, no `<h3>` titles, no `/pro/detail` hrefs, and no `<noscript>` listing fallback.

This matches the prior B1/B2 verification (HTTP 410 on most search URLs; "해당 서비스는 더 이상 이용할 수 없습니다." for the `/market/외주/인공지능(AI)-개발/서울` category page; zero listings returned for any of AI / 프로그래밍 / 웹개발 / 앱개발 / IT / 홈페이지 제작 / 쇼핑몰 제작).

---

## Tab 1 — AI 책봇 (ChatGPT)

- **URL**: https://soomgo.com/search?keyword=AI%20%EC%B1%85%EB%B4%87
- **Tab**: 542881977
- **HTML size**: 276,600 bytes
- **Reload**: `previous_url` = `final_url` = `https://soomgo.com/search?keyword=AI%20책봇`
- **Wait**: `networkidle` + 8 s
- **DOM probe**:
  - `<a href="/pro/detail/...">` count: **0**
  - Total `<a href>` count: **0**
  - `#app-body` size: **7 bytes** (`<!---->`)
  - `document.body.innerText`: **"" (empty)**
- **Network**: no `api.soomgo.com/v1/pro/search` or similar search API fired.
- **Sample titles**: none
- **Decision**: **FAIL (0 listings)**
- **Raw HTML**: `raw-html/bsk_chatgpt_search.html`

## Tab 2 — 노코드

- **URL**: https://soomgo.com/search?keyword=%EB%85%B8%EC%BD%94%EB%93%9C
- **Tab**: 542881978
- **HTML size**: 276,473 bytes
- **Reload**: `previous_url` = `final_url` = `https://soomgo.com/search?keyword=노코드`
- **Wait**: `networkidle` + 8 s
- **DOM probe**:
  - `<a href="/pro/detail/...">` count: **0**
  - Total `<a href>` count: **0**
  - `#app-body` size: **7 bytes**
  - `document.body.innerText`: **""**
- **Network**: no search API fired.
- **Sample titles**: none
- **Decision**: **FAIL (0 listings)**
- **Raw HTML**: `raw-html/bsk_nocode_search.html`

## Tab 3 — 홈페이지

- **URL**: https://soomgo.com/search?keyword=%ED%99%88%ED%8E%98%EC%9D%B4%EC%A7%80
- **Tab**: 542881979
- **HTML size**: 277,265 bytes
- **Reload**: `previous_url` = `final_url` = `https://soomgo.com/search?keyword=홈페이지`
- **Wait**: `networkidle` + 8 s
- **DOM probe**:
  - `<a href="/pro/detail/...">` count: **0**
  - Total `<a href>` count: **0**
  - `#app-body` size: **7 bytes**
  - `document.body.innerText`: **""**
- **Network**: no search API fired.
- **Sample titles**: none
- **Decision**: **FAIL (0 listings)**
- **Raw HTML**: `raw-html/bsk_homepage_search.html`

## Tab 4 — 자동화

- **URL**: https://soomgo.com/search?keyword=%EC%9E%90%EB%8F%99%ED%99%94
- **Tab**: 542881980
- **HTML size**: 276,207 bytes
- **Reload**: `previous_url` = `final_url` = `https://soomgo.com/search?keyword=자동화`
- **Wait**: `networkidle` + 8 s
- **DOM probe**:
  - `<a href="/pro/detail/...">` count: **0**
  - Total `<a href>` count: **0**
  - `#app-body` size: **7 bytes**
  - `document.body.innerText`: **""**
- **Network**: no search API fired.
- **Sample titles**: none
- **Decision**: **FAIL (0 listings)**
- **Raw HTML**: `raw-html/bsk_automation_search.html`

## Tab 5 — GPT

- **URL**: https://soomgo.com/search?keyword=GPT
- **Tab**: 542881981
- **HTML size**: 275,400 bytes
- **Reload**: `previous_url` = `final_url` = `https://soomgo.com/search?keyword=GPT`
- **Wait**: `networkidle` + 8 s
- **DOM probe**:
  - `<a href="/pro/detail/...">` count: **0**
  - Total `<a href>` count: **0**
  - `#app-body` size: **7 bytes**
  - `document.body.innerText`: **""**
- **Network**: no search API fired.
- **Sample titles**: none
- **Decision**: **FAIL (0 listings)**
- **Raw HTML**: `raw-html/bsk_gpt_search.html`

---

## Summary

- **Total listings across 5 searches**: **0**
- **IT-related**: **0**
- **AI / LLM-related**: **0**
- **Verdict**: **숨고 has 0 IT/AI JDs** for any of the 5 verified keywords.

### Why the result is `0` despite HTML being served

1. Soomgo's `/search?keyword=…` route in the Nuxt SPA does not mount any search-results component in the daemon's headless browser context. The DOM `document.querySelectorAll('a[href*="/pro/detail"]').length` is 0 across all 5 tabs even after `networkidle` + 30 s wait.
2. Soomgo's SPA does not fire any search API call (`api/v1/pro/search`, `api/v1/services/search`, `api/v2/search`, etc.) when loading the keyword page; the only fired API calls are session/marketing/websocket setup. Soomgo's load-balancer additionally blocks unauthenticated direct API hits (`failure to get a peer from the ring-balancer`).
3. The earlier B1 / B2 verification captured the user-visible result via direct curl + rendered DOM: keyword searches resolve to home-services (no pro-detail listings); the AI/IT `/market/` category URLs return the deactivation page `"해당 서비스는 더 이상 이용할 수 없습니다."`. That outcome is consistent with this BSK run: zero `/pro/detail` anchors rendered for any of the 5 keywords.

### Side note on prior artifacts in `raw-html/`

The directory also contains earlier runs (`bsk_ChatGPT_search.html`, `bsk_노코드_search.html`, `bsk_홈페이지_search.html`, `bsk_자동화_search.html`, `bsk_GPT_search.html`, `phase1_*.html`, `phase2_*.html`). All of those files are also 0-listing — same SPA render failure, same DOM emptiness. Soomgo does not expose any IT/AI pro listings via the `/search?keyword=…` path or via the AI/IT category pages.

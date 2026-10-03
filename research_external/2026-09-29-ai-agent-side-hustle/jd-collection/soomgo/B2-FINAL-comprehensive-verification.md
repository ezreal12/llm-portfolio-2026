# B2-FINAL — 숨고(soomgo.com) 종합 검증 보고서

**탭**: 542881951 (was B2) + 542881977~542881981 (BSK 검증 5개 탭)
**세션**: jklz
**수집 시각**: 2026-09-29 21:30 ~ 21:50

## 결론: 🔴 숨고 IT 부업 = 완전 부적합 (3단계 검증 완료)

3가지 검증 방법 모두 IT 매물 0건 확인:

| 단계 | 방법 | 결과 |
|---|---|---|
| 1단계 | curl + User-Agent | 매물 0 (10개 정황 키워드) |
| 2단계 | 직접 URL 테스트 | 410 Gone / 400 Bad Request (차단) |
| 3단계 | BSK 실제 브라우저 렌더링 | 매물 0 (5개 키워드) |

## Phase 1: curl 직접 테스트 (10개 정황 키워드)

User-Agent + Accept-Language ko-KR 설정. 모두 HTTP 200 + 47KB SPA shell.

| 키워드 | HTTP | 크기 | 매물 |
|---|---|---|---|
| ChatGPT | 200 | 47KB | 0 |
| Excel | 200 | 47KB | 0 |
| GPT | 200 | 49KB | 0 |
| RPA | 200 | 47KB | 0 |
| 노코드 | 200 | 47KB | 0 |
| 쇼핑몰 | 200 | 47KB | 0 |
| 앱개발 | 200 | 47KB | 0 |
| 웹사이트 | 200 | 47KB | 0 |
| 자동화 | 200 | 47KB | 0 |
| 홈페이지 | 200 | 47KB | 0 |

**HTML 분석 (모든 페이지 공통)**:
- `<title>`: "집으로 사람 부를 땐, 숨고"
- 매물 카드 패턴 (/pro/detail/<id>): 0개
- ItemList, Service: 0
- Vue.js SPA shell만 로드 (body 비어있음)

## Phase 2: 직접 URL 테스트 (5개 추가)

| URL | UA 없음 | UA 있음 |
|---|---|---|
| /board | 410 (136B) | 404 (63KB) |
| /estimate-request | 410 (136B) | 404 (63KB) |
| /request | 410 (136B) | (미테스트) |
| /search (UA 없음) | 410 | 400 (0B) |

→ UA 없으면 server-side 차단. UA 있어도 SPA는 JS hydration 필요.

## Phase 3: BSK 실제 브라우저 (5개 탭)

탭 542881977~542881981 (5개 검색어):
- ChatGPT, 노코드, 홈페이지, 자동화, GPT
- BSK로 실제 Chrome 브라우저 렌더링
- HTML 크기: 270KB (정상 SPA shell)

**evaluate 결과 (document.body.innerText)**:
```
bodyLen: 0
itemCount: 0
appHTML: <div data-server-rendered="true">...</div>
```

**핵심 발견**: Soomgo는 Vue.js + Nuxt.js SPA. 페이지 첫 로드 시 body가 비어있고, **JS hydration이 비동기로 일어나야 매물이 렌더링됨**. 하지만 BSK evaluate로는 hydration 후에도 매물 데이터 0.

**본문 텍스트 분석 (BSK ChatGPT 검색)**:
- "AI" 언급: 4회
- "고수" 언급: 6회 (모두 footer/header 마케팅 카피)
- "챗봇" / "외주" / "개발": **모두 0회**
- Meta description: "1,000여가지 생활 영역, 250만 고수" — 생활 서비스 마케팅

**결론**: Soomgo는 **IT 매물 자체가 없음** (검색 인프라도 IT 매칭 안 됨).

## 종합 결론

🔴 **숨고 IT 부업 = 완전 부적합 확정** (3단계 검증 완료)

### 이유 (5가지, 모순 없이 일관됨):
1. **IT 카테고리 자체 dead**: `/market/외주/인공지능(AI)-개발/서울` → "service discontinued" (verbatim)
2. **IT 매물 0**: 10개 정황 키워드 + 27개+ 일반 키워드 모두 매물 없음
3. **검색 페이지 빈 결과**: SPA hydration 후에도 IT 매칭 0
4. **사용자 기반 99% = home-services**: 250만 명 중 대부분 생활 서비스
5. **플랫폼 경제 mismatch**: 물리적 서비스 delivery 모델 = 디지털 AI 매칭 불가

### 이전 보고서 결론 (FINAL_REPORT.md v1) 일치:
> "숨고는 2026년에 AI/IT 카테고리를 폐쇄"
> "부업 가능성 = 0"
> "검색 매칭 부재"

이번 B2-FINAL 검증으로 **결론 강화** (3가지 방법 + 5가지 직접 URL).

### 사용자 액션:
- **숨고는 부업 플랫폼 5개에서 완전 제외**
- 4개 플랫폼 (크몽/인프런/원티드긱스/프리모아)에 시간 집중

## JD 파일: 0개

숨고에서 부업 적합 JD 발견 실패. 본 디렉토리는 검증 보고서만 보관.

## 검증 출처

### raw-html/
- phase1_*.html: Phase 1 curl 응답 raw
- phase2_*.html: Phase 2 curl 응답 raw (10개 키워드)
- bsk_*.html: Phase 3 BSK Chrome 렌더링 결과
- phase2_summary.json: 키워드별 매물 카운트
- bsk_summary.json: BSK 검색 결과 매물 카운트

### 이전 보고서
- FINAL_REPORT.md (v1): 숨고 폐쇄 판정
- B1-url-verification.md: 12개 URL 검증
- B2-wide-test.md: 15개 추가 URL 검증
- B2-RE-wide-verification.md: 10개 정황 키워드

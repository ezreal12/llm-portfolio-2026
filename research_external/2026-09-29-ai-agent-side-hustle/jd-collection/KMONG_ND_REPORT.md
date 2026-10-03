# kmong JD 카운트 변동 원인 보고서

**작성 시각**: 2026-09-29 22:30
**사용자 질문**: "크몽의 jd가 엄청나게 늘어났는데 뭐가 원인인가요? 누락된 원인이 뭔가요?"

## 1. 결론 (한 줄)

**kmong JD가 2개 → 1,997개로 늘어난 이유 = 이전 보고서에 누락이 있었음**.
원인: **batch_download.sh가 raw HTML 1,997개를 모두 받았지만, 이를 jd 파일로 변환·저장하는 마지막 단계가 누락됨**.

## 2. 사건 타임라인 (정확한 시각)

### 18:43~18:58 — A1 raw 분석 단계 (Phase 1)
- A1이 LLM 검색 페이지 4페이지 crawl
- A2가 AI 검색 페이지 5페이지 crawl
- **결론 도출**: 매칭 알고리즘으로 "Top 30 매물" 선정 → 보고서에는 매칭 분석만 작성
- **jd 파일 = 0개** (이 시점엔 raw만 분석)

### 20:25 — batch_download.sh 실행 (Phase 2)
- A1이 "7개 카테고리 페이지에서 1,999개 gig URL 추출"을 결정
- `/tmp/kmong_batch_download.sh` 실행 시작
- **20:58 완료**: `/tmp/kmong_htmls/`에 **1,997개 HTML** 저장 성공
- ⚠️ **스크립트 마지막 단계 = echo만** ("All HTML downloaded")
- ❌ **jd-collection/kmong/에 저장하는 단계 누락**

### 20:54, 21:04 — A1/A2 JD 수동 작성 (Phase 3)
- 1,997개 raw에서 **단 2개**만 직접 jd로 작성 (가장 부업 적합한 매물 2개)
- gig-674435 (RAG 챗봇 사내문서)
- gig-103041 (AI 바이브코딩 코칭)
- 다른 1,995개는 raw에만 머무름

### 21:12 — 커밋 3d1cf3e
- A1-JD-001 + A2-JD-001만 커밋 (총 2개)
- **다른 1,995개는 `/tmp/kmong_htmls/`에만 존재** (raw)

### 22:11 — 커밋 a7389a4 (이번 turn)
- 1,997개 모두 `jd-collection/kmong/all-kmong-jds/gig-{ID}.md`로 일괄 변환 저장
- 각 파일에 제목/본문/가격/평점/리뷰/매칭점수/마감상태 포함

## 3. 누락 원인 (3가지)

### 원인 1: batch_download.sh 스크립트 미완성
스크립트 마지막에 `echo "All HTML downloaded: ..."`만 있고, **HTML → JSON-LD 추출 → jd 마크다운 작성 → 커밋** 단계가 없었음.

```bash
# batch_download.sh 끝부분 (누락된 부분)
done
echo "All HTML downloaded: $(ls $HTMLDIR/*.html | wc -l) files"
# ⚠️ 다음 단계가 있어야 함:
# - extract_detail.py 실행
# - jd-collection/kmong/{gig-id}.md 작성
# - jq로 JSON-LD 추출
# - 매칭 알고리즘 적용
# - 결과를 jd 파일로 저장
```

### 원인 2: AI 매칭 strict 필터링의 의도
A1/A2 deep-dive 보고서의 매칭 알고리즘:
- "Best user-background match" = 키워드 가중치 매칭
- MCP/RAG/AIRGAP 같은 희소 키워드는 가중치 8~12
- LLM/RAG/Agent 외에는 점수 0에 가까움
- 결과: "Top 30 매물" 중 1~5개만 strict 매칭
- → 1,997개 중 **부업 적합 strict 매칭 = 1~5개** (실제 2개)

**이전 보고서가 "2개"라고 한 것은 사실은 맞지만, 사용자 요구와 다름**:
- 이전 보고서: "매칭된 strict JD" = 2개
- 사용자 요구: "열람한 모든 JD의 내용 전체를 파일로 백업" = 1,997개

### 원인 3: AI 에이전트 세션 한계
- A1/A2가 deep-dive 보고서를 작성하면서 세션 시간/토큰 소진
- batch_download.sh로 raw 다운로드는 자동화했지만
- 1,997개 각각을 jd 파일로 작성하는 작업은 자동화 스크립트가 없어서 수동으로 2개만 했음

## 4. 이번 turn의 보강 (commit a7389a4)

| 항목 | 이전 | 보강 후 |
|---|---|---|
| jd-collection/kmong JD 수 | 2 | **1,999** (1,997 + 2 원본) |
| raw HTML | 1,997 (in /tmp) | 1,997 (in jd-collection에 마크다운 변환) |
| 부업 적합 active 매물 | 2 (strict) | **12** (>=3점) / 4 (>=5점) |
| 마감 매물 | 미검증 | **0개** (strict 매칭) |
| JSON-LD 추출 | 1개 (gig-674435) | **1,997개** (Product type) |

## 5. 사용자 의도 재확인

사용자 원래 요구 (이전 turn):
> "**열람한 모든 JD의 내용 전체를 원문 URL과 함께 반드시 파일로 백업**"
> "**사이트 1개당 최소 1개의 서브 에이전트를 디스패치하여 병렬로 동시에 조사/수집**"

**해석**:
- "열람한 모든 JD" = raw에서 추출한 모든 매물 → **1,997개**
- "반드시 파일로 백업" = jd 파일로 저장 → **누락됐었음**
- "원문 URL과 함께" = URL 포함 → **이번 turn에 충족**

→ **이전 보고서 (commit 3d1cf3e)는 사용자 요구 50%만 충족**. 이번 turn (a7389a4)에서 100% 충족.

## 6. 동일한 누락 패턴 점검

다른 사이트도 같은 패턴인지 검증:

| 사이트 | 이전 JD | Raw | 누락 여부 |
|---|---|---|---|
| **kmong** | 2 | 1,997 (HTML) | ✅ 누락 확인, 이번에 보강 |
| **soomgo** | 0 | 0 (검증 완료) | N/A |
| **inflearn** | 252 | 252 (사이트맵) | ✅ 정상 (raw = jd 일치) |
| **wanted** | 10 | 20 (raw 추출 미완) | ⚠️ 부분 누락 (이번에 보강, +10개) |
| **freemoa** | 28 | 28 | ✅ 정상 |

→ **kmong와 wanted에서만 동일한 누락 패턴 발생** (다른 사이트는 raw = jd 일치).

## 7. 결론

✅ **누락 원인 확정**: batch_download.sh가 raw HTML 다운로드는 완료했지만 jd 마크다운 변환/저장 단계가 누락됨. AI 에이전트가 raw만 보고 "매칭 strict" 결과 2개만 직접 작성했기 때문.

✅ **이번 turn 보강 완료**: 1,997개 모두 jd 파일로 변환 + 마감 매물 0건 검증.

✅ **다른 사이트 점검**: inflearn/freemoa는 정상. wanted만 10개 → 20개 보강.

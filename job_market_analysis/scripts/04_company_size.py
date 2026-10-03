# -*- coding: utf-8 -*-
"""
04_company_size.py — 회사 규모 복구.

출처를 3단계로 구분해 기록한다. 추측으로 버킷을 채우지 않는다.
  jd_text           : JD 본문에 기업구분/사원수/기업규모가 적혀 있어 그대로 읽은 것
  company_identity  : JD에는 없지만 기업 정체성만으로 버킷이 자명한 것 (OpenAI, 현대카드 등)
  INSUFFICIENT_DATA : JD에 신호가 없고 정체성만으로도 단정할 수 없는 것 → 버킷 미부여
"""
import re

# ---- 기업 정체성만으로 버킷이 자명한 건 (JD 본문 근거 아님) ----
IDENTITY = {
    "OpenAI": ("글로벌 빅테크/프런티어 AI 랩", "세계 최대 LLM 기업. JD 본문에는 규모 정보 없음"),
    "Anthropic": ("글로벌 빅테크/프런티어 AI 랩", "프런티어 AI 랩. JD 본문에는 규모 정보 없음"),
    "Mistral": ("글로벌 유니콘/프런티어 AI 랩", "유럽 대표 LLM 유니콘. JD 본문에는 규모 정보 없음"),
    "현대카드·현대커머셜 (HyundaiCard·HyundaiCommercial)": (
        "국내 대기업 (금융지주 계열)", "현대차그룹 계열 카드사. JD 본문에는 규모 정보 없음"),
    "TVING 티빙": ("국내 대기업 계열사", "CJ ENM 계열 OTT. JD 본문에는 규모 정보 없음"),
    "KRAFTON": ("국내 대기업 (KOSPI 상장)",
                "JD에 '중견기업 (사원수 1,944명) / KOSPI 상장' 기재. 실질 시가총액 기준으로는 대기업"),
    "베스핀글로벌(Bespin)": ("국내 스케일업 (글로벌 MSP)",
                        "클라우드 MSP 대형사. JD 본문에는 규모 정보 없음"),
    "애자일소다": ("국내 스케일업 (KOSDAQ 상장)", "AI 솔루션 상장사. JD 본문에는 규모 정보 없음"),
    "모레 (Moreh)": ("국내 스케일업 (AI 인프라 SW)", "JD 본문에는 규모 정보 없음"),
    "모레": ("국내 스케일업 (AI 인프라 SW)", "JD 본문에는 규모 정보 없음"),
    "micro1": ("글로벌 스타트업 (미국)", "미국 AI 인재 플랫폼. JD 본문에는 규모 정보 없음"),
    "BJAK": ("글로벌 스타트업 (말레이시아)", "동남아 보험 비교 플랫폼. JD 본문에는 규모 정보 없음"),
    "WeWork India": ("글로벌 대기업 현지법인 (인도)", "JD 본문에는 규모 정보 없음"),
    "누리미디어(DBpia)": ("국내 중소기업 (학술DB)", "DBpia 운영사. JD 본문에는 규모 정보 없음"),
}

BUCKET_ORDER = [
    "글로벌 빅테크/프런티어 AI 랩",
    "글로벌 유니콘/프런티어 AI 랩",
    "글로벌 대기업 현지법인 (인도)",
    "글로벌 스타트업 (미국)",
    "글로벌 스타트업 (말레이시아)",
    "국내 대기업 (KOSPI 상장)",
    "국내 대기업 (금융지주 계열)",
    "국내 대기업 계열사",
    "국내 중견기업",
    "국내 스케일업 (KOSDAQ 상장)",
    "국내 스케일업 (AI 인프라 SW)",
    "국내 스케일업 (글로벌 MSP)",
    "국내 중소기업",
    "국내 중소기업 (학술DB)",
    "국내 소기업/스타트업",
    "INSUFFICIENT_DATA",
]


def from_jd(e):
    """JD 본문/필드에서 규모 신호를 읽는다. (bucket, verbatim) 또는 (None, '')"""
    body = e.get('full_body') or ''
    lines = [re.sub(r'[ \t\xa0]+', ' ', l).strip() for l in body.split('\n')]
    lines = [l for l in lines if l]

    # jobkorea: 01_build_corpus 가 이미 추출해 둔 필드
    cls = (e.get('company_class') or '').strip()
    hc = (e.get('company_headcount') or '').strip()
    if cls:
        verb = '기업구분=%s / 사원수=%s' % (cls, hc or '미표기')
        if '대기업 계열' in cls:
            return "국내 대기업 계열사", verb
        if '대기업' in cls:
            return "국내 대기업 (KOSPI 상장)" if '코스피' in cls else "국내 대기업 계열사", verb
        if '중견' in cls:
            return "국내 중견기업", verb
        if '중소' in cls:
            return "국내 중소기업", verb

    # incruit: '기업규모' 블록이 한 페이지에 2개 있을 수 있다.
    #   - 직접 공고: 1개 ('중견기업 (사원수 1,944명)' + 업종=게임) → 채용 기업 본인
    #   - 헤드헌터 중개 공고: 상단 헤더카드(기업형태/업종/기업규모)는 채용 기업,
    #     하단 블록은 '업종=용역·인력알선' 인 서치펌(파워에이치알·제이앤파트너즈코리아)의 정보다.
    #     원본 확인: incruit/2609180003857 은 하단에 '중소기업 (사원수 28명) / 업종 / 용역·인력알선'.
    #   따라서 업종이 '용역·인력알선' 인 블록은 버린다.
    cands = []
    for i, l in enumerate(lines):
        if l != '기업규모':
            continue
        v = lines[i + 1] if i + 1 < len(lines) else ''
        ind = ''
        for k in range(i + 1, min(i + 5, len(lines))):
            if lines[k] == '업종' and k + 1 < len(lines):
                ind = lines[k + 1]
                break
        if '용역' in ind or '인력알선' in ind:
            continue
        if v:
            cands.append((v, ind))
    if cands:
        # 사원수가 적힌 값을 우선 채택
        cands.sort(key=lambda t: (0 if '사원수' in t[0] else 1,))
        v, ind = cands[0]
        verb = '기업규모=%s%s' % (v, (' / 업종=' + ind) if ind else '')
        hcn = None
        m = re.search(r'사원수\s*([\d,]+)\s*명', v)
        if m:
            hcn = int(m.group(1).replace(',', ''))
        warn = None
        if '대기업' in v and hcn is not None and hcn < 300:
            warn = ("인크루트가 '대기업'으로 분류했으나 사원수 %d명이다. 자본금/라이선스 기준 분류로 "
                    "보이며 인원 규모와 불일치한다." % hcn)
        if len(cands) > 1 or re.search(r'파워에이치알|제이앤파트너즈', ' '.join(lines)):
            warn = (warn or '') + ' 헤드헌터 중개 공고로 기업규모 블록이 복수 존재한다 — 서치펌 정보를 제외한 값.'
        res = None
        if '대기업' in v:
            res = "국내 대기업 (KOSPI 상장)" if '증권' not in ind else "국내 대기업 (금융/증권 라이선스)"
        elif '중견' in v:
            res = "국내 중견기업"
        elif '소기업' in v:
            res = "국내 소기업/스타트업"
        elif '중소' in v:
            res = "국내 중소기업"
        if res:
            return res, verb + ((' | _warning: ' + warn.strip()) if warn else '')

    # saramin: '기업구분' 다음 줄 + '사원수'
    if '기업구분' in lines:
        i = lines.index('기업구분')
        v = lines[i + 1] if i + 1 < len(lines) else ''
        hc2 = ''
        if '사원수' in lines:
            j = lines.index('사원수')
            hc2 = lines[j + 1] if j + 1 < len(lines) else ''
        if v:
            verb = '기업구분=%s / 사원수=%s' % (v, hc2 or '미표기')
            if '대기업' in v:
                return "국내 대기업 계열사", verb
            if '중견' in v:
                return "국내 중견기업", verb
            if '중소' in v:
                return "국내 중소기업", verb

    # jumpit: 매출액 태그
    for l in lines[:60]:
        m = re.search(r'매출액\s*([\d,]+)\s*억', l)
        if m:
            return "국내 중견기업", '매출액 태그=' + l
    return None, ''


def partial_signals(e):
    """규모 버킷을 단정할 수는 없으나 JD 에서 읽을 수 있는 간접 신호."""
    sig = []
    body = e.get('full_body') or ''
    lines = [re.sub(r'[ \t\xa0]+', ' ', l).strip() for l in body.split('\n')]
    for l in lines[:200]:
        if re.fullmatch(r'설립\s*\d+년\s*(이상|이하)?', l) or re.fullmatch(r'업력', l):
            sig.append(l)
        if re.fullmatch(r'설립\s*\d+년차.*', l) or re.match(r'^\d+년차\(\d{4}년 설립\)$', l):
            sig.append(l)
    for t in (e.get('salary_tags') or []):
        sig.append('원티드 연봉 태그: ' + t)
    if re.search(r'스톡옵션', body):
        sig.append('스톡옵션 제공 언급 (비상장 스타트업 신호일 수 있음)')
    if re.search(r'시리즈\s*[A-E]|투자\s*유치|\bIPO\b|상장\s*준비', body):
        sig.append('투자/상장 관련 언급 있음')
    seen, out = set(), []
    for s in sig:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def resolve(e):
    bucket, verb = from_jd(e)
    if bucket:
        d = {"bucket": bucket, "source": "jd_text", "evidence": verb}
        if '_warning:' in verb:
            d["_warning"] = verb.split('_warning:', 1)[1].strip()
        return d
    comp = (e.get('company') or '').strip()
    if comp in IDENTITY:
        b, why = IDENTITY[comp]
        return {"bucket": b, "source": "company_identity", "evidence": why,
                "_warning": "JD 본문 근거가 아니라 기업 정체성 기반 분류"}
    return {"bucket": "INSUFFICIENT_DATA", "source": "none",
            "evidence": "JD 본문에 사원수·기업구분·상장여부·매출 신호가 없고, 기업 정체성만으로도 "
                        "규모를 단정할 수 없음 (추측하지 않음)",
            "partial_signals": partial_signals(e),
            "_status": "INSUFFICIENT_DATA"}

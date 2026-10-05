# -*- coding: utf-8 -*-
"""
03_score.py — 매칭 점수 v2 전면 재설계 + user_match_v2.json 생성.

구 공식 (user_match_detailed.json)
    match_pct = 0.30*학력 + 0.25*코딩테스트 + 0.25*경력 + 0.20*직무카테고리
  결함: 기술 가중치 0%, 코테 전원 90점(상수), 경력기준 2년 오설정, 하한 44.5%

신 공식
    match_pct = (0.35*기술스택 + 0.25*직무카테고리 + 0.20*경력 + 0.10*학력 + 0.10*전형)
                * gate_multiplier
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

from importlib import import_module
P = import_module('02_profile')

WEIGHTS = {"skill": 0.35, "category": 0.25, "career": 0.20, "education": 0.10, "process": 0.10}

ZONE_W = {"must": 1.00, "nice": 0.50, "body": 0.30}
USER_FACTOR = {3: 1.00, 2: 0.85, 1: 0.55, 0: 0.0}

# tech_stack 은 사이트를 불문하고 '자격요건'이 아니다 (2026-10-05 교정).
#   - LinkedIn: 자동 추출값 (인테리어 공고에 'GPT, Go, R' 이 붙는 수준)
#   - incruit: 수집 스크립트(run.py)가 본문을 키워드 스캔해 만든 값
#   - saramin/rocketpunch/jumpit 등: 기업이 고른 '사용 기술' 태그. 지원자 필수 조건과 다르다
#     (예: 에너자이·다겸·복스에이아이는 CUDA/TensorRT/vLLM 이 원문상 '우대사항'인데
#      태그에 있다는 이유로 자격요건으로 집계됐다)
#   → 전부 body 구역(가중 0.30)으로 둔다. 자격/우대 판정은 원문 섹션으로만 한다.
STACK_ZONE = 'body'


# ==========================================================================
# 구역 분리
# ==========================================================================
MUST_HEAD = r'(자격\s*요건|지원\s*자격|필수\s*(요건|사항|자격)|Requirements?|Qualifications?|Minimum|' \
            r'이런\s*분을\s*찾|이런\s*경험|About You|You might thrive|What you)'
NICE_HEAD = r'(우대\s*사항|우대\s*조건|우대|Preferred|Nice to have|Bonus|플러스|Plus)'
# 우대 섹션 '제목 줄'만 인정한다 (2026-10-05 교정).
#   구 fallback 은 본문 어디든 '우대' 한 단어만 나오면 그 뒤 1,800자를 우대사항으로 잡았다.
#   원티드 UI 의 '우대 언어 / 영어', '외국어 능통자 우대' 뒤에 오는 회사 소개 전체가
#   우대사항으로 집계됐다 (다키클라우드코리아·딥파인 등).
NICE_HEAD_LINE = r'(?m)^[ \t\[\(【<■●▶◆※#*\-]*(우대\s*사항|우대\s*조건|Preferred( [Qq]ualifications?)?|' \
                 r'Nice to have|Bonus( [Pp]oints)?)[ \t\]\)】>:]*$'
RESP_HEAD_LINE = r'(?m)^[ \t\[\(【<■●▶◆※#*\-]*(\d+\.\s*)?(부여\s*업무|주요\s*업무|담당\s*업무)[ \t\]\)】>:]*$'
# 섹션 제목이 없는 서술형 공고(인크루트 AI 요약문 등)는 문장 단위로 판정한다 (2026-10-05 신설).
#   예: 넥스트증권 '…모델 서빙 및 추론 성능·비용 최적화 경험 … 도 필수 조건에 포함된다.'
#       / '… GPU 프로파일링 및 추론 최적화 경험 … 이 있는 지원자는 우대받을 수 있다.'
PROSE_MUST = r'필수|요구된다|요구되며|요구됩니다'
PROSE_NICE = r'우대'


def prose_split(text):
    """서술형 본문을 문장으로 나눠 '우대' 문장은 nice, '필수/요구' 문장은 must 로 돌려준다."""
    must, nice = [], []
    for s in re.split(r'(?<=다\.)\s+|\n+', text):
        if re.search(PROSE_NICE, s):
            nice.append(s)
        elif re.search(PROSE_MUST, s):
            must.append(s)
    return '\n'.join(must), '\n'.join(nice)


def split_qualifications(q):
    """자격요건 필드 안에 섞인 우대 항목을 떼어낸다 (2026-10-05 신설).
    예: 케인앤클루 '8) MCP 서버 구축·운영 경험 … 있으신 분 우대' (자격요건 목록 안의 우대 항목),
        Enhans 자격요건 필드 뒤에 붙은 '[ 우대 사항 ]' 블록, 현대카드 '석박사 우대.'"""
    must, nice, moved = q, '', []
    # 자격요건 필드에 '주요/부여/담당 업무' 섹션이 뒤따라 붙은 경우(incruit 파서) → 그 뒤는 본문
    m = re.search(RESP_HEAD_LINE, q)
    if m:
        moved.append(q[m.start():])
        q = q[:m.start()]
    # 자격요건 목록 안의 '기술 스택' 블록(회사 사용 스택 소개) → 다음 번호 항목 전까지 본문
    stack_block = r'(?ms)^\s*\d+\)\s*기술\s*스택.*?(?=^\s*\d+\)|\Z)'
    moved += re.findall(stack_block, q)
    q = re.sub(stack_block, '', q)
    must = q
    m = re.search(NICE_HEAD_LINE, q)
    if m:
        must, nice = q[:m.start()], q[m.end():]
    keep = []
    for item in re.split(r'\n|(?<=\.)\s+', must):
        if re.search(PROSE_NICE, item):
            nice += '\n' + item
        else:
            keep.append(item)
    return '\n'.join(keep), nice, '\n'.join(moved)


def split_zones(e):
    """JD 를 must / nice / body 세 구역 텍스트로 나눈다."""
    site = e['site']
    must, nice_in_q, body_in_q = split_qualifications(e.get('qualifications') or '')
    nice = (e.get('preferred') or '') + '\n' + nice_in_q
    # full_body 에는 '다른 회사의 추천 공고' 목록이 붙어 있어 기술 수요 집계를 오염시킨다.
    # 01_build_corpus 가 사이트별 마커로 잘라낸 body_clean 을 쓴다.
    body = '\n'.join([e.get('title') or '', e.get('responsibilities') or '',
                      e.get('body_clean') if e.get('body_clean') is not None
                      else (e.get('full_body') or ''), body_in_q])

    stack = e.get('tech_stack') or ''
    # tech_stack 은 자격요건이 아니다 (STACK_ZONE 주석 참조) → body 로 두고 교차검증만 담당
    body += '\n' + stack
    stack_zone = STACK_ZONE

    # must/nice 가 비어 있으면 본문에서 섹션을 긁어보고, 섹션 제목이 없으면 문장 단위로 판정한다
    prose_must, prose_nice = prose_split(body)
    if not (e.get('qualifications') or '').strip():
        m = re.search(MUST_HEAD, body)
        if m:
            seg = body[m.end(): m.end() + 2500]
            end = re.search(NICE_HEAD, seg)
            must += '\n' + (seg[:end.start()] if end else seg)
        else:
            must += '\n' + prose_must
    if not (e.get('preferred') or '').strip():
        m = re.search(NICE_HEAD_LINE, body)
        if m:
            nice += '\n' + body[m.end(): m.end() + 1800]
        else:
            nice += '\n' + prose_nice

    # jobkorea 는 요건 원문이 없다 → 제목·모집분야·스킬태그를 body 로 사용
    if site == 'jobkorea':
        body += '\n' + (e.get('field') or '') + '\n' + (e.get('industry') or '')

    return must, nice, body, stack_zone


def find_zone(tok, must, nice, body):
    """토큰이 등장하는 가장 강한 구역을 반환. 없으면 None."""
    for z, txt in (('must', must), ('nice', nice), ('body', body)):
        for p in tok['pats']:
            if re.search(p, txt):
                return z
    return None


# ==========================================================================
# (a) 기술스택 매칭 35%
# ==========================================================================
def score_skill(e):
    must, nice, body, stack_zone = split_zones(e)
    demand = 0.0
    covered = 0.0
    matched, missing = [], []
    for tok in P.LEXICON:
        z = find_zone(tok, must, nice, body)
        if not z:
            continue
        w = ZONE_W[z]
        demand += w
        uf = USER_FACTOR[tok['user']]
        if uf > 0:
            covered += w * uf
            matched.append({"skill": tok['key'], "zone": z, "user_level": tok['user'],
                            "src": tok['src']})
        else:
            missing.append({"skill": tok['key'], "zone": z})

    detail = {"demand_weight": round(demand, 2), "covered_weight": round(covered, 2),
              "matched": matched, "missing": missing}

    if demand <= 0:
        return 0.0, "none", detail, "JD 본문에 기술 요구 토큰이 하나도 없음 (요건 원문 부재 또는 비기술 직무)"

    pct = 100.0 * covered / demand

    # 희소 역량 가산 (필수/우대에 명시적으로 요구된 경우만)
    bonus = 0.0
    for rm in P.RARE_MATCH.get(e['path'], []):
        if rm.get('strength') == 'strong':
            bonus += 6.0
        elif rm.get('strength') == 'medium':
            bonus += 3.0
    bonus = min(bonus, 12.0)
    detail['rare_bonus'] = bonus
    pct = min(100.0, pct + bonus)

    if demand < 2.0:
        conf = "low"
        pct = min(pct, 65.0)
        note = "기술 요구 근거가 빈약(demand<2.0)하여 65% 로 상한 처리"
    else:
        conf = "high" if demand >= 4.0 else "medium"
        note = ""
    return round(pct, 1), conf, detail, note


# ==========================================================================
# (b) 직무 카테고리 25%
# ==========================================================================
# 제목(+모집분야) 기준 '우선순위 순서' 규칙 — 먼저 매치되는 규칙이 이긴다.
# 구 로직처럼 '최댓값'을 취하면 Data Analyst 공고가 본문의 LLM 언급만으로 90점이 되므로
# 제목에서 '어떤 자리인가'를 먼저 확정한다.
TITLE_RULES = [
    (0, "노이즈/직무무관",
     r"인테리어|[Ii]nterior [Dd]esign|생산\s*관리|CAD|기계\s*설계|현장관리|배합\s*사료|"
     r"제품\s*영업|거래처|HACCP|ERP 운영|쌍용건설",
     "제조·건설·CAD·생산관리·식품·인테리어 직무"),
    (25, "AI 아티스트/콘텐츠", r"AI ?Artist|[Cc]ontent [Cc]reator|아티스트",
     "엔지니어링 직무가 아님 (크리에이티브 직군)"),
    (48, "데이터 분석", r"Data ?Analyst|데이터\s*분석(가|사)?",
     "분석 직무 — 사용자의 Agent 엔지니어링 축과 다름 (단 'AI 활용 자동화' 요소는 기술점수에 반영됨)"),
    (58, "AI 서비스 기획/품질", r"기획|\bPO\b|[Pp]roduct [Oo]wner|품질 고도화|담당자 채용",
     "LLM/RAG 서비스 기획·품질 직무 — 엔지니어 좌석이 아니므로 상한 처리"),
    (100, "AI Agent 엔지니어",
     r"AI ?Agent|Agent ?(Engineer|엔지니어|개발|Platform|Infra|Infrastructure|Native|Systems?|OS)|"
     r"에이전트\s*(엔지니어|개발|플랫폼)|[Aa]gentic|AgentOS|Agent\b",
     "사용자 핵심 타깃 (AI 에이전트 2년 경력의 정중앙)"),
    (95, "FDE / Applied AI",
     r"Forward Deployed|\bFDE\b|Applied AI|프리세일즈|[Pp]re.?sales|[Tt]echnical [Pp]resales|"
     r"Solutions? Engineer|AX Principal|AX/DX",
     "사용자 FDE(고객 제안서·PT) ★★★ 와 직결"),
    (90, "LLM/NLP 엔지니어",
     r"\bLLM\b|생성형 AI|[Gg]enerative AI|\bNLP\b|자연어|언어\s*모델|프롬프트|\bRAG\b",
     "LLM/RAG 중심 엔지니어링"),
    (72, "AI 인프라/최적화", r"컴파일러|[Cc]ompiler|최적화|[Ii]nference|추론 엔진|GPU|MLOps|"
                      r"Benchmark|멀티모달/GPU",
     "serving/GPU/컴파일러 — 사용자 GPU 저수준 역량 미보유로 인접 영역"),
    (45, "Vision/멀티모달", r"[Vv]ision ?AI|컴퓨터\s*비전|비전\s*AI|결함\s*탐지|생체신호|멀티모달",
     "비전 중심 — 사용자 LLM/Agent 축과 다름"),
    (50, "보안 AI", r"보안\s*AI|[Ss]ecurity",
     "AI 인접하나 보안 도메인 전문성 요구"),
    (62, "AI Research", r"Research ?(Engineer|Scientist)|리서치|연구원|전문연구요원",
     "연구 중심 — 석사/논문 요구 경향"),
    (82, "AI Engineer (일반)",
     r"AI ?(Engineer|엔지니어)|인공지능|ML ?Engineer|머신러닝|AI/ML|AI 개발",
     "AI 엔지니어 일반 (LLM 특화 여부 불명)"),
    (None, "백엔드/플랫폼", r"[Bb]ack.?end|백엔드|서버 개발|API 개발|Platform Engineer|Web 개발|웹\s*개발|"
                      r"\.NET|\bC#\b|풀스택",
     "백엔드/웹 — AI 인접성 여부로 점수 분기"),
]

AI_ADJACENT = re.compile(r'\bLLM\b|\bAI\b|[Aa]gent|에이전트|생성형|[Gg]enerative|\bRAG\b|'
                         r'MCP|프롬프트|[Pp]rompt|머신러닝|딥러닝|인공지능')


def score_category(e, is_noise):
    if is_noise:
        return 0, "노이즈/직무무관", "노이즈 플래그 (업종·직무 무관)"
    head = ' '.join([e.get('title') or '', e.get('field') or ''])
    bodyhay = ' '.join([(e.get('responsibilities') or '')[:2000],
                        (e.get('qualifications') or '')[:1500],
                        (e.get('tech_stack') or '')[:600]])
    for sc, name, pat, why in TITLE_RULES:
        if not re.search(pat, head):
            continue
        if sc is None:   # 백엔드/플랫폼 — AI 인접성 분기
            if AI_ADJACENT.search(head) or len(AI_ADJACENT.findall(bodyhay)) >= 3:
                return 55, "AI 인접 백엔드", "백엔드 직무지만 AI/LLM/Agent 업무가 실제로 포함됨"
            return 25, "일반 백엔드/웹", "AI 무관 일반 개발 직무"
        return sc, name, why
    # 제목으로 특정 불가 → 본문 기준 보조 판정 (상한 70)
    for sc, name, pat, why in TITLE_RULES:
        if sc is None or sc == 0:
            continue
        if re.search(pat, bodyhay):
            return min(sc, 70), name + " (본문 추정)", why + " / 제목으로 특정 불가하여 본문 기준 추정, 70 상한"
    return 30, "분류 불가", "제목·본문에서 직무 카테고리를 특정할 수 없음 (중립값 30)"


# ==========================================================================
# (c) 경력 적합 20%  — AI 2년 / 전체 6년 이중 카드
# ==========================================================================
TOTAL, AI = P.USER_PROFILE['career_years_total'], P.USER_PROFILE['career_years_ai']


def parse_career(text):
    """(min, max, kind) 반환. kind in {range, min, newgrad, any, unknown}"""
    t = re.sub(r'[ \t\xa0]+', ' ', text or '')
    if not t.strip():
        return None, None, 'unknown'
    if re.search(r'경력\s*무관|경력무관|년수무관', t):
        return None, None, 'any'
    # rocketpunch 식 '신입, 주니어, 미들, 시니어' = 전 연차 오픈 → 신입 전용이 아니다
    if re.search(r'신입', t) and re.search(r'주니어|미들|시니어', t):
        return None, None, 'any_all_levels'
    m = re.search(r'경력\s*(\d+)\s*[-~]\s*(\d+)\s*년', t) or re.search(r'(\d+)\s*[-~]\s*(\d+)\s*년', t)
    if m:
        return int(m.group(1)), int(m.group(2)), 'range'
    m = re.search(r'(\d+)\s*년\s*(이상|↑|\+)', t) or re.search(r'(\d+)\s*\+\s*years', t) \
        or re.search(r'(\d+)\s*년\s*이상', t)
    if m:
        return int(m.group(1)), None, 'min'
    m = re.search(r'(\d+)\s*\+?\s*years', t, re.I)
    if m:
        return int(m.group(1)), None, 'min'
    if re.search(r'신입', t) and not re.search(r'경력', t):
        return 0, 0, 'newgrad'
    if re.search(r'신입\s*[·,/]\s*경력|경력\s*[·,/]\s*신입', t):
        return None, None, 'any'
    if re.search(r'^\s*신입', t):
        return 0, 0, 'newgrad'
    if re.search(r'시니어|[Ss]enior', t):
        return 5, None, 'min'
    if re.search(r'미들|주니어', t):
        return 2, None, 'min'
    if re.search(r'경력', t):
        return None, None, 'exp_unspecified'
    return None, None, 'unknown'


def score_career(e):
    cmin, cmax, kind = parse_career(e.get('career') or '')
    # 제목에 연차가 있으면 보강
    if kind in ('unknown', 'exp_unspecified'):
        t2min, t2max, k2 = parse_career(e.get('title') or '')
        if k2 in ('range', 'min'):
            cmin, cmax, kind = t2min, t2max, k2
    notes = []
    if kind == 'newgrad':
        return 30, "신입 전용 공고 — 6년 경력자의 연봉 중심 이직에 부적합", notes
    if kind == 'any':
        return 70, "경력무관 — 지원 가능하나 연차 프리미엄을 인정받기 어려움", notes
    if kind == 'any_all_levels':
        return 92, "주니어~시니어 전 연차 오픈 — 6년 경력으로 미들/시니어 트랙 지원 가능", notes
    if kind in ('unknown', 'exp_unspecified'):
        return 65, "JD에 연차 범위 명시 없음 (중립값 65, 추정치)", notes
    lo = cmin if cmin is not None else 0
    hi = cmax
    if hi is not None and lo <= AI <= hi:
        notes.append(f"AI 전담 {AI}년 카드도 요구 범위({lo}~{hi}년) 안에 들어감")
    if hi is None:
        if lo <= TOTAL:
            return 100, f"요구 {lo}년↑ ≤ 전체 경력 {TOTAL}년 → 만점", notes
        gap = lo - TOTAL
    elif lo <= TOTAL <= hi:
        return 100, f"요구 {lo}~{hi}년에 전체 경력 {TOTAL}년이 포함 → 만점", notes
    elif hi < TOTAL:
        sc = max(60, 100 - (TOTAL - hi) * 8)
        return sc, f"요구 상한 {hi}년 < 전체 {TOTAL}년 (경력 초과, 소폭 감점)", notes
    else:
        gap = lo - TOTAL
    table = {1: 78, 2: 65, 3: 50, 4: 42}
    sc = table.get(gap, 28)
    return sc, f"요구 하한 {lo}년 > 전체 {TOTAL}년 (부족 {gap}년)", notes


# ==========================================================================
# (d) 학력 통과 10%
# ==========================================================================
def score_education(e, gates):
    for g in gates:
        if g['type'] == 'education':
            return 0, "석사/박사 필수 — 사용자 학사로 통과 불가 (하드게이트)"
    txt = ' '.join([e.get('education') or '', e.get('qualifications') or '', e.get('preferred') or ''])
    if re.search(r'학력\s*무관|무관', e.get('education') or ''):
        return 100, "학력무관"
    if re.search(r'석[박]?사 우대|석박사 우대|석사 우대|[Mm]aster.{0,20}preferred|박사급? 우대', txt):
        return 92, "학사 요건 + 석박사는 우대 (통과 가능, 우대 경쟁에서만 불리)"
    if re.search(r'학사|대졸|대학교졸업|[Bb]achelor|초대졸|대학졸업', txt):
        return 100, "학사/대졸 이상 — 통과"
    if re.search(r'고졸', txt):
        return 100, "고졸 이상 — 통과"
    if not (e.get('education') or '').strip():
        return 85, "JD에 학력 요건 명시 없음 (추정 85 — 한국 AI 채용에서 학사면 대개 통과)"
    return 85, "학력 요건 해석 불가 (추정 85)"


# ==========================================================================
# (e) 전형 적합 10%
# ==========================================================================
PROC_HEAD = r'(전형\s*절차|채용\s*절차|진행\s*절차|채용\s*프로세스|지원\s*절차|' \
            r'[Ii]nterview [Pp]rocess|[Hh]iring [Pp]rocess|STEP\s*1)'


def process_text(e):
    out = [e.get('coding_test') or '']
    body = e.get('full_body') or ''
    for m in re.finditer(PROC_HEAD, body):
        out.append(body[m.start(): m.start() + 500])
    return '\n'.join(out)


CT_NEGATED = r'코딩\s*테스트\s*(정보\s*)?(없음|미명시|없습니다|무)|코테\s*없음|' \
             r'no coding (test|challenge)|코딩테스트는?\s*(진행하지|없)'


def score_process(e):
    t = process_text(e)
    notes = []
    # '코딩테스트 정보 없음 (…)' 처럼 부정형으로 등장하는 경우를 먼저 제거한다.
    # (구 로직은 이 문자열을 '코테 있음'으로 오판독할 위험이 있었다)
    t_pos = re.sub(CT_NEGATED, ' [CT_NONE] ', t)
    if re.search(r'코딩\s*테스트|코딩테스트|알고리즘\s*테스트|coding (test|challenge)|'
                 r'[Oo]nline [Aa]ssessment\b.*[Aa]lgorithm', t_pos):
        return 10, "코딩테스트 전형 명시 — 사용자 최대 기피 요건", notes
    t = t_pos
    ai_ok = re.search(r'AI를? 자유롭게|AI 활용|AI를 자유롭게 사용', t)
    if re.search(r'사전\s*과제|과제\s*전형|과제\s*테스트|기술\s*과제|라이브\s*과제|실전\s*과제|'
                 r'유료\s*과제|take.?home|practical task|[Ll]ive [Cc]oding|라이브 코딩', t):
        if ai_ok:
            notes.append("과제에서 AI 사용이 명시적으로 허용됨 → 사용자에게 오히려 유리")
            return 88, "과제형 전형이지만 'AI를 자유롭게 사용' 명시 — 사용자 강점 영역", notes
        return 58, "과제형 전형 (코테는 아니지만 시간 비용 발생)", notes
    if re.search(r'인성\s*검사|적성\s*검사|인적성', t):
        return 48, "인성/적성검사 포함 — 공채형 전형", notes
    if re.search(r'[Oo]nline [Aa]ssessment', t):
        return 52, "'online assessment' 명시 — 코테 여부 불확실", notes
    if re.search(r'서류(전형|심사).{0,40}(면접|인터뷰)|서류\s*[-=>→]+\s*.*면접|'
                 r'[Ss]creening.{0,30}[Ii]nterview|서류 전형 - 1차 인터뷰', t):
        return 100, "서류 → 면접 구조만 확인 (코테 없음)", notes
    if re.search(PROC_HEAD, t):
        return 85, "전형절차 언급은 있으나 코테/과제 흔적 없음", notes
    return 75, "전형 정보 없음 (추정 75 — 코테 미명시를 '없음'으로 단정하지 않고 할인 적용)", notes


# ==========================================================================
# 게이트 승수
# ==========================================================================
def gate_multiplier(e, gates, is_noise, dup):
    mult, why = 1.0, []
    if is_noise:
        mult *= 0.35
        why.append("노이즈(직무 무관) ×0.35")
    for g in gates:
        if g['type'] == 'education':
            mult *= 0.25
            why.append("석사/박사 필수 ×0.25")
        elif g['type'] == 'military_service':
            mult *= 0.5
            why.append("병역특례 전용 ×0.5")
        elif g['type'] == 'language':
            mult *= 0.6
            why.append("미보유 언어 필수 ×0.6")
        elif g['type'] == 'coding_test':
            mult *= 0.8
            why.append("코테 명시 ×0.8 (전형 점수와 별도 반영)")
    if e['path'] in P.EMPLOYMENT_WARNINGS:
        mult *= 0.75
        why.append("고용형태 경고 ×0.75")
    if dup:
        mult *= 1.0   # 중복은 점수를 깎지 않고 플래그로만 배제
    return round(mult, 4), why


# ==========================================================================
# 메인
# ==========================================================================
def main():
    corpus = json.load(open(os.path.join(HERE, '_corpus.json'), encoding='utf-8'))
    old = {}
    omd = json.load(open(os.path.join(ROOT, 'user_match_detailed.json'), encoding='utf-8'))
    for m in omd['all_matches']:
        old[m['site'] + '/' + m['file']] = m['match_pct']

    results = []
    for e in corpus:
        path = e['path']
        is_noise = path in P.NOISE
        dup = P.DUPLICATES.get(path)
        gates = P.HARD_GATES.get(path, [])

        sk, sk_conf, sk_detail, sk_note = score_skill(e)
        cat, cat_name, cat_why = score_category(e, is_noise)
        car, car_why, car_notes = score_career(e)
        edu, edu_why = score_education(e, gates)
        prc, prc_why, prc_notes = score_process(e)

        base = (WEIGHTS['skill'] * sk + WEIGHTS['category'] * cat + WEIGHTS['career'] * car
                + WEIGHTS['education'] * edu + WEIGHTS['process'] * prc)
        mult, mult_why = gate_multiplier(e, gates, is_noise, dup)
        final = round(base * mult, 1)

        rec = {
            "site": e['site'], "file": e['file'], "path": path, "job_id": e['job_id'],
            "url": e.get('url', ''),
            "company": e['company'] or "(복구 불가)",
            "title": e['title'] or "(복구 불가)",
            "career_req": e.get('career', ''),
            "education_req": e.get('education', ''),
            "salary_signal": e.get('salary') or (', '.join(e.get('salary_tags') or [])) or '',
            "match_pct": final,
            "match_pct_before_gate": round(base, 1),
            "old_match_pct": old.get(path),
            "delta": round(final - old[path], 1) if path in old else None,
            "breakdown": {
                "skill_stack": {"weight": WEIGHTS['skill'], "score": sk, "confidence": sk_conf,
                                "note": sk_note,
                                "matched_skills": [m['skill'] for m in sk_detail['matched']],
                                "missing_required": [m['skill'] for m in sk_detail['missing']
                                                     if m['zone'] == 'must'],
                                "demand_weight": sk_detail['demand_weight'],
                                "covered_weight": sk_detail['covered_weight'],
                                "rare_bonus": sk_detail.get('rare_bonus', 0)},
                "job_category": {"weight": WEIGHTS['category'], "score": cat,
                                 "category": cat_name, "note": cat_why},
                "career_fit": {"weight": WEIGHTS['career'], "score": car, "note": car_why,
                               "dual_card_notes": car_notes},
                "education_pass": {"weight": WEIGHTS['education'], "score": edu, "note": edu_why},
                "process_fit": {"weight": WEIGHTS['process'], "score": prc, "note": prc_why,
                                "notes": prc_notes},
            },
            "gate_multiplier": mult,
            "gate_multiplier_reasons": mult_why,
        }
        if is_noise:
            rec["_noise"] = True
            rec["_noise_reason"] = P.NOISE[path]
        if path in P.NOISE_CANDIDATE:
            rec["_noise_candidate"] = True
            rec["_noise_candidate_reason"] = P.NOISE_CANDIDATE[path]
        if dup:
            rec["_duplicate_of"] = dup[0]
            rec["_duplicate_reason"] = dup[1]
        if gates:
            rec["_hard_gate"] = gates
        if path in P.EMPLOYMENT_WARNINGS:
            rec["_employment_warning"] = P.EMPLOYMENT_WARNINGS[path]
        if path in P.RARE_MATCH:
            rec["_rare_match"] = P.RARE_MATCH[path]
        if e.get('_url_mismatch'):
            rec["_url_mismatch"] = True
            rec["_url_mismatch_note"] = (
                f"파일명 job_id={e['job_id']} 와 url 필드({e.get('url')}) 가 불일치. "
                "본문 기준으로 판정함")
        if e.get('_recovery'):
            rec["_recovery"] = e['_recovery']
        if e.get('_recovered_by'):
            rec["_recovered_by"] = e['_recovered_by']
        results.append(rec)

    results.sort(key=lambda r: -r['match_pct'])
    json.dump(results, open(os.path.join(HERE, '_scored.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('scored:', len(results))
    for r in results[:30]:
        fl = ''.join(['N' if r.get('_noise') else '', 'D' if r.get('_duplicate_of') else '',
                      'G' if r.get('_hard_gate') else '', 'E' if r.get('_employment_warning') else '',
                      'R' if r.get('_rare_match') else ''])
        print('%5.1f (old %5s, d%+6s) %-5s %-26s %-44s %s' % (
            r['match_pct'], r['old_match_pct'], r['delta'], fl.ljust(5),
            r['company'][:26], r['title'][:44], r['breakdown']['job_category']['category']))
    print('... bottom 12 ...')
    for r in results[-12:]:
        fl = ''.join(['N' if r.get('_noise') else '', 'D' if r.get('_duplicate_of') else '',
                      'G' if r.get('_hard_gate') else '', 'E' if r.get('_employment_warning') else ''])
        print('%5.1f (old %5s, d%+6s) %-5s %-26s %-44s' % (
            r['match_pct'], r['old_match_pct'], r['delta'], fl.ljust(5),
            r['company'][:26], r['title'][:44]))


if __name__ == '__main__':
    main()

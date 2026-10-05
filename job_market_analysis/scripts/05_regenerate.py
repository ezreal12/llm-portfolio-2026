# -*- coding: utf-8 -*-
"""
05_regenerate.py — 파생 인사이트 파일 전체 재생성.

생성/수정 대상
  user_match_v2.json              (신규)
  user_match_detailed.json        (_deprecated 블록 추가, 데이터는 보존)
  insights_raw_data.json          (76건/유효 59건 기준 재집계)
  portfolio_insights.json         (portfolio_match 실집계 + gap_analysis 임계값 재생성)
  gap_analysis.json               (corrected_total 추가, 원본 total 보존)
  company_recommendations.json    (job_file/job_id/matched_skills/qual_skills_top 채움)
  INTEGRATED_INSIGHTS.json        (tier_recommendations·company_size_insights 재산출)
  jd_backups/master_index.json    (복구 결과 + 플래그 반영)
"""
import json
import os
import re
import sys
import collections
from importlib import import_module

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
P = import_module('02_profile')
CS = import_module('04_company_size')
SC = import_module('03_score')

TODAY = "2026-10-05"   # 재산출일 (2026-10-05: tech_stack 구역·우대 fallback·서술형 판정·서빙 렉시콘 교정)
FIRST_CORRECTION = "2026-10-03"   # 폐기 선언·노이즈 제외·JD 복구 등 최초 교정 사건의 날짜 (재산출해도 바뀌지 않음)


BASELINE = os.path.join(HERE, '_baseline')   # 베이스라인 커밋 원본 스냅샷 (재실행 멱등성 보장)


def jload(p):
    return json.load(open(p, encoding='utf-8'))


def baseline(name):
    """교정 전 원본을 읽는다. 스크립트를 두 번 돌려도 같은 결과가 나오게 한다."""
    return jload(os.path.join(BASELINE, name))


def jdump(obj, p):
    json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.load(open(p, encoding='utf-8'))   # 유효성 즉시 검증
    print('  wrote + validated:', os.path.relpath(p, ROOT))


CORPUS = jload(os.path.join(HERE, '_corpus.json'))
SCORED = jload(os.path.join(HERE, '_scored.json'))
BY_PATH_C = {e['path']: e for e in CORPUS}
BY_PATH_S = {r['path']: r for r in SCORED}

VALID = [r for r in SCORED if not r.get('_duplicate_of') and not r.get('_noise')]
VALID_PATHS = set(r['path'] for r in VALID)
UNIQUE_NON_NOISE = [r for r in SCORED if not r.get('_duplicate_of')]   # 노이즈 포함 65건

assert len(SCORED) == 76, len(SCORED)
DUP_N = sum(1 for r in SCORED if r.get('_duplicate_of'))
NOISE_N = sum(1 for r in SCORED if r.get('_noise'))
print('total=%d, duplicates=%d, noise=%d, valid_unique=%d' % (len(SCORED), DUP_N, NOISE_N, len(VALID)))


# ==========================================================================
# 구역별 토큰 집계 (direct = 자격요건/필수, indirect = 우대사항)
# ==========================================================================
def token_zones(e):
    must, nice, body, _ = SC.split_zones(e)
    out = {}
    for tok in P.LEXICON:
        z = SC.find_zone(tok, must, nice, body)
        if z:
            out[tok['key']] = z
    return out


ZONES = {r['path']: token_zones(BY_PATH_C[r['path']]) for r in SCORED}


def count_token(key, paths):
    d = i = b = 0
    for p in paths:
        z = ZONES[p].get(key)
        if z == 'must':
            d += 1
        elif z == 'nice':
            i += 1
        elif z == 'body':
            b += 1
    return d, i, b


# ==========================================================================
# 1) user_match_v2.json
# ==========================================================================
def gen_user_match_v2():
    dist = {"excellent_80_plus": 0, "strong_65_80": 0, "moderate_50_65": 0,
            "weak_35_50": 0, "reject_below_35": 0}
    for r in VALID:
        p = r['match_pct']
        if p >= 80:
            dist["excellent_80_plus"] += 1
        elif p >= 65:
            dist["strong_65_80"] += 1
        elif p >= 50:
            dist["moderate_50_65"] += 1
        elif p >= 35:
            dist["weak_35_50"] += 1
        else:
            dist["reject_below_35"] += 1

    obj = {
        "_schema": "user_match_v2",
        "generated_at": TODAY,
        "replaces": "user_match_detailed.json",
        "metadata": {
            "user_profile": P.USER_PROFILE,
            "formula": "match_pct = (0.35*기술스택매칭 + 0.25*직무카테고리 + 0.20*경력적합 "
                       "+ 0.10*학력통과 + 0.10*전형적합) * gate_multiplier",
            "weights": SC.WEIGHTS,
            "weight_rationale": {
                "기술스택매칭 0.35": "사용자의 실제 경쟁력은 전부 기술·포트폴리오에 있다. 구 공식은 이 항목이 "
                                "0% 였고 그 결과 형식요건만 통과한 일반 공채가 최상위를 점령했다. "
                                "단일 최대 가중치를 부여한다.",
                "직무카테고리 0.25": "AI Agent / FDE 라는 좌석의 종류가 연봉·커리어 궤적을 결정한다. "
                                "제조·CAD 공고가 52% 를 받던 구 로직의 핵심 결함을 여기서 차단한다.",
                "경력적합 0.20": "AI 2년 / 전체 6년 이중 카드로 판정. 구 로직은 career_years=2 로 "
                             "오설정되어 '3년↑/5년↑' 공고가 전부 0점이었다.",
                "학력통과 0.10": "학사 통과 여부는 사실상 이진 통과/탈락 신호이므로 변별력 기여가 낮다. "
                             "석사 필수는 가중치가 아니라 gate_multiplier 로 처리한다. "
                             "(구 공식은 30% 를 배정해 '학력무관' 공고를 과대평가했다)",
                "전형적합 0.10": "코테 회피는 강한 제약이지만 JD에 명시된 경우가 소수(3건)다. "
                             "구 공식은 25% 를 배정하고 전원 90점(상수)을 넣어 변별력이 정확히 0이었다.",
            },
            "gate_multiplier_policy": {
                "석사/박사 필수": 0.25, "병역특례 전용": 0.5, "미보유 언어 필수": 0.6,
                "코딩테스트 명시": 0.8, "고용형태 경고(계약직·신입·저연봉 등)": 0.75,
                "노이즈(직무 무관)": 0.35,
            },
            "skill_zone_weights": SC.ZONE_W,
            "skill_user_factors": {"★★★": 1.0, "★★": 0.85, "★": 0.55, "미보유": 0.0},
            "tech_stack_policy": (
                "tech_stack 필드는 사이트를 불문하고 자격요건이 아니다. LinkedIn 은 자동 추출값"
                "(예: WeWork India 인테리어 디자인 공고에 'GPT, Go, R'), incruit 은 수집 스크립트의 "
                "키워드 스캔값, 그 외 사이트는 기업이 고른 '사용 기술' 태그다. 2026-10-03 판은 "
                "LinkedIn 만 body 로 강등하고 나머지는 자격요건(must)에 합산해, 원문상 '우대사항'인 "
                "CUDA/TensorRT/vLLM(에너자이·다겸·복스에이아이)이 자격요건 3건으로 집계됐다. "
                "2026-10-05 부터 전 사이트 tech_stack 을 body 구역(가중 0.30)으로 두고 "
                "자격/우대 판정은 원문 섹션으로만 한다."),
            "no_floor": "하한을 두지 않는다. 실제 최저점은 %.1f%% (누리미디어), 최고점은 %.1f%% (KRAFTON)." % (
                min(r['match_pct'] for r in SCORED), max(r['match_pct'] for r in SCORED)),
            "counts": {"total_files": len(SCORED), "duplicates": DUP_N, "noise": NOISE_N,
                       "valid_unique_jds": len(VALID)},
        },
        "distribution_valid_unique": dist,
        "top20_valid_unique": [
            {"rank": i + 1, "company": r['company'], "title": r['title'], "path": r['path'],
             "match_pct": r['match_pct'], "old_match_pct": r['old_match_pct'],
             "delta": r['delta'], "salary_signal": r['salary_signal']}
            for i, r in enumerate(sorted(VALID, key=lambda x: -x['match_pct'])[:20])],
        "all_matches": SCORED,
    }
    jdump(obj, os.path.join(ROOT, 'user_match_v2.json'))
    return obj


# ==========================================================================
# 2) user_match_detailed.json -> _deprecated 블록
# ==========================================================================
def deprecate_old():
    p = os.path.join(ROOT, 'user_match_detailed.json')
    old = baseline('user_match_detailed.json')
    new = {
        "_deprecated": {
            "deprecated_at": FIRST_CORRECTION,
            "superseded_by": "user_match_v2.json",
            "status": "DO_NOT_USE — 수치는 보존하되 의사결정에 사용하지 말 것",
            "reason_summary": "매칭 점수 산출 공식에 치명적 결함 5개가 확인됨",
            "defects": [
                {"id": 1, "defect": "기술·포트폴리오 가중치가 0%",
                 "detail": "공식 = 0.30*학력 + 0.25*코딩테스트 + 0.25*경력 + 0.20*직무카테고리. "
                           "사용자의 실제 역량(LangChain/LangGraph/MCP/AIRGAP/파인튜닝 등)이 "
                           "점수에 1%도 반영되지 않았다."},
                {"id": 2, "defect": "코딩테스트 25%가 전원 90점 = 상수 → 변별력 0",
                 "detail": "all_matches 76건 전원의 breakdown.coding_test 가 "
                           "'코테 없음 (JD 미명시) (90%)'. 실제로는 (주)에너자이 3건의 본문에 "
                           "'전형절차 : 서류 심사 -> 코딩테스트 -> 1차 면접(Tech)' 이 명시되어 있고, "
                           "imweb 은 'AI를 자유롭게 사용할 수 있는 과제 테스트', 더블유매치그룹은 "
                           "'3일 유료 과제 + 2시간 라이브 과제' 로 전형 정보가 존재했다."},
                {"id": 3, "defect": "user_profile.career_years = 2 로 오설정",
                 "detail": "실제 경력은 풀스택 4년 + AI 에이전트 2년 = 총 6년. 2년으로 설정된 탓에 "
                           "'3년 이상/5년 이상' 공고가 전부 경력 점수 0점 처리됐다. "
                           "(해당 값은 INTEGRATED_INSIGHTS.json 의 metadata.user_profile 에 있었고 "
                           "이 파일 자체의 metadata 는 null 이었다 — 메타데이터 부재도 결함)"},
                {"id": 4, "defect": "사실상 하한이 44.5% → 아무것도 탈락하지 않음",
                 "detail": "WeWork India 'Senior Lead, Interior Design' 이 52.0%, "
                           "그린테크 'CAD 설계 및 현장관리자' 가 70.0%, "
                           "(주)동일캔바스엔지니어링 신입/경력 수시채용이 87.5% 였다."},
                {"id": 5, "defect": "'학력·코테 형식요건만 통과한 일반 공채'가 최상위 점령",
                 "detail": "1위 NHN 96.5%, 공동 2위권에 (주)팜스코 공개채용 87.5%, "
                           "(주)동일캔바스엔지니어링 87.5%, ㈜비아이매트릭스 신입채용 87.5%, "
                           "다겸(주) 병역특례 87.5%, ㈜네오플 계약직 87.5% 가 올라 있었다. "
                           "반대로 최적합 공고(현대카드 AI Engineer, 원티드 AI Agent 11건)는 "
                           "파서 결함으로 52% 최하위권에 묻혀 있었다."},
                {"id": 6, "defect": "파서 결함으로 23건의 title/company 가 공백",
                 "detail": "원티드 13건은 {ok, tab_id, value} 구조의 value(JSON 문자열)를 "
                           "json.loads 하지 않아 전부 공백 처리됐고, 잡코리아 12건은 "
                           "title/company 추출이 실패했다. company_recommendations.json 에서 "
                           "이 공고들이 '(회사명 미상)' 단일 기업 29건으로 뭉쳐져 평균 8.4점 tier3 로 "
                           "깎였고, 그 안에 데이터셋 최고점 15점 공고가 묻혔다."},
            ],
            "preserved_as_is": "generated_at / total_analyzed / distribution / top_perfect_matches / "
                               "all_matches 는 교정 전 비교용으로 원본 그대로 보존했다.",
        }
    }
    new.update(old)
    jdump(new, p)


# ==========================================================================
# 3) insights_raw_data.json
# ==========================================================================
STOPWORDS = set("""
경험 이상 있으신 있는 또는 그리고 하는 대한 위한 관련 통해 있습니다 합니다 수행 가능 분을 분 것 등
저희 우리 함께 다양한 다양 필요 능력 역량 역할 업무 담당 담당자 사용 활용 이해 기반 중심 과정 내용
경력 학력 지원 모집 채용 전형 우대 자격 요건 사항 조건 기타 이력서 포트폴리오 제출 문의 기간 방법
개발 설계 구축 운영 관리 분석 개선 최적화 테스트 배포 작성 도출 진행 추진 협업 커뮤니케이션 소통
You Your We Our The and or for with that this have has are will be to of in on as is an a if you
your we our who what able experience years work working team teams role roles job skills skill
있으면 있으며 있고 하고 하며 되는 되어 되었 됩니다 입니다 보유 보유자 소지 소지자 해당 해당자
년 이내 이하 명 개 차 시 및 등의 등을 각 더 매우 잘 좀 즉 안 못 수준 정도 문제 문제를 결과 성과
직접 실무 서비스 시스템 기술 데이터 프로젝트 플랫폼 제품 고객 회사 기업 조직 팀 환경 구조 전략
""".split())


PARTICLE = re.compile(r'(을|를|이|가|은|는|의|에|로|으로|와|과|도|만|에서|에게|부터|까지|라|며)$')
ENDING = re.compile(r'(하는|있는|되는|하신|있으신|했던|한|된|할|될|함|됨)$')
EXTRA_STOP = set("""근무지 서울 경기 전공 우리는 여러분 지원자 합격 입사 연봉 처우 복지 급여 채용절차
면접 서류 지원서 이메일 담당 인재 분이면 사람 아래 다음 각종 필수 핵심 주요 상세 참고 기준 방식
이런 저런 그런 모든 어떤 무엇 누구 언제 어디 매우 가장 정말 조금 많이 함께 서로 직군 직무 포지션""".split())


def tokenize_qual(txt):
    toks = re.findall(r'[A-Za-z][A-Za-z0-9+#./_-]{1,}|[가-힣]{2,}', txt or '')
    out = []
    for t in toks:
        tl = t.strip('.-_/')
        if not tl or len(tl) < 2:
            continue
        if re.fullmatch(r'[가-힣]+', tl):
            # 조사/어미를 떼고 어간만 남긴다 (구 파일의 '경험이 69 / 있으신 31' 류 토큰 제거)
            for rx in (ENDING, PARTICLE):
                if len(tl) >= 3:
                    tl2 = rx.sub('', tl)
                    if len(tl2) >= 2:
                        tl = tl2
            if len(tl) < 2:
                continue
        if tl in STOPWORDS or tl.lower() in STOPWORDS or tl in EXTRA_STOP:
            continue
        out.append(tl)
    return out


def gen_insights_raw():
    # --- top_skills_demanded: 유효 유니크 59건 기준 '공고 수' ---
    skills = {}
    for tok in P.LEXICON:
        d, i, b = count_token(tok['key'], VALID_PATHS)
        total = d + i + b
        if total:
            skills[tok['key']] = {"jd_count": total, "direct_required": d, "preferred_only": i,
                                  "body_mention_only": b, "user_level": tok['user'],
                                  "user_level_label": {3: "★★★", 2: "★★", 1: "★", 0: "미보유"}[tok['user']],
                                  "user_level_source": tok['src']}
    skills = dict(sorted(skills.items(), key=lambda kv: (-kv[1]['jd_count'], kv[0])))

    # --- 카테고리 분포 ---
    cat = collections.Counter(r['breakdown']['job_category']['category'] for r in VALID)

    # --- 회사 규모 ---
    sizes = collections.Counter()
    for r in VALID:
        sizes[CS.resolve(BY_PATH_C[r['path']])['bucket']] += 1

    # --- 하드 제약 재산출 ---
    ct_yes, ct_task, ct_none, ct_unknown = [], [], [], []
    for r in VALID:
        s = r['breakdown']['process_fit']['score']
        if s <= 10:
            ct_yes.append(r['company'])
        elif s in (58, 88, 52):
            ct_task.append(r['company'])
        elif s >= 100:
            ct_none.append(r['company'])
        else:
            ct_unknown.append(r['company'])
    edu = collections.Counter()
    for r in VALID:
        n = r['breakdown']['education_pass']['score']
        edu['석사/박사_필수_탈락' if n == 0 else ('학사OK_석박사우대' if n == 92 else
                                            ('학력요건_불명_추정' if n == 85 else '학사OK'))] += 1
    car = collections.Counter()
    for r in VALID:
        n = r['breakdown']['career_fit']['score']
        car['6년_정확매치_100' if n == 100 else ('전연차오픈_92' if n == 92 else
            ('경력초과_감점' if 60 <= n < 92 and '상한' in r['breakdown']['career_fit']['note'] else
             ('경력무관_70' if n == 70 else ('연차부족_감점' if n < 70 and n != 30 else
                                         ('신입전용_30' if n == 30 else '연차미명시_65')))))] += 1

    obj = {
        "_regenerated": TODAY,
        "_regeneration_reason": (
            "구 파일은 total_jds_analyzed=64 였다. 다른 파일은 전부 76 이며, 차이 12 는 "
            "잡코리아 12건이 추가되기 전 시점에 생성된 데이터임을 뜻한다(76-12=64). "
            "그 결과 tech_stack_insights 가 64건 기준이었고 Agent/RAG/MCP 수요가 과소 집계됐다. "
            "또한 hard_constraint_analysis.코테_명시 가 0 이었으나 실제로는 (주)에너자이 3건에 "
            "코딩테스트가 명시되어 있다."),
        "_previous_values": {"total_jds_analyzed": 64, "hard_constraint_analysis.코테_명시": 0,
                             "hard_constraint_analysis.코테_명시_없음": 64},
        "generated_at": TODAY,
        "total_files": len(SCORED),
        "duplicates_excluded": DUP_N,
        "noise_excluded": NOISE_N,
        "total_jds_analyzed": len(VALID),
        "_counting_basis": "모든 집계는 '유효 유니크 %d건'(중복 11건·노이즈 6건 제외) 기준 공고 수다. "
                           "구 파일처럼 키워드 목록 길이를 세지 않는다." % len(VALID),
        "top_skills_demanded": skills,
        "category_distribution": dict(cat.most_common()),
        "company_size_distribution": dict(sizes.most_common()),
        "hard_constraint_analysis": {
            "코테_명시": {"count": len(ct_yes), "companies": sorted(set(ct_yes)),
                       "evidence": "본문 '전형절차 : 서류 심사 -> 코딩테스트 -> 1차 면접(Tech) -> "
                                   "2차 면접(Culture-Fit)' (JD 확인)"},
            "과제형_전형": {"count": len(ct_task), "companies": sorted(set(ct_task))},
            "서류_면접만_확인": {"count": len(ct_none), "companies": sorted(set(ct_none))},
            "전형정보_없음": {"count": len(ct_unknown)},
            "학력": dict(edu.most_common()),
            "경력": dict(car.most_common()),
        },
        "user_skill_match": {
            k: {"jd_count": v['jd_count'], "direct_required": v['direct_required'],
                "preferred_only": v['preferred_only'], "competitive": v['user_level_label'],
                "level_source": v['user_level_source']}
            for k, v in skills.items() if v['user_level'] > 0},
        "top_companies_by_count": [
            {"company": c, "jd_count": n} for c, n in
            collections.Counter(r['company'] for r in VALID).most_common(25)],
    }
    jdump(obj, os.path.join(ROOT, 'insights_raw_data.json'))
    return obj


# ==========================================================================
# 4) portfolio_insights.json
# ==========================================================================
PORTFOLIO_CATS = {
    "Agent": ["Agent (일반)", "Multi-Agent"],
    "RAG": ["RAG"],
    "Fine-tuning": ["LLM Fine-tuning"],
    "LangChain/LangGraph": ["LangChain", "LangGraph"],
    "MCP": ["MCP"],
    "Prompt Engineering": ["Prompt Engineering"],
    "Evaluation": ["LLM 평가/Evaluation"],
    "Production Deploy": ["CI/CD", "Docker", "Kubernetes", "Cloud (AWS/GCP/Azure)"],
    "OpenAI API": ["OpenAI API"],
    "Claude/Anthropic": ["Claude API"],
    "Multimodal": ["Multimodal", "Stable Diffusion/이미지생성"],
    "Vector DB": ["Vector DB"],
    "Agent Orchestration": ["Agent Orchestration"],
    "Local LLM Hosting (AIRGAP)": ["AIRGAP/On-prem Local LLM"],
    "CI/CD": ["CI/CD"],
    "GPU Optimization": ["GPU 최적화 (CUDA/Triton/TensorRT)"],
    "LLM Serving/Inference": ["LLM 서빙/추론 최적화"],   # 2026-10-05 신설
    "GPU Infra Ops": ["GPU 인프라 운영"],                 # 2026-10-05 신설
    "Quantization": ["Quantization/경량화"],
    "Streaming": ["WebRTC/VoIP/실시간"],
    "Observability": ["Observability"],
    "Agent Harness": ["Agent Harness"],
    "FDE/고객대면": ["FDE/고객대면·제안"],
    "업무 자동화": ["업무 자동화/반자동화"],
}
USER_HAS = {}
for cat, keys in PORTFOLIO_CATS.items():
    lv = max(P.LEX_BY_KEY[k]['user'] for k in keys)
    USER_HAS[cat] = lv


def label_for(direct, indirect, user_lv):
    """임계값 기반 일관 라벨. direct(자격요건) 기준으로 수요 강도를 정하고,
    사용자 보유 수준으로 액션을 정한다."""
    if direct >= 8:
        demand, dicon = "핵심 수요", "🔴"
    elif direct >= 4:
        demand, dicon = "주요 수요", "🟠"
    elif direct >= 2:
        demand, dicon = "보통 수요", "🟡"
    elif direct == 1:
        demand, dicon = "희소 수요", "⚪"
    elif indirect >= 1:
        demand, dicon = "우대 전용 수요", "◻"
    else:
        demand, dicon = "수요 없음", "✗"
    if user_lv == 3:
        action = "보유 ★★★ — 이력서 전면 배치"
    elif user_lv == 2:
        action = "보유 ★★ — 구체 사례로 보강"
    elif user_lv == 1:
        action = "보유 ★ — 과장 금지, 보조 근거로만"
    else:
        action = "미보유 — 보완 필요 또는 해당 공고 회피"
    return dicon, demand, action


def gen_portfolio():
    pm, gaps = {}, []
    for cat, keys in PORTFOLIO_CATS.items():
        d = i = b = 0
        dp, ip = [], []
        for p in VALID_PATHS:
            z = None
            for k in keys:
                zz = ZONES[p].get(k)
                if zz == 'must':
                    z = 'must'
                    break
                if zz == 'nice' and z != 'must':
                    z = 'nice'
                elif zz == 'body' and z is None:
                    z = 'body'
            if z == 'must':
                d += 1
                dp.append(BY_PATH_S[p]['company'])
            elif z == 'nice':
                i += 1
                ip.append(BY_PATH_S[p]['company'])
            elif z == 'body':
                b += 1
        lv = USER_HAS[cat]
        pm[cat] = {
            "direct_required_jds": d, "preferred_only_jds": i, "body_mention_only_jds": b,
            "total_jds": d + i + b,
            "user_level": {3: "★★★", 2: "★★", 1: "★", 0: "미보유"}[lv],
            "lexicon_keys": keys,
            "direct_companies": sorted(set(dp)), "preferred_companies": sorted(set(ip)),
        }
        icon, demand, action = label_for(d, i, lv)
        gaps.append({
            "category": cat, "icon": icon, "demand_level": demand,
            "direct_required_jds": d, "preferred_only_jds": i, "body_mention_only_jds": b,
            "total_jds": d + i + b, "user_level": pm[cat]['user_level'],
            "action": action,
            "line": "%s %s: %s — 자격요건 %d건 / 우대 %d건 / 본문언급만 %d건 (총 %d건, 유효 %d건 중) — %s" % (
                icon, cat, demand, d, i, b, d + i + b, len(VALID), action),
        })
    gaps.sort(key=lambda g: (-g['direct_required_jds'], -g['preferred_only_jds'], g['category']))

    obj = {
        "_regenerated": TODAY,
        "_regeneration_reason": (
            "구 portfolio_insights.json 의 portfolio_match[*].count 는 '수요 공고 수'가 아니라 "
            "keywords 리스트의 길이였다 (19개 항목 전부 count == len(keywords) 로 일치 확인). "
            "그래서 gap_analysis 12줄에 동일 건수·반대 라벨이 섞였다 — "
            "'⚠️ MCP: 수요 있지만 약함(2회)' vs '🔴 Quantization: 매우 수요(2회)', "
            "'✅ Fine-tuning: 매우 수요 높음(3회)' vs '🟡 Observability: 있음(4회)'. "
            "특히 GPU Optimization 은 '매우 수요 5회, 보완 필요'로 적혀 있었으나 그 5는 "
            "keywords ['gpu','cuda','triton','vllm','tensorrt'] 의 개수였고, "
            "gap_analysis.json 의 같은 항목 direct_count 는 0 이었다. "
            "이번 재생성은 실제 공고 수를 세고 direct(자격요건)/indirect(우대)를 분리한다."),
        "_previous_contradictions": [
            "MCP count=2 는 keywords 2개(mcp, model context protocol)의 개수였음",
            "GPU Optimization count=5 는 keywords 5개의 개수였음 (gap_analysis.json direct_count=0)",
            "Production Deploy count=6 은 keywords 6개의 개수였음",
        ],
        "_labeling_thresholds": {
            "🔴 핵심 수요": "자격요건(direct) 8건 이상",
            "🟠 주요 수요": "자격요건 4~7건",
            "🟡 보통 수요": "자격요건 2~3건",
            "⚪ 희소 수요": "자격요건 1건",
            "◻ 우대 전용 수요": "자격요건 0건 + 우대 1건 이상",
            "✗ 수요 없음": "자격요건 0건 + 우대 0건",
        },
        "_counting_basis": "유효 유니크 %d건 기준. 공고 1건은 최대 1회만 계수하며 "
                           "must > nice > body 우선순위로 단일 구역에 귀속시킨다." % len(VALID),
        "generated_at": TODAY,
        "portfolio_match": pm,
        "gap_analysis": [g['line'] for g in gaps],
        "gap_analysis_structured": gaps,
        "user_portfolio_categories": {
            "매우 강함 (★★★)": ["LangChain", "LangGraph", "Multi-Agent", "MCP (Figma 플러그인 연동 자체 개발)",
                           "LLM 파인튜닝 (LLaMA·Stable Diffusion)", "AIRGAP 오프라인 로컬 LLM 호스팅",
                           "FastAPI", "자체 하네스 구축/배포", "반복업무 스킬 개발 반자동화",
                           "FDE (고객 제안서·PT)"],
            "강함 (★★)": ["OpenAI API", "Claude API", "Agent 오케스트레이션", "RAG", "PyTorch",
                       "TypeScript 풀스택"],
            "보통 (★)": ["Vector DB", "Docker", "PostgreSQL", "K8s"],
            "부재 (✗)": ["Rust", "Go", "Kotlin/Java/Spring", "C#/.NET", "GPU 저수준 최적화(CUDA/Triton/TensorRT)",
                      "Quantization/모델 경량화", "Ray/Spark/Kafka", "Computer Vision", "영어 네이티브급"],
            "_source": "user_given (부재 항목만 JD 수요 대비 미보유로 산출)",
        },
    }
    jdump(obj, os.path.join(ROOT, 'portfolio_insights.json'))
    return obj


# ==========================================================================
# 5) gap_analysis.json — 노이즈 제외 corrected_total
# ==========================================================================
NOISE_COMPANIES = {"WeWork India", "그린테크", "(주)유인시스", "(주)동일캔바스엔지니어링",
                   "㈜뉴프린텍", "(주)팜스코", "팜스코", "한국쓰리엠(주)"}


def gen_gap():
    p = os.path.join(ROOT, 'gap_analysis.json')
    g = baseline('gap_analysis.json')
    for item in g['gap_ranking']:
        removed = []
        kept_d = item['direct_count']
        kept_i = item['indirect_count']
        for ex in item.get('jd_examples', []):
            comp = (ex.get('company') or '').strip()
            if comp in NOISE_COMPANIES or comp == '':
                removed.append({"company": comp or "(회사명 공백 — 역추적 불가)",
                                "title": ex.get('title') or "(제목 공백)",
                                "site": ex.get('site'), "type": ex.get('type'),
                                "reason": ("노이즈 공고 (업종·직무 무관)" if comp in NOISE_COMPANIES
                                           else "company/title 이 공백이라 근거 JD 를 특정할 수 없음")})
                if 'direct' in (ex.get('type') or ''):
                    kept_d -= 1
                else:
                    kept_i -= 1
        item['corrected_direct_count'] = max(0, kept_d)
        item['corrected_indirect_count'] = max(0, kept_i)
        item['corrected_total'] = max(0, kept_d) + max(0, kept_i)
        item['_excluded_from_corrected'] = removed
        item['_note'] = ("원본 total/direct_count/indirect_count 는 보존했다. "
                         "corrected_* 는 노이즈 공고와 역추적 불가 레코드를 제외한 값이다.")
    g['_corrected_at'] = FIRST_CORRECTION
    g['_correction_reason'] = (
        "근거 JD 에 노이즈 공고가 섞여 있었다. 원본 확인 결과: "
        "리더십/멘토링 7건 중 1건이 WeWork India 'Senior Lead, Interior Design'(인테리어 설계), "
        "비즈니스 임팩트 2건 중 1건이 company/title 이 공백인 레코드(역추적 불가), "
        "영문 커뮤니케이션 4건 중 1건이 한국쓰리엠(주) 화학·소비재 제조 전직군 공채. "
        "원본 집계(total)는 보존하고 corrected_total 을 추가했다.")
    g['_noise_companies_excluded'] = sorted(NOISE_COMPANIES)
    g['_known_limitation'] = (
        "비즈니스 임팩트 항목의 2건 중 1건은 원본 gap_analysis.json 에 company='' / title='' 로 "
        "기록되어 있어 어느 JD 인지 역추적이 불가능하다. 노이즈 여부를 확정할 수 없으므로 "
        "corrected 에서 제외 처리했다(보수적 처리).")
    g['summary']['corrected_total_gaps_found'] = sum(
        1 for it in g['gap_ranking'] if it['corrected_total'] > 0)
    g['summary']['corrected_top_gap'] = max(g['gap_ranking'], key=lambda x: x['corrected_total'])['category']
    g['summary']['corrected_top_gap_count'] = max(it['corrected_total'] for it in g['gap_ranking'])
    jdump(g, p)
    return g


# ==========================================================================
# 6) company_recommendations.json
# ==========================================================================
def tier_of(r):
    if r.get('_duplicate_of'):
        return 'tier_excluded_duplicate'
    if r.get('_noise'):
        return 'tier_excluded_noise'
    if any(x['type'] in ('education', 'military_service') for x in r.get('_hard_gate', [])):
        return 'tier_excluded_hard_gate'
    p = r['match_pct']
    if p >= 80:
        return 'tier1_strongly_recommended'
    if p >= 65:
        return 'tier2_recommended'
    if p >= 50:
        return 'tier3_consider'
    return 'tier4_not_recommended'


def job_rec(r):
    d = {
        "job_title": r['title'], "site": r['site'], "job_file": r['path'], "job_id": r['job_id'],
        "url": r['url'], "match_pct": r['match_pct'], "old_match_pct": r['old_match_pct'],
        "career": r['career_req'], "education": r['education_req'],
        "salary_signal": r['salary_signal'],
        "matched_skills": r['breakdown']['skill_stack']['matched_skills'],
        "missing_required_skills": r['breakdown']['skill_stack']['missing_required'],
        "job_category": r['breakdown']['job_category']['category'],
        "reasons": [],
    }
    b = r['breakdown']
    d['reasons'].append("기술 매칭 %.0f%% (%s 신뢰도, 자격요건 미보유 %d개)" % (
        b['skill_stack']['score'], b['skill_stack']['confidence'],
        len(b['skill_stack']['missing_required'])))
    d['reasons'].append("직무 %s (%d점)" % (b['job_category']['category'], b['job_category']['score']))
    d['reasons'].append("경력: " + b['career_fit']['note'])
    d['reasons'].append("학력: " + b['education_pass']['note'])
    d['reasons'].append("전형: " + b['process_fit']['note'])
    for k in ('_noise', '_duplicate_of', '_hard_gate', '_employment_warning', '_rare_match',
              '_url_mismatch', '_recovery'):
        if k in r:
            d[k] = r[k]
    return d


def gen_company_recs():
    # 기업별 집계 (중복 레코드는 대표 공고로 흡수, 노이즈는 유지하되 tier 분리)
    # 중복 레코드만 제외하고 1회씩 집계 (노이즈는 tier_excluded_noise 로 분리되지만 레코드는 유지)
    bycomp = collections.defaultdict(list)
    for r in SCORED:
        if r.get('_duplicate_of'):
            continue
        bycomp[r['company']].append(r)

    comps = []
    for comp, rs in bycomp.items():
        rs.sort(key=lambda x: -x['match_pct'])
        comps.append({
            "company": comp,
            "job_count": len(rs),
            "max_match_pct": rs[0]['match_pct'],
            "avg_match_pct": round(sum(x['match_pct'] for x in rs) / len(rs), 1),
            "best_job_file": rs[0]['path'],
            "company_size": CS.resolve(BY_PATH_C[rs[0]['path']]),
            "jobs": [job_rec(x) for x in rs],
        })
    comps.sort(key=lambda c: (-c['max_match_pct'], -c['avg_match_pct']))

    tiers = collections.OrderedDict((k, []) for k in [
        'tier1_strongly_recommended', 'tier2_recommended', 'tier3_consider',
        'tier4_not_recommended', 'tier_excluded_hard_gate', 'tier_excluded_noise',
        'tier_excluded_duplicate'])
    for c in comps:
        best = max(c['jobs'], key=lambda j: j['match_pct'])
        rbest = BY_PATH_S[best['job_file']]
        tiers[tier_of(rbest)].append(c)

    # qual_skills_top: 한국어/영어 불용어 제거 후 재생성
    cnt = collections.Counter()
    for r in VALID:
        e = BY_PATH_C[r['path']]
        txt = (e.get('qualifications') or '') + '\n' + (e.get('preferred') or '')
        for t in set(tokenize_qual(txt)):
            cnt[t] += 1
    # 렉시콘 기반 정규화 집계도 함께 제공
    lex_cnt = {k: v for k, v in sorted(
        ((tok['key'], sum(1 for p in VALID_PATHS if ZONES[p].get(tok['key']) in ('must', 'nice')))
         for tok in P.LEXICON), key=lambda kv: -kv[1]) if v > 0}

    obj = {
        "_regenerated": TODAY,
        "_regeneration_reason": (
            "구 파일의 결함 3개를 교정했다. (1) job_file/job_id 가 전 레코드 공백이라 원본 JD 로 "
            "역추적이 불가능했다 → 전부 채웠다. (2) matched_skills 가 20개사 중 1개사만 비어 있지 "
            "않았다 → 작업 2 의 기술 매칭 결과로 채웠다. (3) qual_skills_top 이 불용어 토큰"
            "(경험 69, 이상 32, 있으신 31, You 22)이라 분석 가치가 없었다 → 한국어·영어 불용어를 "
            "제거하고 재생성했으며, 더 신뢰할 수 있는 렉시콘 기반 집계를 함께 제공한다."),
        "generated_at": TODAY,
        "total_files": len(SCORED),
        "total_jobs_scored": len(SCORED),
        "valid_unique_jds": len(VALID),
        "total_companies": len(comps),
        "_tier_thresholds": {
            "tier1_strongly_recommended": "최고 공고 match_pct >= 80",
            "tier2_recommended": "65 <= match_pct < 80",
            "tier3_consider": "50 <= match_pct < 65",
            "tier4_not_recommended": "match_pct < 50",
            "tier_excluded_hard_gate": "석사/박사 필수 또는 병역특례 전용 (사용자 통과 불가)",
            "tier_excluded_noise": "업종·직무 무관 (제조·건설·CAD·생산관리·식품·인테리어)",
            "tier_excluded_duplicate": "중복 게시 — 대표 공고로 흡수",
        },
        "_no_truncation": "구 파일은 tier3 를 상위 15개사로 절단해 12개사(32%)가 어떤 티어에도 "
                          "없었다. 이번에는 전 기업을 절단 없이 티어에 배치한다.",
        "top_recommendations": comps[:20],
        "all_companies_ranked": comps,
        "tier_breakdown": tiers,
        "qual_skills_top": dict(cnt.most_common(40)),
        "_qual_skills_top_note": "유효 유니크 %d건의 자격요건+우대사항 텍스트에서 공고 단위 등장 "
                                 "횟수(한 공고 내 중복은 1회). 한국어·영어 불용어 제거." % len(VALID),
        "_excluded_duplicate_files": [
            {"file": r['path'], "company": r['company'], "title": r['title'],
             "duplicate_of": r['_duplicate_of'], "reason": r['_duplicate_reason']}
            for r in SCORED if r.get('_duplicate_of')],
        "qual_skills_lexicon_based": lex_cnt,
        "_qual_skills_lexicon_note": "렉시콘 정규화 기준 — 자격요건(must) 또는 우대(nice)에 등장한 공고 수. "
                                     "토큰 분해 노이즈가 없어 이쪽을 우선 사용할 것을 권한다.",
    }
    jdump(obj, os.path.join(ROOT, 'company_recommendations.json'))
    return obj, comps, tiers


# ==========================================================================
# 7) INTEGRATED_INSIGHTS.json
# ==========================================================================
def gen_integrated(umv2, insights, portfolio, gap, recs, comps, tiers):
    p = os.path.join(ROOT, 'INTEGRATED_INSIGHTS.json')
    old = baseline('INTEGRATED_INSIGHTS.json')
    sizes = collections.Counter()
    detail = []
    for r in UNIQUE_NON_NOISE:
        res = CS.resolve(BY_PATH_C[r['path']])
        sizes[res['bucket']] += 1
        detail.append({"company": r['company'], "job_file": r['path'], **res})
    insufficient = sum(1 for d in detail if d['bucket'] == 'INSUFFICIENT_DATA')

    obj = {
        "_regenerated": TODAY,
        "_regeneration_reason": (
            "tier_recommendations 의 tier1 이 0건이었던 것은 시장 사실이 아니라 파서 결함이었다. "
            "형식요건 만점이 12점이고 tier1 임계가 13점인데 스킬 매칭이 전멸해 +1점도 받지 못했다. "
            "게다가 스킬 매칭이 동작한 공고들은 회사명 파싱이 실패해 '(회사명 미상)' 1개 기업 29건으로 "
            "뭉쳐졌고 평균 8.4점으로 tier3 로 깎여, 데이터셋 최고점 15점 공고가 tier3 에 묻혔다. "
            "또 tier3 가 상위 15개사로 절단되어 12개사(32%)가 어떤 티어에도 없었다. "
            "company_size_insights 는 68%가 '미상'이고 요청된 빅테크/유니콘/글로벌 구분이 "
            "존재하지 않아 사용 불가였다. 전부 재산출했다."),
        "_previous_values": {
            "tier_recommendations.tier1_strongly_recommended": 0,
            "tier_recommendations.tier2_recommended": 10,
            "tier_recommendations.tier3_consider": "15 (절단됨)",
            "company_size_insights": {"미상": 52, "중소기업": 8, "대기업": 4},
            "companies_in_no_tier": ["에너자이×3", "하이텔레서비스", "Enhans", "JYP", "TVING",
                                     "imweb", "넥서스커뮤니티", "다겸", "신약개발", "지엔에이",
                                     "퀀텀에이아이", "현대카드"],
        },
        "metadata": {
            "generated_at": TODAY,
            "total_files": len(SCORED),
            "duplicates": DUP_N,
            "noise": NOISE_N,
            "valid_unique_jds": len(VALID),
            "user_profile": P.USER_PROFILE,
            "_user_profile_correction": "구 값 career_years=2 → 6 (풀스택 4년 + AI 에이전트 2년). "
                                        "AI 전담 2년은 career_years_ai 로 분리 보존.",
        },
        "tech_stack_insights": {k: v['jd_count'] for k, v in insights['top_skills_demanded'].items()},
        "tech_stack_insights_detailed": insights['top_skills_demanded'],
        "category_insights": insights['category_distribution'],
        "company_size_insights": {
            "distribution": dict(sizes.most_common()),
            "_basis": "중복 11건 제외한 65건 기준 (노이즈 포함 — 규모 통계는 시장 구조 파악용이므로 "
                      "노이즈도 남겨 둠)",
            "_source_breakdown": dict(collections.Counter(d['source'] for d in detail)),
            "_insufficient_data_count": insufficient,
            "_insufficient_data_pct": round(100.0 * insufficient / len(detail), 1),
            "_policy": "jd_text = JD 본문에 사원수/기업구분/기업규모/매출이 명시된 건. "
                       "company_identity = JD 에는 없으나 기업 정체성만으로 버킷이 자명한 건 "
                       "(OpenAI/Anthropic/Mistral/현대카드/TVING 등) — JD 근거가 아님을 _warning 으로 표기. "
                       "그 외는 추측하지 않고 INSUFFICIENT_DATA 로 남긴다.",
            "per_company": detail,
        },
        "portfolio_insights": portfolio['portfolio_match'],
        "portfolio_gap_analysis": portfolio['gap_analysis'],
        "portfolio_gap_analysis_structured": portfolio['gap_analysis_structured'],
        "gap_analysis": gap,
        "company_recommendations": comps[:20],
        "tier_recommendations": {
            "_thresholds": recs['_tier_thresholds'],
            "_coverage_check": {
                "companies_total": len(comps),
                "companies_placed": sum(len(v) for v in tiers.values()),
                "companies_in_no_tier": 0,
            },
            **{k: [{"company": c['company'], "max_match_pct": c['max_match_pct'],
                    "avg_match_pct": c['avg_match_pct'], "job_count": c['job_count'],
                    "best_job_file": c['best_job_file'],
                    "company_size": c['company_size']['bucket'],
                    "titles": [j['job_title'] for j in c['jobs']]}
                   for c in v] for k, v in tiers.items()},
        },
        "user_match_v2": {
            "_pointer": "user_match_v2.json (전체 76건 레코드)",
            "generated_at": TODAY,
            "metadata": umv2['metadata'],
            "distribution_valid_unique": umv2['distribution_valid_unique'],
            "top20_valid_unique": umv2['top20_valid_unique'],
        },
        "user_match_detailed_DEPRECATED": {
            "_status": "DO_NOT_USE",
            "_superseded_by": "user_match_v2 / user_match_v2.json",
            "_reason": "매칭 공식 결함 (기술 가중치 0%, 코테 상수 90점, career_years=2 오설정, "
                       "하한 44.5%). 원본은 user_match_detailed.json 에 보존.",
            "distribution": old['user_match_detailed']['distribution'],
        },
    }
    jdump(obj, p)
    return obj


# ==========================================================================
# 8) jd_backups/master_index.json
# ==========================================================================
def gen_master_index():
    p = os.path.join(ROOT, 'jd_backups', 'master_index.json')
    old = baseline('master_index.json')
    jobs = []
    for r in SCORED:
        e = BY_PATH_C[r['path']]
        j = {
            "site": r['site'], "file": r['file'], "job_id": r['job_id'], "url": r['url'],
            "title": r['title'], "company": r['company'],
            "career": r['career_req'], "education": r['education_req'],
            "location": e.get('location', ''),
            "employment_type": e.get('employment_type', ''),
            "salary": e.get('salary', ''),
            "salary_tags": e.get('salary_tags', []),
            "body_len": e.get('body_len'),
            "match_pct_v2": r['match_pct'],
        }
        if e.get('_recovered_by'):
            j['_recovered_by'] = e['_recovered_by']
            j['_recovered_fields'] = (
                ["title", "company", "career", "location", "salary_tags"]
                if r['site'] == 'wanted' else
                ["title", "company", "career", "education", "industry", "company_headcount",
                 "company_class"])
        if e.get('_recovery'):
            j['_recovery'] = e['_recovery']
        if e.get('_recovery_note'):
            j['_recovery_note'] = e['_recovery_note']
        if e.get('industry'):
            j['industry'] = e['industry']
        if e.get('company_headcount'):
            j['company_headcount'] = e['company_headcount']
        if e.get('company_class'):
            j['company_class'] = e['company_class']
        if r.get('_noise'):
            j['_noise'] = True
            j['_noise_reason'] = r['_noise_reason']
        if r.get('_noise_candidate'):
            j['_noise_candidate'] = True
            j['_noise_candidate_reason'] = r['_noise_candidate_reason']
        if r.get('_duplicate_of'):
            j['_duplicate_of'] = r['_duplicate_of']
            j['_duplicate_reason'] = r['_duplicate_reason']
        if r.get('_url_mismatch'):
            j['_url_mismatch'] = True
            j['_url_mismatch_note'] = r['_url_mismatch_note']
        if r.get('_hard_gate'):
            j['_hard_gate'] = r['_hard_gate']
        if r.get('_employment_warning'):
            j['_employment_warning'] = r['_employment_warning']
        if r.get('_rare_match'):
            j['_rare_match'] = r['_rare_match']
        jobs.append(j)

    sites = collections.OrderedDict()
    for site in ['incruit', 'jobkorea', 'jumpit', 'linkedin', 'rocketpunch', 'saramin', 'wanted']:
        sj = [j for j in jobs if j['site'] == site]
        sites[site] = {
            "file_count": len(sj),
            "duplicates": sum(1 for j in sj if j.get('_duplicate_of')),
            "noise": sum(1 for j in sj if j.get('_noise')),
            "valid_unique": sum(1 for j in sj if not j.get('_duplicate_of') and not j.get('_noise')),
            "jobs": sj,
        }

    obj = {
        "_corrected_at": FIRST_CORRECTION,
        "_correction_summary": (
            "파서 결함으로 title/company 가 공백이던 23건을 복구했다. "
            "원티드 13건은 {ok, tab_id, value} 구조의 value(JSON 문자열)를 json.loads 한 뒤 "
            "본문 헤더('회사명∙지역∙경력 X-Y년')에서 회사/지역/경력을, 태그에서 연봉 시그널을 복구했다 "
            "(유효 복구 11건 + 사람인 중복 1건 + LinkedIn 마감 1건). "
            "잡코리아 12건은 본문 상단 구조에서 회사명/제목을, '기업 정보' 블록에서 "
            "산업(업종)/사원수/기업구분을, '지원자격' 블록에서 경력/학력을 복구했다 "
            "(본문이 0바이트인 건은 0건 — 12건 전부 본문이 존재했다. "
            "단 잡코리아 상세요강이 이미지여서 주요업무/자격요건 원문은 12건 전부 부재하며 "
            "_recovery=HEADER_ONLY_NO_JD_TEXT 로 표기했다)."),
        "generated_at": TODAY,
        "total_files": len(jobs),
        "duplicates": DUP_N,
        "noise": NOISE_N,
        "valid_unique_jds": len(VALID),
        "_count_arithmetic": "76 total - 11 duplicates - 6 noise = 59 valid_unique_jds",
        "_previous_generated_at": old.get('generated_at'),
        "sites": sites,
        "all_jobs": jobs,
    }
    jdump(obj, p)
    return obj


def main():
    print('--- generating ---')
    umv2 = gen_user_match_v2()
    deprecate_old()
    insights = gen_insights_raw()
    portfolio = gen_portfolio()
    gap = gen_gap()
    recs, comps, tiers = gen_company_recs()
    gen_integrated(umv2, insights, portfolio, gap, recs, comps, tiers)
    gen_master_index()
    print('--- tier counts ---')
    for k, v in tiers.items():
        print('  %-32s %d  %s' % (k, len(v), [c['company'] for c in v][:8]))


if __name__ == '__main__':
    main()

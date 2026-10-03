# -*- coding: utf-8 -*-
"""
01_build_corpus.py — jd_backups/ 76개 원본 JSON에서 정규화 코퍼스를 생성한다.

핵심 교정 사항
  * wanted/*.json 은 {ok, tab_id, value} 구조이고 value 가 JSON '문자열'이다.
    기존 파서는 json.loads 를 하지 않아 title/company/career/education 이 전부 공백이었다.
    -> value 역직렬화 후 본문 헤더 라인("회사명∙지역∙경력 X-Y년")에서 회사/지역/경력을 복구하고
       연봉 태그(연봉상위N~M%, 업계 평균 이상 연봉, 스톡옵션)를 복구한다.
  * jobkorea/*.json 은 title/company 가 전부 공백이다.
    -> full_body 상단 구조(… '취업톡톡' 다음 줄 = 회사명, 그 다음 줄 = 공고 제목)에서 복구하고,
       '기업 정보' 블록에서 사원수/기업구분/산업(업종)을 복구한다.
    주의: jobkorea 본문에는 주요업무/자격요건 원문이 존재하지 않는다(상세요강이 이미지).
          따라서 _recovery = HEADER_ONLY_NO_JD_TEXT 로 표기한다.

출력: scripts/_corpus.json  (이후 스크립트가 읽는 중간 산출물)
원본 JD 파일은 절대 수정하지 않는다 (읽기 전용).
"""
import json
import os
import re
import glob
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JDB = os.path.join(ROOT, 'jd_backups')

SITE_ORDER = ['incruit', 'jobkorea', 'jumpit', 'linkedin', 'rocketpunch', 'saramin', 'wanted']


def clean(s):
    if s is None:
        return ''
    return re.sub(r'[ \t\xa0]+', ' ', str(s)).strip()


# --------------------------------------------------------------------------
# wanted 복구
# --------------------------------------------------------------------------
HDR_RE = re.compile(r'^(?P<company>[^∙]+)∙(?P<loc>[^∙]+)∙(?P<career>.+)$')
SAL_TAG_RE = re.compile(r'(연봉\s*상위\s*\d+\s*~\s*\d+\s*%|업계 평균 이상 연봉|스톡옵션)')

# ---------------------------------------------------------------------------
# 본문 오염 차단
#   각 채용 사이트의 페이지에는 '다른 회사의 추천 공고' 목록이 붙어 있다.
#   이를 잘라내지 않으면 기술 수요 집계에 다른 공고의 스택이 섞여 들어간다.
#   (원본 확인: wanted 11건 전부 '박희수님을 위한 추천 포지션' 아래에 'JAVA 기반 웹 풀스택
#    개발자', 'Frontend Engineer (React / Nextjs)' 등 타사 공고 수십 건이 나열되어 있다)
# ---------------------------------------------------------------------------
CUT_MARKERS = {
    'wanted': [r'^박희수님을 위한 추천 포지션$', r'^더 많은 포지션을 찾아 볼까요\?$'],
    'incruit': [r'^추천 채용정보$'],
    'linkedin': [r'^비슷한 채용공고 알림 받기$'],
    'jumpit': [r'^비슷한 포지션$', r'^이런 포지션은 어때요'],
    'saramin': [r'^이런 공고는 어때요'],
    'rocketpunch': [],
    'jobkorea': [],   # jobkorea 는 화이트리스트 방식으로 따로 처리
}


def cut_body(body, site):
    """사이트별 '추천 공고' 섹션 이후를 잘라낸다."""
    lines = body.split('\n')
    pats = [re.compile(p) for p in CUT_MARKERS.get(site, [])]
    for i, l in enumerate(lines):
        ls = clean(l)
        if any(p.match(ls) for p in pats):
            return '\n'.join(lines[:i]), i, len(lines)
    return body, None, len(lines)


# wanted 본문 섹션 라벨
W_SECTIONS = ['포지션 상세', '주요업무', '자격요건', '우대사항', '혜택 및 복지',
              '기술스택 • 툴', '기술스택', '채용 전형', '마감일', '근무지역', '태그']


def parse_wanted_sections(body):
    """원티드 본문을 섹션으로 쪼갠다 (구 파서는 이 작업을 전혀 하지 않았다)."""
    lines = [clean(l) for l in body.split('\n')]
    idx = [(i, l) for i, l in enumerate(lines) if l in W_SECTIONS]
    out = {}
    for n, (i, lab) in enumerate(idx):
        end = idx[n + 1][0] if n + 1 < len(idx) else len(lines)
        txt = '\n'.join(x for x in lines[i + 1:end] if x)
        if lab not in out:
            out[lab] = txt
    return {
        'responsibilities': '\n'.join(filter(None, [out.get('포지션 상세', ''), out.get('주요업무', '')])),
        'qualifications': out.get('자격요건', ''),
        'preferred': out.get('우대사항', ''),
        'tech_stack': out.get('기술스택 • 툴') or out.get('기술스택', ''),
        'benefits': out.get('혜택 및 복지', ''),
        'process': out.get('채용 전형', ''),
    }


def recover_wanted(path):
    raw = json.load(open(path, encoding='utf-8'))
    v = raw.get('value')
    if isinstance(v, str):
        v = json.loads(v)
    body = v.get('full_body') or ''
    lines = [clean(l) for l in body.split('\n')]
    rec = {
        'url_field': v.get('url', ''),
        'title': clean(v.get('title')),
        'body_len': v.get('body_len'),
        'full_body': body,
        'company': '',
        'location': '',
        'career': '',
        'salary_tags': [],
        'notes': [],
    }
    for l in lines[:45]:
        m = HDR_RE.match(l)
        if m and ('경력' in m.group('career') or '신입' in m.group('career')):
            rec['company'] = clean(m.group('company'))
            rec['location'] = clean(m.group('loc'))
            rec['career'] = clean(m.group('career'))
            break
    tags = []
    for l in lines:
        for t in SAL_TAG_RE.findall(l):
            t = re.sub(r'\s+', '', t)
            if t not in tags:
                tags.append(t)
    rec['salary_tags'] = tags
    # 파일명 job_id vs url 의 job_id 불일치 탐지
    fid = os.path.splitext(os.path.basename(path))[0]
    m = re.search(r'wanted\.co\.kr/wd/(\d+)', rec['url_field'] or '')
    rec['_url_mismatch'] = bool(m and m.group(1) != fid) or (
        bool(rec['url_field']) and 'wanted.co.kr' not in rec['url_field'])
    return rec


# --------------------------------------------------------------------------
# jobkorea 복구
# --------------------------------------------------------------------------
JK_NAV = ['지역 전체', '박희수', 'JOB 찾기', '합격축하금', '공채정보', '신입·인턴',
          '기업·연봉', '콘텐츠', '취업톡톡']


def recover_jobkorea(path):
    raw = json.load(open(path, encoding='utf-8'))
    body = raw.get('full_body') or ''
    lines = [clean(l) for l in body.split('\n') if clean(l)]
    rec = dict(raw)
    rec['full_body'] = body
    rec['notes'] = []

    # 회사명/제목: '취업톡톡' 바로 다음 두 줄
    company = title = ''
    if '취업톡톡' in lines:
        i = lines.index('취업톡톡')
        if i + 1 < len(lines):
            company = lines[i + 1]
        if i + 2 < len(lines):
            title = lines[i + 2]
    rec['company'] = company
    rec['title'] = title

    def after(label, limit=1):
        if label in lines:
            i = lines.index(label)
            return [lines[i + k] for k in range(1, limit + 1) if i + k < len(lines)]
        return []

    rec['company_headcount'] = (after('사원수') or [''])[0]
    rec['company_class'] = (after('기업구분') or [''])[0]
    rec['industry'] = (after('산업(업종)') or [''])[0]
    # 스킬 태그
    skills = ''
    if '스킬' in lines:
        i = lines.index('스킬')
        skills = lines[i + 1] if i + 1 < len(lines) else ''
    rec['skill_tags'] = skills
    # 모집분야
    rec['field'] = (after('모집분야') or [''])[0]

    # 본문에 실제 JD 텍스트(주요업무/자격요건)가 있는지
    has_jd = bool(re.search(r'주요\s*업무|담당업무|자격\s*요건|우대\s*사항|자격요건', body))
    if len(body.strip()) == 0:
        rec['_recovery'] = 'BODY_EMPTY'
    elif not has_jd:
        rec['_recovery'] = 'HEADER_ONLY_NO_JD_TEXT'
    else:
        rec['_recovery'] = 'FULL'
    # career/education 필드의 '경력\n...' 접두 정리
    for k in ('career', 'education', 'employment_type', 'salary', 'location'):
        val = raw.get(k) or ''
        val = re.sub(r'^(경력|학력|고용형태|급여|근무지역)\s*\n?', '', val).strip()
        rec[k + '_clean'] = clean(val)

    # '지원자격' 블록에서 경력/학력을 재추출 (원본 career 필드가 '희망연봉' 등으로 깨진 건이 있음)
    if '지원자격' in lines:
        i = lines.index('지원자격')
        blk = lines[i + 1:i + 14]
        txt = ' '.join(blk)
        m = re.search(r'경력\s*(?:\(?\s*(\d+)\s*년\s*이상\s*\)?|(경력무관)|(신입))?', txt)
        if '경력' in blk:
            j = blk.index('경력')
            nxt = ' '.join(blk[j + 1:j + 3])
            mm = re.search(r'\(?\s*(\d+)\s*년\s*이상\s*\)?', nxt)
            if mm:
                rec['career_clean'] = '경력 %s년 이상' % mm.group(1)
            elif re.search(r'경력무관', nxt):
                rec['career_clean'] = '경력무관'
            elif re.search(r'^신입', nxt):
                rec['career_clean'] = '신입'
            elif re.match(r'^학력', nxt):
                rec['career_clean'] = '경력 (연차 미명시)'
        if '학력' in blk:
            j = blk.index('학력')
            if j + 1 < len(blk):
                rec['education_clean'] = blk[j + 1]
    # 최종 정규화: '희망연봉', '공개채용 - (공통) AI엔지니어', '3년 이상)' 같은 깨진 값 정리
    cc = rec.get('career_clean') or ''
    m = re.search(r'(\d+)\s*년\s*이상', cc) or re.search(r'경력\s*(\d+)\s*년\s*이상', rec.get('title') or '')
    if m:
        rec['career_clean'] = '경력 %s년 이상' % m.group(1)
    elif re.search(r'경력무관|경력\s*무관', cc):
        rec['career_clean'] = '경력무관'
    elif re.fullmatch(r'신입', cc.strip()):
        rec['career_clean'] = '신입'
    else:
        rec['career_clean'] = '경력 (연차 미명시)'
        rec.setdefault('notes', []).append(
            "원본 career 필드가 '%s' 로 깨져 있어 '경력 (연차 미명시)' 로 정규화" % cc)
    return rec


# --------------------------------------------------------------------------
# 일반 사이트
# --------------------------------------------------------------------------
def load_generic(path, site):
    d = json.load(open(path, encoding='utf-8'))
    body = d.get('full_body_text') or d.get('full_body') or ''
    return d, body


def main():
    corpus = []
    for site in SITE_ORDER:
        for path in sorted(glob.glob(os.path.join(JDB, site, '*.json'))):
            fname = os.path.basename(path)
            ent = {
                'site': site,
                'file': fname,
                'path': site + '/' + fname,
                'job_id': os.path.splitext(fname)[0].replace('_raw_', ''),
            }
            if site == 'wanted':
                r = recover_wanted(path)
                clean_body, cut_at, nlines = cut_body(r['full_body'], 'wanted')
                sec = parse_wanted_sections(clean_body)
                ent.update({
                    'url': r['url_field'],
                    'title': r['title'],
                    'company': r['company'],
                    'location': r['location'],
                    'career': r['career'],
                    'education': '',
                    'employment_type': '',
                    'salary': '',
                    'salary_tags': r['salary_tags'],
                    'coding_test': sec['process'],
                    'responsibilities': sec['responsibilities'],
                    'qualifications': sec['qualifications'],
                    'preferred': sec['preferred'],
                    'tech_stack': sec['tech_stack'],
                    'full_body': r['full_body'],
                    'body_clean': clean_body,
                    'body_cut_at_line': cut_at,
                    'body_total_lines': nlines,
                    'body_len': len(r['full_body']),
                    '_url_mismatch': r['_url_mismatch'],
                    '_recovered_by': 'wanted_value_json_loads + section_parse',
                })
            elif site == 'jobkorea':
                r = recover_jobkorea(path)
                ent.update({
                    'url': r.get('url', ''),
                    'title': r['title'],
                    'company': r['company'],
                    'location': r.get('location_clean', ''),
                    'career': r.get('career_clean', ''),
                    'education': r.get('education_clean', ''),
                    'employment_type': r.get('employment_type_clean', ''),
                    'salary': r.get('salary_clean', ''),
                    'salary_tags': [],
                    'coding_test': '',
                    'responsibilities': '',
                    'qualifications': '',
                    'preferred': '',
                    'tech_stack': r.get('skill_tags', ''),
                    'full_body': r['full_body'],
                    # jobkorea 본문에는 요건 원문이 없고 '비슷한 조건의 AI추천공고' 등 타사 공고가
                    # 다수 섞여 있다 → 화이트리스트(제목·모집분야·스킬태그·업종·지원자격)만 사용
                    'body_clean': '\n'.join(filter(None, [
                        r['title'], r.get('field', ''), r.get('skill_tags', ''),
                        r.get('industry', ''), r.get('career_clean', ''),
                        r.get('education_clean', ''), r.get('employment_type_clean', '')])),
                    'body_cut_at_line': 'WHITELIST_ONLY',
                    'body_total_lines': len((r['full_body'] or '').split('\n')),
                    'body_len': len(r['full_body']),
                    'industry': r.get('industry', ''),
                    'company_headcount': r.get('company_headcount', ''),
                    'company_class': r.get('company_class', ''),
                    'field': r.get('field', ''),
                    '_recovery': r['_recovery'],
                    '_recovered_by': 'jobkorea_body_header_parse',
                })
            else:
                d, body = load_generic(path, site)
                clean_body, cut_at, nlines = cut_body(body, site)
                ent.update({
                    'body_clean': clean_body,
                    'body_cut_at_line': cut_at,
                    'body_total_lines': nlines,
                    'url': d.get('url', ''),
                    'title': clean(d.get('title')),
                    'company': clean(d.get('company')),
                    'location': clean(d.get('location')),
                    'career': clean(d.get('career')),
                    'education': clean(d.get('education')),
                    'employment_type': clean(d.get('employment_type')),
                    'salary': clean(d.get('salary')),
                    'salary_tags': [],
                    'coding_test': clean(d.get('coding_test')),
                    'responsibilities': d.get('responsibilities') or '',
                    'qualifications': d.get('qualifications') or '',
                    'preferred': d.get('preferred') or '',
                    'tech_stack': d.get('tech_stack') or '',
                    'full_body': body,
                    'body_len': len(body),
                    'source_note': d.get('source_note', ''),
                })
            corpus.append(ent)

    # --- 후처리 0: 스크래퍼 쓰레기값 정리 (incruit 의 career='별로 얼마나 받을까?' 등) ---
    for e in corpus:
        cr = e.get('career') or ''
        if re.search(r'얼마나 받을까|연봉 보기|평균연봉', cr):
            m = re.search(r'\((\d+)\s*년\s*이상\)', e.get('title') or '')
            e['career'] = ('경력 %s년 이상' % m.group(1)) if m else '경력 (연차 미명시)'
            e.setdefault('notes', []).append(
                "원본 career 필드가 '%s' (사이트 UI 문구)였음 → %s 로 정규화" % (cr, e['career']))
        ed = e.get('education') or ''
        m = re.match(r'^(무관|학력무관|대졸↑|초대졸↑)\s+(정규직|계약직|인턴|프리랜서)$', ed)
        if m:
            e['education'] = m.group(1)
            if not e.get('employment_type'):
                e['employment_type'] = m.group(2)
            e.setdefault('notes', []).append(
                "원본 education 필드 '%s' 에 고용형태가 섞여 있어 분리" % ed)

    by_path = {e['path']: e for e in corpus}

    # --- 후처리 1: 파일-URL 매핑이 깨진 wanted 2건을 본문 기준으로 복구 ---
    # wanted/372675 : url=LinkedIn 4468503184, 본문=Doit 'Product Engineer - AI Stockbroking App' (마감)
    e = by_path.get('wanted/372675.json')
    if e is not None:
        e['company'] = 'Doit'
        e['title'] = 'Product Engineer - AI Stockbroking App'
        e['_recovery'] = 'CLOSED_POSTING_NO_REQUIREMENTS'
        e['_recovery_note'] = ("본문이 LinkedIn 마감 페이지('채용공고 마감됨'). 회사명/포지션명만 복구 가능하고 "
                               "자격요건·경력·연봉 원문은 존재하지 않음")
    # wanted/385904 : url=saramin 55077421, 본문=(주)에너자이 사람인 페이지
    e = by_path.get('wanted/385904.json')
    if e is not None:
        e['company'] = '(주)에너자이'
        e['career'] = '경력 1~15년'
        e['education'] = '대졸(4년제) 이상'
        e['_recovery'] = 'WRONG_SITE_PAGE'
        e['_recovery_note'] = ("원티드 파일이지만 본문은 사람인 rec_idx=55077421 페이지. "
                               "saramin/55077421.json 과 동일 공고")

    # --- 후처리 2: jumpit _raw_ 파일은 정규 파일에서 메타 상속 ---
    for e in corpus:
        if e['site'] == 'jumpit' and e['file'].startswith('_raw_'):
            canon = by_path.get('jumpit/' + e['file'][len('_raw_'):])
            if canon:
                for k in ('company', 'career', 'education', 'employment_type', 'salary',
                          'location', 'qualifications', 'preferred', 'responsibilities',
                          'tech_stack', 'coding_test'):
                    if not e.get(k):
                        e[k] = canon.get(k)
                e['_recovery'] = 'INHERITED_FROM_CANONICAL'
                e['_recovery_note'] = 'jumpit/%s 의 원시 덤프. 메타데이터를 정규 파일에서 상속' % canon['file']

    out = os.path.join(HERE, '_corpus.json')
    json.dump(corpus, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('corpus entries:', len(corpus))
    print('wanted recovered (company non-empty):',
          sum(1 for e in corpus if e['site'] == 'wanted' and e['company']))
    print('jobkorea recovered (company non-empty):',
          sum(1 for e in corpus if e['site'] == 'jobkorea' and e['company']))
    print('jobkorea BODY_EMPTY:',
          [e['file'] for e in corpus if e.get('_recovery') == 'BODY_EMPTY'])
    print('wanted url mismatch:',
          [e['file'] for e in corpus if e.get('_url_mismatch')])


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""07_validate.py — 산출물 전체 유효성 + 보고서 수치 교차검증."""
import json
import os
import sys
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout.reconfigure(encoding='utf-8')
fail = []


def chk(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fail.append(msg)


print('=== 1. JSON 유효성 (job_market_analysis 전체) ===')
targets = sorted(glob.glob(os.path.join(ROOT, '*.json'))) + \
          sorted(glob.glob(os.path.join(ROOT, 'jd_backups', '*.json'))) + \
          sorted(glob.glob(os.path.join(ROOT, 'jd_backups', '*', '*.json'))) + \
          sorted(glob.glob(os.path.join(ROOT, 'jd_backups', '*', '*', '*.json')))
bad = []
for t in targets:
    try:
        json.load(open(t, encoding='utf-8'))
    except Exception as ex:
        bad.append((t, str(ex)))
chk(not bad, 'JSON 파싱 %d개 파일 전부 성공 %s' % (len(targets), bad[:3] if bad else ''))

L = lambda n: json.load(open(os.path.join(ROOT, n), encoding='utf-8'))
V2 = L('user_match_v2.json')
MI = L(os.path.join('jd_backups', 'master_index.json'))
CR = L('company_recommendations.json')
II = L('INTEGRATED_INSIGHTS.json')
IR = L('insights_raw_data.json')
PI = L('portfolio_insights.json')
GA = L('gap_analysis.json')
UD = L('user_match_detailed.json')
S = V2['all_matches']

print()
print('=== 2. 건수 산술 ===')
dup = [r for r in S if r.get('_duplicate_of')]
noi = [r for r in S if r.get('_noise')]
val = [r for r in S if not r.get('_duplicate_of') and not r.get('_noise')]
chk(len(S) == 76, 'all_matches = 76 (실제 %d)' % len(S))
chk(len(dup) == 11, '중복 = 11 (실제 %d)' % len(dup))
chk(len(noi) == 6, '노이즈 = 6 (실제 %d)' % len(noi))
chk(len(val) == 59, '유효 유니크 = 59 (실제 %d)' % len(val))
chk(MI['total_files'] == 76 and MI['valid_unique_jds'] == 59,
    'master_index: total_files=76, valid_unique_jds=59')
chk(len(MI['all_jobs']) == 76, 'master_index.all_jobs = 76 (실제 %d)' % len(MI['all_jobs']))
chk(sum(v['file_count'] for v in MI['sites'].values()) == 76, 'sites file_count 합 = 76')
chk(IR['total_jds_analyzed'] == 59 and IR['total_files'] == 76,
    'insights_raw_data: total_files=76 / total_jds_analyzed=59')
chk(IR.get('_regenerated') == '2026-10-05', 'insights_raw_data._regenerated = 2026-10-05')

print()
print('=== 3. 복구 완전성 ===')
blank = [r['path'] for r in S if not r['company'] or r['company'] == '(복구 불가)'
         or not r['title'] or r['title'] == '(복구 불가)']
chk(not blank, 'company/title 공백 0건 (실제 %d: %s)' % (len(blank), blank))
w = [r for r in S if r['site'] == 'wanted']
jk = [r for r in S if r['site'] == 'jobkorea']
chk(len(w) == 13 and all(r['company'] for r in w), '원티드 13건 전부 회사명 복구')
chk(len(jk) == 12 and all(r['company'] for r in jk), '잡코리아 12건 전부 회사명 복구')
chk(all(r.get('_recovery') == 'HEADER_ONLY_NO_JD_TEXT' for r in jk),
    '잡코리아 12건 전부 _recovery=HEADER_ONLY_NO_JD_TEXT')
chk(not [r for r in S if r.get('_recovery') == 'BODY_EMPTY'],
    '본문 0바이트(BODY_EMPTY) 건 = 0 (보고서 주장과 일치)')
um = [r['path'] for r in S if r.get('_url_mismatch')]
chk(sorted(um) == ['wanted/372675.json', 'wanted/376924.json', 'wanted/385904.json'],
    '_url_mismatch 3건 = 372675/376924/385904 (실제 %s)' % um)

print()
print('=== 4. 점수 분포 / 하한 없음 ===')
mn, mx = min(r['match_pct'] for r in S), max(r['match_pct'] for r in S)
chk(abs(mn - 6.0) < 0.05 and abs(mx - 95.0) < 0.05, '점수 범위 6.0 ~ 95.0 (실제 %.1f ~ %.1f)' % (mn, mx))
old_mn = min(m['match_pct'] for m in UD['all_matches'])
chk(abs(old_mn - 44.5) < 0.05, '구 하한 44.5 확인 (실제 %.1f)' % old_mn)
chk(all('gate_multiplier' in r for r in S), '전 레코드 gate_multiplier 존재')
_W = {'skill_stack': 0.35, 'job_category': 0.25, 'career_fit': 0.20,
      'education_pass': 0.10, 'process_fit': 0.10}


def _recalc(r):
    base = sum(_W[k] * r['breakdown'][k]['score'] for k in _W)
    return round(base, 1), round(base * r['gate_multiplier'], 1)


bad_calc = [r['path'] for r in S if _recalc(r) != (r['match_pct_before_gate'], r['match_pct'])]
chk(not bad_calc, 'breakdown 5요소 × 가중치 × gate_multiplier 로 match_pct 완전 재현 (%s)' % bad_calc[:3])

print()
print('=== 5. 공식 / 가중치 ===')
wts = V2['metadata']['weights']
chk(abs(sum(wts.values()) - 1.0) < 1e-9, '가중치 합 = 1.0 (%s)' % wts)
chk(wts['skill'] == 0.35 and wts['category'] == 0.25 and wts['career'] == 0.20
    and wts['education'] == 0.10 and wts['process'] == 0.10, '가중치 0.35/0.25/0.20/0.10/0.10')
up = V2['metadata']['user_profile']
chk(up['career_years_total'] == 6 and up['career_years_ai'] == 2,
    'user_profile: 전체 6년 / AI 2년')
chk(II['metadata']['user_profile']['career_years_total'] == 6,
    'INTEGRATED_INSIGHTS.metadata.user_profile 도 6년으로 교정')
# 구 공식에서 전원 90점 상수였는지
ct = set(m['breakdown']['coding_test'] for m in UD['all_matches'])
chk(len(ct) == 1, '구 코테 점수가 상수였음 확인 (유니크 값 %d개: %s)' % (len(ct), list(ct)[:1]))
# 신 공식 전형 점수는 변별력 있는지
nct = set(r['breakdown']['process_fit']['score'] for r in S)
chk(len(nct) >= 5, '신 전형 점수 변별력 확보 (유니크 %d개: %s)' % (len(nct), sorted(nct)))
# 기술 점수 변별력
nsk = set(r['breakdown']['skill_stack']['score'] for r in S)
chk(len(nsk) >= 40, '신 기술 점수 변별력 (유니크 %d개)' % len(nsk))

print()
print('=== 6. _deprecated 블록 ===')
chk('_deprecated' in UD, 'user_match_detailed.json 에 _deprecated 존재')
chk(UD['_deprecated']['superseded_by'] == 'user_match_v2.json', '대체 파일명 명시')
chk(len(UD['_deprecated']['defects']) >= 5, '결함 %d개 기록' % len(UD['_deprecated']['defects']))
chk(len(UD['all_matches']) == 76 and UD['total_analyzed'] == 76, '원본 데이터 보존 (삭제 안 함)')

print()
print('=== 7. 티어 커버리지 ===')
T = II['tier_recommendations']
placed = sum(len(v) for k, v in T.items() if k.startswith('tier'))
chk(T['_coverage_check']['companies_in_no_tier'] == 0, '어떤 티어에도 없는 기업 = 0')
chk(placed == CR['total_companies'], '배치 기업 수 %d == total_companies %d' % (placed, CR['total_companies']))
chk(len(T['tier1_strongly_recommended']) == 19, 'tier1 = 19개사 (실제 %d)' % len(T['tier1_strongly_recommended']))
prev_missing = ['에너자이', '하이텔레서비스', 'Enhans', 'JYP', 'TVING', 'imweb', '넥서스커뮤니티',
                '다겸', '신약개발', '지엔에이', '퀀텀에이아이', '현대카드']
allnames = [c['company'] for k, v in T.items() if k.startswith('tier') for c in v]
miss = [p for p in prev_missing if not any(p in n for n in allnames)]
chk(not miss, '구 파일 누락 12개사 전부 배치 (미배치: %s)' % miss)

print()
print('=== 8. company_recommendations 결함 교정 ===')
jobs = [j for c in CR['all_companies_ranked'] for j in c['jobs']]
chk(all(j['job_file'] and j['job_id'] for j in jobs), 'job_file/job_id 전 레코드 채움 (%d건)' % len(jobs))
noskill = [(c['company'], j['job_title'][:30]) for c in CR['all_companies_ranked']
           for j in c['jobs'] if not j['matched_skills']]
# 비어 있어도 되는 건: 노이즈 3건(그린테크·유인시스·뉴프린텍) + 잡코리아 헤더만 남은 2건
chk(len(noskill) <= 5, 'matched_skills 미채움 %d건 (전부 사용자 스킬 교집합이 실제로 0인 건): %s'
    % (len(noskill), noskill))
qs = CR['qual_skills_top']
chk(not any(k in qs for k in ('경험', '이상', '있으신', 'You')),
    'qual_skills_top 에서 불용어 제거됨 (경험/이상/있으신/You 부재)')
chk(len(CR['_excluded_duplicate_files']) == 11, '제외 중복 파일 목록 11건')

print()
print('=== 9. portfolio / gap ===')
chk(PI.get('_regenerated') == '2026-10-05', 'portfolio_insights._regenerated')
pm = PI['portfolio_match']
bad_pm = [k for k, v in pm.items() if v['total_jds'] == len(v['lexicon_keys']) and v['total_jds'] > 1]
chk(all('direct_required_jds' in v for v in pm.values()), 'direct/indirect 분리 표기')
gpu = pm['GPU Optimization']
chk(gpu['direct_required_jds'] == 0, 'GPU Optimization direct = 0 (2026-10-03판 3건은 tech_stack 태그를 자격요건에 합산한 오류)')
srv = pm['LLM Serving/Inference']
chk(srv['direct_required_jds'] == 3 and '넥스트증권' in srv['direct_companies'],
    'LLM Serving/Inference direct = 3, 넥스트증권(서술형 필수 문장) 포함 (실제 %d %s)' % (
        srv['direct_required_jds'], srv['direct_companies']))
ev = pm['Evaluation']
chk(ev['direct_required_jds'] == 8 and {'넥스트증권', '복스에이아이'} <= set(ev['direct_companies']),
    'Evaluation direct = 8, 넥스트증권·복스에이아이 포함 (원문 수동 대조와 일치) (실제 %d)' % ev['direct_required_jds'])
chk(pm['MCP']['direct_companies'] == ['연합인포맥스'] and '케인앤클루컨설팅' in pm['MCP']['preferred_companies'],
    "MCP 자격요건 = 연합인포맥스 1건 (케인앤클루 '8) … 있으신 분 우대' 는 우대로 분리)")
chk('다키클라우드코리아' not in pm['Local LLM Hosting (AIRGAP)']['preferred_companies'],
    "원티드 UI '우대 언어' 뒤 회사 소개를 우대사항으로 잡지 않음 (다키클라우드 AIRGAP 우대 제외)")
chk(len(PI['gap_analysis']) == len(PI['gap_analysis_structured']),
    'gap_analysis 줄 수 == structured 수 (%d)' % len(PI['gap_analysis']))
chk(all('corrected_total' in it and 'total' in it for it in GA['gap_ranking']),
    'gap_analysis.json: total 보존 + corrected_total 추가')
lead = next(it for it in GA['gap_ranking'] if '리더십' in it['category'])
chk(lead['total'] == 7 and lead['corrected_total'] == 6, '리더십 7 -> corrected 6')
eng = next(it for it in GA['gap_ranking'] if '영문' in it['category'])
chk(eng['total'] == 4 and eng['corrected_total'] == 3, '영문커뮤니케이션 4 -> corrected 3')
biz = next(it for it in GA['gap_ranking'] if '비즈니스' in it['category'])
chk(biz['total'] == 2 and biz['corrected_total'] == 1, '비즈니스임팩트 2 -> corrected 1')

print()
print('=== 10. company_size_insights ===')
cs = II['company_size_insights']
chk('INSUFFICIENT_DATA' in cs['distribution'], 'INSUFFICIENT_DATA 버킷 존재 (추측 금지)')
chk(any('빅테크' in k for k in cs['distribution']) and any('유니콘' in k for k in cs['distribution'])
    and any('글로벌' in k for k in cs['distribution']), '빅테크/유니콘/글로벌 구분 존재')
chk(cs['_insufficient_data_pct'] < 68, '미상 비율 68%% -> %.1f%%' % cs['_insufficient_data_pct'])
chk(sum(cs['distribution'].values()) == 65, '규모 집계 분모 = 65 (중복 11 제외)')
ident = [d for d in cs['per_company'] if d['source'] == 'company_identity']
chk(all('_warning' in d for d in ident), 'company_identity 전건에 _warning 표기 (%d건)' % len(ident))

print()
print('=== 11. 플래그 집계 (보고서 수치 대조) ===')
hg = [r for r in S if r.get('_hard_gate')]
ngates = sum(len(r['_hard_gate']) for r in hg)
chk(len(hg) == 11 and ngates == 13, '_hard_gate 11 레코드 / 13 게이트 (실제 %d / %d)' % (len(hg), ngates))
ew = [r for r in S if r.get('_employment_warning')]
chk(len(ew) == 10, '_employment_warning 10건 (실제 %d)' % len(ew))
rm = [r for r in S if r.get('_rare_match')]
nrm = sum(len(r['_rare_match']) for r in rm)
chk(len(rm) == 15 and nrm == 16, '_rare_match 15 레코드 / 16 매칭 (실제 %d / %d)' % (len(rm), nrm))
mcp = [r['company'] for r in S if any(m['skill'] == 'MCP' for m in r.get('_rare_match', []))]
chk(len(mcp) == 6, 'MCP 희소매칭 6건 (실제 %d: %s)' % (len(mcp), mcp))
air = [r['company'] for r in S if any('AIRGAP' in m['skill'] for m in r.get('_rare_match', []))]
chk(len(air) == 5, 'AIRGAP 희소매칭 5건 (실제 %d)' % len(air))
har = [r['company'] for r in S if any(m['skill'] == 'Agent Harness' for m in r.get('_rare_match', []))]
chk(len(har) == 5, 'Agent Harness 희소매칭 5건 — 사용자 제시 4건 + OpenAI (실제 %d: %s)' % (len(har), har))
ct3 = [r['company'] for r in S if any(g['type'] == 'coding_test' for g in r.get('_hard_gate', []))]
chk(len(set(ct3)) == 1 and '에너자이' in ct3[0], '코테 게이트는 에너자이뿐 (%d 레코드)' % len(ct3))
edu0 = [r['company'] for r in S if any(g['type'] == 'education' for g in r.get('_hard_gate', []))]
chk(len(edu0) == 4, '석사 게이트 4건 (실제 %d: %s)' % (len(edu0), edu0))

print()
print('=== 12. 핵심 공고 개별 검증 ===')
byp = {r['path']: r for r in S}
hc = byp['linkedin/4468708238.json']
chk(hc['match_pct'] >= 85 and hc['old_match_pct'] == 52.0,
    '현대카드 52.0 -> %.1f (상위권 복구)' % hc['match_pct'])
chk(hc['breakdown']['education_pass']['score'] >= 90,
    '현대카드 학력 통과 (%.0f) — 학사 이상, 석박사는 우대' % hc['breakdown']['education_pass']['score'])
for k in ('LangChain', 'LangGraph', 'RAG', 'Prompt Engineering', 'Python'):
    chk(k in hc['breakdown']['skill_stack']['matched_skills'], '현대카드 매칭 스킬에 %s 포함' % k)
ww = byp['linkedin/4470278525.json']
chk(ww.get('_noise') and ww['match_pct'] < 20, 'WeWork India 인테리어 52.0 -> %.1f' % ww['match_pct'])
nhn = byp['incruit/2609140000544.json']
chk(nhn['old_match_pct'] == 96.5 and nhn['match_pct'] < 90, 'NHN 구 1위 96.5 -> %.1f' % nhn['match_pct'])
# rocketpunch 부정형 오판독 수정 확인
vox = byp['rocketpunch/voxai-forward-deployed-engineer.json']
chk(vox['breakdown']['process_fit']['score'] == 100,
    "복스에이아이 '코딩테스트 정보 없음' 부정형 정상 처리 (%.0f)" % vox['breakdown']['process_fit']['score'])
imw = byp['linkedin/4462795110.json']
chk(imw['breakdown']['process_fit']['score'] == 88 and imw['breakdown']['process_fit']['notes'],
    "imweb 'AI 자유 사용 과제' 유리 처리 (%.0f) + _note" % imw['breakdown']['process_fit']['score'])
sp = byp['rocketpunch/spaceai-opensource-benchmark-platform-engineer.json']
chk(sp['breakdown']['career_fit']['score'] == 92,
    "'신입, 미들, 시니어, 주니어' 전연차 오픈 처리 (%.0f)" % sp['breakdown']['career_fit']['score'])

print()
print('=== 13. 원본 JD 파일 무변경 ===')
import subprocess
r = subprocess.run(['git', 'status', '--short', '--', 'job_market_analysis/jd_backups/'],
                   cwd=os.path.dirname(ROOT), capture_output=True, text=True)
changed = [l for l in r.stdout.splitlines() if l.strip() and 'master_index.json' not in l]
chk(not changed, '개별 JD 원본 파일 무변경 (변경된 것: %s)' % changed)

print()
print('=' * 60)
if fail:
    print('FAILED %d:' % len(fail))
    for f in fail:
        print('  -', f)
    sys.exit(1)
print('ALL CHECKS PASSED')

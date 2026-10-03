# -*- coding: utf-8 -*-
"""06_report_data.py — CORRECTIONS 문서에 넣을 표 데이터를 출력한다."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout.reconfigure(encoding='utf-8')

S = json.load(open(os.path.join(HERE, '_scored.json'), encoding='utf-8'))
C = {e['path']: e for e in json.load(open(os.path.join(HERE, '_corpus.json'), encoding='utf-8'))}
OLD = json.load(open(os.path.join(HERE, '_baseline', 'user_match_detailed.json'), encoding='utf-8'))

old_sorted = sorted(OLD['all_matches'], key=lambda x: -x['match_pct'])
old_rank = {m['site'] + '/' + m['file']: i + 1 for i, m in enumerate(old_sorted)}
new_sorted = sorted(S, key=lambda x: -x['match_pct'])
new_rank = {r['path']: i + 1 for i, r in enumerate(new_sorted)}

print('########## A. 교정 후 TOP 20 (76건 전체 순위 기준) ##########')
print('| 신규 | 구 | 기업 | 포지션 | 新 % | 旧 % | Δ | 순위이동 | 비고 |')
print('|---|---|---|---|---|---|---|---|---|')
for r in new_sorted[:20]:
    o = old_rank.get(r['path'], '-')
    mv = (o - new_rank[r['path']]) if isinstance(o, int) else 0
    flags = []
    if r.get('_duplicate_of'):
        flags.append('중복')
    if r.get('_rare_match'):
        flags.append('희소역량')
    if r.get('_recovered_by'):
        flags.append('복구')
    print('| %d | %s | %s | %s | %.1f | %.1f | %+.1f | %+d | %s |' % (
        new_rank[r['path']], o, r['company'], r['title'], r['match_pct'],
        r['old_match_pct'], r['delta'], mv, ', '.join(flags) or '-'))

print()
print('########## B. 구 TOP 20 의 교정 후 위치 ##########')
print('| 구 | 기업 | 포지션 | 旧 % | 新 % | Δ | 신규순위 | 강등 사유 |')
print('|---|---|---|---|---|---|---|---|')
for i, m in enumerate(old_sorted[:20]):
    p = m['site'] + '/' + m['file']
    r = next(x for x in S if x['path'] == p)
    why = []
    if r.get('_noise'):
        why.append('노이즈')
    if r.get('_duplicate_of'):
        why.append('중복')
    if r.get('_hard_gate'):
        why.append('하드게이트')
    if r.get('_employment_warning'):
        why.append('고용형태경고')
    if r['breakdown']['skill_stack']['score'] < 55:
        why.append('기술매칭 %.0f%%' % r['breakdown']['skill_stack']['score'])
    if r['breakdown']['job_category']['score'] < 60:
        why.append('직무 %s' % r['breakdown']['job_category']['category'])
    print('| %d | %s | %s | %.1f | %.1f | %+.1f | %d | %s |' % (
        i + 1, r['company'], r['title'], m['match_pct'], r['match_pct'], r['delta'],
        new_rank[p], ', '.join(why) or '-'))

print()
print('########## C. 복구된 JD 23건 ##########')
for site in ('wanted', 'jobkorea'):
    print('--- %s ---' % site)
    for r in S:
        if r['site'] != site:
            continue
        e = C[r['path']]
        print('| %s | %s | %s | %s | %s | %s | %s |' % (
            r['file'], r['company'], r['title'], r['career_req'] or '-',
            ', '.join(e.get('salary_tags') or []) or (e.get('salary') or '-'),
            r.get('_recovery', 'FULL'), r['match_pct']))

print()
print('########## D. 노이즈 6건 ##########')
for r in S:
    if r.get('_noise'):
        print('| %s | %s | %s | %s | %.1f |' % (r['path'], r['company'], r['title'],
                                                r['_noise_reason'], r['match_pct']))
print()
print('########## E. 중복 11건 ##########')
for r in S:
    if r.get('_duplicate_of'):
        print('| %s | %s | %s | -> %s | %s |' % (r['path'], r['company'], r['title'],
                                                 r['_duplicate_of'], r['_duplicate_reason'][:110]))
print()
print('########## F. 하드게이트 ##########')
for r in S:
    for g in r.get('_hard_gate', []):
        print('| %s | %s | %s | %s | %s | %.1f |' % (r['path'], r['company'], g['type'],
                                                     g['severity'], g['detail'][:120], r['match_pct']))
print()
print('########## G. 고용형태 경고 ##########')
for r in S:
    if r.get('_employment_warning'):
        print('| %s | %s | %s | %s |' % (r['path'], r['company'], r['title'],
                                         r['_employment_warning'][:140]))
print()
print('########## H. 희소역량 매칭 ##########')
for r in S:
    for m in r.get('_rare_match', []):
        print('| %s | %s | %s | %s | %s | %s |' % (r['company'], r['title'][:40], m['skill'],
                                                   m['zone'], m['strength'], m['quote'][:120]))
print()
print('########## I. 지원 우선순위 후보 (유효 유니크, 하드게이트 제외, 점수순) ##########')
cand = [r for r in S if not r.get('_duplicate_of') and not r.get('_noise')
        and not any(g['type'] in ('education', 'military_service') for g in r.get('_hard_gate', []))]
cand.sort(key=lambda r: -r['match_pct'])
print('| # | 기업 | 포지션 | % | 연봉 시그널 | 경력요건 | 전형 | 희소역량 | 경고 |')
for i, r in enumerate(cand[:26]):
    rare = ','.join(sorted(set(m['skill'] for m in r.get('_rare_match', []))))
    print('| %d | %s | %s | %.1f | %s | %s | %s | %s | %s |' % (
        i + 1, r['company'], r['title'][:46], r['match_pct'],
        r['salary_signal'] or '-', r['career_req'] or '-',
        r['breakdown']['process_fit']['score'], rare or '-',
        (r.get('_employment_warning') or '')[:40] or '-'))

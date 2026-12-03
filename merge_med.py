# -*- coding: utf-8 -*-
"""예산 의료기관 후보 병합 — 카카오 + 네이버 (이름 정규화 + 좌표/지번)."""
import json, math, re, collections

K = json.load(open('work/naepo/yesan/raw/kakao_search.json', encoding='utf-8'))['places']
N = json.load(open('work/naepo/yesan/raw/naver_search.json', encoding='utf-8'))['items']

MEDCATS = ('약국', '치과', '한의원', '내과', '병원,의원', '정형외과', '정신건강의학과', '소아청소년과',
           '안과', '비뇨의학과', '외과', '가정의학과', '이비인후과', '산부인과', '마취통증의학과',
           '종합병원', '요양병원', '병원', '일반의원', '응급실', '통증클리닉', '재활의학과',
           '신경외과', '피부과', '신경과', '한방병원', '영상의학과')
DROP_NAVER = ('동물병원', '보건소', '보건지소', '치과용품,기기제조', '보청기', '요양원,요양센터',
              '장례식장', '병원부속시설', '공중전화', '기능성화장품', '방면정보', '응급실',
              '한약국,한약방', '약업사')
SUFFIX = re.compile(r'(의료법인|사회복지법인|\(주\)|주식회사)|의원$|병원$|치과$|한의원$|클리닉$|센터$|의료재단$')


def town(s):
    if '예산군 삽교읍' in s:
        return '삽교(내포)'
    if '예산군 예산읍' in s:
        return '예산읍'
    return None


def norm(s):
    s = re.sub(r'\s+', '', s)
    s = re.sub(r'\([^)]*\)', '', s)
    s = SUFFIX.sub('', s)
    return s


def dist(a, b, c, d):
    return math.hypot((a - c) * 111000, (b - d) * 88000)


kk = [p for p in K.values() if town(p['addr'] + ' ' + p['road']) and p['cat2'] in MEDCATS]
nn = [v for v in N.values() if town(v['addr'] + ' ' + v.get('road', ''))
      and any(c in v['cat'] for c in MEDCATS) and v['cat'] not in DROP_NAVER]

used = set()
rows = []
for p in kk:
    cand = []
    for v in nn:
        if v['id'] in used:
            continue
        same = norm(p['name']) == norm(v['name'])
        near = dist(p['lat'], p['lng'], v['lat'], v['lng']) < 900
        if same and near:
            cand.append((0, v))
        elif same:
            cand.append((1, v))
        elif near and (norm(p['name']) in norm(v['name']) or norm(v['name']) in norm(p['name'])):
            cand.append((2, v))
    cand.sort(key=lambda x: x[0])
    v = cand[0][1] if cand else None
    if v:
        used.add(v['id'])
    rows.append({'town': town(p['addr'] + ' ' + p['road']), 'k': p, 'n': v})

for v in nn:
    if v['id'] in used:
        continue
    rows.append({'town': town(v['addr'] + ' ' + v.get('road', '')), 'k': None, 'n': v})

print('merged rows', len(rows),
      collections.Counter((r['town'], 'both' if r['k'] and r['n'] else 'kakao' if r['k'] else 'naver') for r in rows))
for t in ('삽교(내포)', '예산읍'):
    print('\n#' * 3, t)
    rs = [r for r in rows if r['town'] == t]
    rs.sort(key=lambda r: ((r['n'] or {}).get('cat', '') or r['k']['cat2'], (r['k'] or r['n'])['name']))
    for r in rs:
        k, n = r['k'], r['n']
        nm = (k or n)['name']
        cat = (k['cat2'] if k else n['cat'])
        flag = 'both' if k and n else ('K' if k else 'N')
        rev = k['review'] if k else ''
        print(f'{flag:4s} {cat:10s} {nm:28s} {nm and ((k["addr"] if k else n["addr"])[:38])} rev={rev}')

json.dump(rows, open('work/naepo/yesan/raw/med_merged.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

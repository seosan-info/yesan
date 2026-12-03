# -*- coding: utf-8 -*-
"""예산 사이트 최종 수록 목록 확정 (카카오 후보 + 네이버 확인).

결과: work/naepo/yesan/raw/selected.json
"""
import json, re, collections

K = json.load(open('work/naepo/yesan/raw/kakao_search.json', encoding='utf-8'))['places']
NV = json.load(open('work/naepo/yesan/raw/naver_browser.json', encoding='utf-8'))


def town(p):
    a = p['addr'] + ' ' + p['road']
    if '예산군 삽교읍' in a:
        return '삽교(내포)'
    if '예산군 예산읍' in a:
        return '예산읍'
    return None


def norm(s):
    return re.sub(r'[\s\(\)\[\]\.,\-·・\'"~]', '', s or '')


NVBY = {'삽교(내포)': set(), '예산읍': set()}
for q, rows in NV.items():
    t = '삽교(내포)' if '삽교읍' in q else ('예산읍' if '예산읍' in q else None)
    if t:
        for nm, ad in rows:
            NVBY[t].add(norm(nm))


def naver_ok(p):
    t = town(p)
    if not t:
        return False
    k = norm(p['name'])
    if k in NVBY[t]:
        return True
    return False


sel = {'clinic': [], 'mart': [], 'food': [], 'park': []}

# ── 병의원·약국 ─────────────────────────────────────────────
rows = json.load(open('work/naepo/yesan/raw/med_merged.json', encoding='utf-8'))
DROP_ADDR = '삽교읍 두리 803-242'
for r in rows:
    k, n = r['k'], r['n']
    if k and n:
        if DROP_ADDR in k['addr']:
            continue
        if k['name'] in ('예산종합병원 응급실', '예산명지병원 스포츠재활센터'):
            continue
        if k['name'] == '예산정형외과' and '천변로' in k['road']:
            continue
        sel['clinic'].append(k['id'])
# 두 지도에서 모두 확인된 네이버 단독 후보 (개별 확인 완료)
for p in K.values():
    if p['name'] in ('이비뇨기과의원', '정비뇨기과의원') and town(p) == '예산읍':
        sel['clinic'].append(p['id'])

# ── 마트·시장·편의점 ────────────────────────────────────────
MART_OK = {
    '대형마트': '대형마트·슈퍼', '하나로마트': '대형마트·슈퍼', '슈퍼마켓': '동네마트·식자재',
    '시장': '전통시장', '식품판매': '동네마트·식자재', '편의점': '편의점',
}
BRAND = ('GS25', 'CU', '세븐일레븐', '이마트24', '씨스페이스')
for p in K.values():
    t = town(p)
    if not t or 'mart' not in p['topcat']:
        continue
    sub = MART_OK.get(p['cat2'])
    if not sub:
        continue
    if p['cat2'] == '편의점' and not any(b in p['name'] for b in BRAND):
        continue
    if p['cat2'] == '식품판매' and not any(x in p['name'] for x in ('정육', '청과', '수산', '농산', '식자재')):
        continue
    if p['cat2'] in ('대형마트', '하나로마트', '시장') or naver_ok(p):
        sel['mart'].append(p['id'])

# ── 맛집·카페 ───────────────────────────────────────────────
FOOD_CATS = {'한식': '한식', '국밥': '국밥·탕', '칼국수': '면·분식', '국수': '면·분식',
             '분식': '면·분식', '육류,고기': '고기·구이', '곱창,막창': '고기·구이',
             '갈비': '고기·구이', '족발,보쌈': '고기·구이', '닭요리': '닭·오리',
             '오리': '닭·오리', '삼계탕': '닭·오리', '중식': '중식', '중국요리': '중식',
             '일식': '일식·회', '초밥': '일식·회', '회': '일식·회', '해물,생선': '일식·회',
             '돈까스,우동': '일식·회', '양식': '양식·피자', '피자': '양식·피자',
             '치킨': '치킨', '카페': '카페·디저트', '커피전문점': '카페·디저트',
             '디저트카페': '카페·디저트', '제과,베이커리': '베이커리', '떡,한과': '베이커리',
             '호프,요리주점': '호프·주점'}
CAP = {'한식': 14, '국밥·탕': 7, '면·분식': 5, '고기·구이': 9, '닭·오리': 3, '중식': 5,
       '일식·회': 4, '양식·피자': 3, '치킨': 3, '카페·디저트': 10, '베이커리': 4, '호프·주점': 3}
bysub = collections.defaultdict(list)
for p in K.values():
    t = town(p)
    if not t or 'food' not in p['topcat']:
        continue
    sub = FOOD_CATS.get(p['cat2'])
    if not sub:
        continue
    if not naver_ok(p):
        continue
    bysub[(t, sub)].append(p)
for (t, sub), lst in bysub.items():
    lst.sort(key=lambda p: (-(p['review'] or 0), p['name']))
    take = [p for p in lst if (p['review'] or 0) >= 5][:CAP[sub]]
    if len(take) < 3:
        take = lst[:min(3, len(lst))]
    sel['food'] += [p['id'] for p in take]

# ── 공원·놀이터·키즈카페 ────────────────────────────────────
for p in K.values():
    t = town(p)
    if not t or 'play' not in p['topcat']:
        continue
    if p['cat2'] in ('공원', '도시근린공원', '놀이시설', '키즈카페'):
        if p['cat2'] == '키즈카페' or naver_ok(p):
            sel['park'].append(p['id'])

json.dump(sel, open('work/naepo/yesan/raw/selected.json', 'w', encoding='utf-8'), ensure_ascii=False)
for k, v in sel.items():
    print(k, len(v), collections.Counter(town(K[i]) for i in v))

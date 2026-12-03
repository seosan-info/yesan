# -*- coding: utf-8 -*-
"""예산 사이트 데이터 조립: 카카오 후보 + 네이버 확인 + 그룹/부제 매핑.

결과: work/naepo/yesan/raw/picked.json
"""
import json, math, re, collections

K = json.load(open('work/naepo/yesan/raw/kakao_search.json', encoding='utf-8'))['places']
NV = json.load(open('work/naepo/yesan/raw/naver_browser.json', encoding='utf-8'))
PANEL = json.load(open('work/naepo/yesan/raw/panel.json', encoding='utf-8'))

TOWN = ('삽교(내포)', '예산읍')


def town(p):
    a = p['addr'] + ' ' + p['road']
    if '예산군 삽교읍' in a:
        return '삽교(내포)'
    if '예산군 예산읍' in a:
        return '예산읍'
    return None


def norm(s):
    s = re.sub(r'\([^)]*\)', '', s or '')
    s = re.sub(r'\s+', '', s)
    s = re.sub(r'(주식회사|\(주\)|의원|병원|치과|한의원|클리닉|약국)$', '', s)
    return s


NVBY = {'삽교(내포)': {}, '예산읍': {}}
for q, rows in NV.items():
    t = '삽교(내포)' if '삽교읍' in q else ('예산읍' if '예산읍' in q else None)
    if not t:
        continue
    for nm, ad in rows:
        NVBY[t][norm(nm)] = (nm, ad)


def naver_hit(p):
    t = town(p)
    key = norm(p['name'])
    d = NVBY[t]
    if key in d:
        return d[key][0]
    if len(key) >= 4:
        for k2, v in d.items():
            if key in k2 or k2 in key:
                return v[0]
    return None


def hours_of(pid):
    return (PANEL.get(pid) or {}).get('open_hours')


def price_or_none(x):
    return x


def main():
    med_ids = json.load(open('work/naepo/yesan/raw/med_ids.json', encoding='utf-8'))
    rows = json.load(open('work/naepo/yesan/raw/med_merged.json', encoding='utf-8'))
    # 되돌아보고 제외할 항목 (두 지도 교차 확인 실패/중복/비의료)
    DROP = {'수정약국|충남 예산군 삽교읍 두리', '안재현정신과의원', '예산정형외과|천변로',
            '모두온의료재단', '수정원', '예산정신과의원', '대동약방', '명문약국', '삼성치과의원',
            '명성한의원', '예산종합병원 응급실', '예산명지병원 스포츠재활센터'}

    picked = {'med': [], 'food': [], 'mart': [], 'park': [], 'kids': []}
    mednames = []

    for r in rows:
        k, n = r['k'], r['n']
        if not (k and n):
            if n and n['name'] in ('이비뇨기과의원', '정비뇨기과의원') and r['town'] == '예산읍':
                mednames.append((n['name'], n['name'], n['addr']))
            continue
        nm = k['name']
        if nm in DROP:
            continue
        if k['addr'].endswith('두리 803-242'):
            continue
        mednames.append((nm, k['name'], k['addr']))

    # 마트·편의·시장
    MART_CAT = ('대형마트', '하나로마트', '슈퍼마켓', '시장', '식품판매', '편의점')
    for p in K.values():
        t = town(p)
        if not t or 'mart' not in p['topcat']:
            continue
        if p['cat2'] not in MART_CAT:
            continue
        if p['cat2'] == '편의점' and not any(b in p['name'] for b in ('GS25', 'CU', '세븐일레븐', '이마트24', '씨스페이스')):
            continue
        if p['cat2'] == '식품판매' and '정육' not in p['name'] and '청과' not in p['name'] and '수산' not in p['name']:
            continue
        picked['mart'].append(p['id'])

    # 카페·음식: 리뷰 순 상위
    FOOD_CATS = {'한식': '한식', '국밥': '국밥·탕', '칼국수': '면·분식', '국수': '면·분식',
                 '분식': '면·분식', '육류,고기': '고기·구이', '곱창,막창': '고기·구이',
                 '갈비': '고기·구이', '족발,보쌈': '고기·구이', '닭요리': '닭·오리',
                 '오리': '닭·오리', '삼계탕': '닭·오리', '중식': '중식', '중국요리': '중식',
                 '일식': '일식·회', '초밥': '일식·회', '회': '일식·회', '해물,생선': '일식·회',
                 '돈까스,우동': '일식·회', '양식': '양식·피자', '피자': '양식·피자',
                 '치킨': '치킨', '카페': '카페·디저트', '커피전문점': '카페·디저트',
                 '디저트카페': '카페·디저트', '제과,베이커리': '베이커리', '떡,한과': '베이커리',
                 '호프,요리주점': '호프·주점', '술집': '호프·주점', '한식뷔페': '한식'}
    # 다방·프랜차이즈 커피는 카페로
    CAP = {'한식': 16, '국밥·탕': 8, '면·분식': 6, '고기·구이': 10, '닭·오리': 4, '중식': 6,
           '일식·회': 5, '양식·피자': 4, '치킨': 4, '카페·디저트': 12, '베이커리': 5, '호프·주점': 4}
    bysub = collections.defaultdict(list)
    for p in K.values():
        t = town(p)
        if not t or 'food' not in p['topcat']:
            continue
        sub = FOOD_CATS.get(p['cat2'])
        if not sub:
            continue
        bysub[(t, sub)].append(p)
    for (t, sub), lst in sorted(bysub.items()):
        lst.sort(key=lambda p: (-(p['review'] or 0), p['name']))
        take = [p for p in lst if (p['review'] or 0) >= 5][:CAP[sub]]
        if len(take) < 3:
            take = lst[:min(3, len(lst))]
        picked['food'] += [p['id'] for p in take]

    # 공원·놀이터·키즈카페
    PARK_CAT = ('공원', '도시근린공원', '놀이시설')
    for p in K.values():
        t = town(p)
        if not t or 'play' not in p['topcat']:
            continue
        if p['cat2'] in PARK_CAT or p['cat2'] == '키즈카페':
            picked['park'].append(p['id'])

    json.dump(mednames, open('work/naepo/yesan/raw/med_names.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(picked, open('work/naepo/yesan/raw/picked.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    for k, v in picked.items():
        print(k, len(v))
    # 네이버 확인율
    for k in ('mart', 'food', 'park'):
        tot = hit = 0
        miss = []
        for pid in picked[k]:
            p = K[pid]
            tot += 1
            if naver_hit(p):
                hit += 1
            else:
                miss.append((p['name'], p['road']))
        print(f'  {k}: naver {hit}/{tot}')
        for m in miss[:12]:
            print('    miss', m)


if __name__ == '__main__':
    main()

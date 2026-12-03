# -*- coding: utf-8 -*-
"""예산 생활정보 사이트 DATA 조립 — 카카오·네이버 교차확인 결과 + 공식 자료.

결과: work/naepo/yesan/data.json
"""
import json, math, re, collections

BASE = 'work/naepo/yesan/raw/'
K = json.load(open(BASE + 'kakao_search.json', encoding='utf-8'))['places']
SEL = json.load(open(BASE + 'selected.json', encoding='utf-8'))
PANEL = json.load(open(BASE + 'panel.json', encoding='utf-8'))
DD = json.load(open(BASE + 'ddocdoc.json', encoding='utf-8'))
ATT = json.load(open(BASE + 'attractions.json', encoding='utf-8'))
BUS = json.load(open(BASE + 'bus_sapgyo.json', encoding='utf-8'))
NV = json.load(open(BASE + 'naver_browser.json', encoding='utf-8'))

TOWNS = ('삽교(내포)', '예산읍')


def town(p):
    a = p['addr'] + ' ' + p['road']
    if '예산군 삽교읍' in a:
        return '삽교(내포)'
    if '예산군 예산읍' in a:
        return '예산읍'
    return None


def e(s):
    return (s or '').replace('충남 ', '').replace('충청남도 ', '').strip()


def ri(p):
    """지번 표기: '삽교읍 목리' 형태로."""
    a = p['addr']
    m = re.search(r'예산군\s+(삽교읍|예산읍)\s+(\S+리)', a)
    return f'{m.group(1)} {m.group(2)}' if m else ''


def q(s):
    import urllib.parse
    return urllib.parse.quote(s)


def dist_km(a, b, c, d):
    R = 6371
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def parse_hours(pid):
    """카카오 panel open_hours → (표시문구, 야간여부, 휴일진료여부)."""
    oh = (PANEL.get(pid) or {}).get('open_hours')
    if not oh:
        return None, False, False
    groups = collections.OrderedDict()
    holiday = None
    night = False
    wk = oh.get('week_from_today') or {}
    for per in (wk.get('week_periods') or []):
        for day in (per.get('days') or []):
            label = (day.get('day_of_the_week_desc') or '')[:1]
            se = ((day.get('on_days') or {}).get('start_end_time_desc') or '').strip()
            if not se:
                continue
            if se in ('휴무', '정기휴무'):
                se = '휴무'
            groups.setdefault(se, []).append(label)
            if se != '휴무':
                m = re.search(r'~\s*(\d{2}):(\d{2})', se)
                if m and (int(m.group(1)) >= 20 or (int(m.group(1)) == 21)):
                    night = True
    hol = (oh.get('holiday') or {})
    if hol:
        se = ((hol.get('on_days') or {}).get('start_end_time_desc') or '').strip()
        if se:
            holiday = se
    order = ['월', '화', '수', '목', '금', '토', '일']
    parts = []
    for se, days in groups.items():
        days = [d for d in order if d in days]
        if not days:
            continue
        span = days[0] if len(days) == 1 else (days[0] + '~' + days[-1] if order.index(days[-1]) - order.index(days[0]) == len(days) - 1 else '·'.join(days))
        parts.append(f'{span} {se}')
    txt = ' · '.join(parts) if parts else None
    if holiday:
        txt = (txt + ' · ' if txt else '') + f'공휴일 {holiday}'
    has_holiday = bool(holiday) or ('일' in sum(groups.values(), []))
    return txt, night, has_holiday


SPEC_MAP = [
    ('소아청소년과', ('소아청소년과', '소아과')),
    ('이비인후과', ('이비인후과',)),
    ('산부인과', ('산부인과',)),
    ('정형외과·외과', ('정형외과', '신경외과', '외과', '성형외과')),
    ('안과', ('안과',)),
    ('피부과·비뇨기과', ('피부과', '비뇨기과', '비뇨의학과')),
    ('정신건강의학과', ('정신건강의학과', '정신과')),
    ('재활·통증', ('재활의학과', '마취통증', '통증클리닉', '통증의학과')),
    ('내과·가정의학과', ('내과', '가정의학과')),
    ('치과', ('치과',)),
    ('한의원·한방', ('한의원', '한방병원', '한방')),
]


def spec_of(p):
    c = p['cat2'] or ''
    nm = p['name']
    for label, keys in SPEC_MAP:
        if any(k in c for k in keys) or any(k in nm for k in keys if len(k) > 2):
            return label
    return '일반의원'


places = []
stat = collections.Counter()

# ── 병의원·약국 ────────────────────────────────────────────
for pid in SEL['clinic']:
    p = K[pid]
    t = town(p)
    is_pharm = p['cat2'] == '약국'
    hours, night, holiday = parse_hours(pid)
    nm = p['name']
    if is_pharm:
        g, sub = 'pharm', '약국'
    elif '병원' in nm and '의원' not in nm:
        g, sub = 'clinic', '종합병원·응급'
    else:
        g, sub = 'clinic', spec_of(p)
    dd = DD.get(pid) or {}
    ddtxt = dd.get('dd') or ''
    ddflag = True if ('가능' in ddtxt and '않' not in ddtxt) else (False if '않' in ddtxt else None)
    badges = []
    if night:
        badges.append({'k': 'night', 't': '야간진료', 's': ''})
    if holiday:
        badges.append({'k': 'holiday', 't': '일·공휴일 진료' if is_pharm else '공휴일 진료', 's': ''})
    if not is_pharm:
        if ddflag is True:
            badges.append({'k': 'ddocdoc', 't': '똑닥 가능', 's': ''})
        elif ddflag is False:
            badges.append({'k': 'off', 't': '똑닥 미지원', 's': ''})
        else:
            badges.append({'k': 'check', 't': '똑덕 정보 없음', 's': ''})
    road = p['road'] or e(p['addr'])
    ri_txt = ri(p)
    where = f'{road}, {ri_txt}'.strip(', ')
    rev = p.get('review') or 0
    if is_pharm:
        desc = f'{where}의 약국.'
    elif sub == '종합병원·응급':
        desc = f'{where}의 병원.'
    else:
        desc = f'{where}의 {p["cat2"] or "의원"}.'
    if hours:
        desc += f' 진료시간 {hours}.'
    if rev >= 10:
        desc += f' 카카오 리뷰 {rev}건.'
    tags = ' '.join([nm, p['cat2'] or '', sub, ri_txt, '예산', '병원 의원 약국'])
    ev = [{'type': 'kakao', 'detail': f"카카오맵 장소 {pid}"}, {'type': 'naver', 'detail': '네이버지도 검색 확인'}]
    places.append({
        'n': nm, 'g': g, 'sub': sub, 'addr': road, 'jibun': ri_txt, 'tel': p.get('tel') or '',
        'hours': hours, 'desc': desc, 'tags': tags, 'spec': [p['cat2']] if p['cat2'] else [],
        'badges': badges, 'naver': f'https://map.naver.com/p/search/{q(nm + " 예산")}',
        'kakao': f'https://place.map.kakao.com/{pid}', 'lat': p['lat'], 'lng': p['lng'],
        'cat': g, 'kakao_id': int(pid), 'evidence': ev, 'night': night, 'holiday': holiday,
        'town': t, 'features': [],
    })
    stat[('clinic', t)] += 1

# ── 마트·시장·편의점 ──────────────────────────────────────
MART_SUB = {'대형마트': '대형마트·슈퍼', '하나로마트': '대형마트·슈퍼', '슈퍼마켓': '동네마트·식자재',
            '시장': '전통시장', '식품판매': '동네마트·식자재', '편의점': '편의점'}
MART_G = {'대형마트·슈퍼': 'mart_big', '동네마트·식자재': 'mart_small',
          '전통시장': 'mart_market', '편의점': 'mart_cvs'}
for pid in SEL['mart']:
    p = K[pid]
    t = town(p)
    sub = MART_SUB[p['cat2']]
    road = p['road'] or e(p['addr'])
    ri_txt = ri(p)
    nm = p['name']
    hours, _, _ = parse_hours(pid)
    if sub == '전통시장':
        desc = f'{road} 일대의 전통시장.'
    elif sub == '편의점':
        desc = f'{road}의 {nm.split()[0] if nm else "편의점"}.'
    elif sub == '대형마트·슈퍼':
        desc = f'{road}의 마트.'
    else:
        desc = f'{road}의 동네 마트.'
    if hours:
        desc += f' 영업시간 {hours}.'
    places.append({
        'n': nm, 'g': MART_G[sub], 'sub': sub, 'addr': road, 'jibun': ri_txt, 'tel': p.get('tel') or '',
        'hours': hours, 'desc': desc, 'tags': ' '.join([nm, sub, ri_txt, '예산', '마트 편의점 시장']),
        'naver': f'https://map.naver.com/p/search/{q(nm + " 예산")}',
        'kakao': f'https://place.map.kakao.com/{pid}', 'lat': p['lat'], 'lng': p['lng'],
        'cat': 'mart', 'kakao_id': int(pid),
        'evidence': [{'type': 'kakao', 'detail': f'카카오맵 장소 {pid}'}, {'type': 'naver', 'detail': '네이버지도 검색 확인'}],
        'town': t, 'features': [],
    })
    stat[('mart', t)] += 1

# ── 맛집·카페 ─────────────────────────────────────────────
FOOD_CATS = {'한식': '한식', '국밥': '국밥·탕', '칼국수': '면·분식', '국수': '면·분식',
             '분식': '면·분식', '육류,고기': '고기·구이', '곱창,막창': '고기·구이',
             '갈비': '고기·구이', '족발,보쌈': '고기·구이', '닭요리': '닭·오리',
             '오리': '닭·오리', '삼계탕': '닭·오리', '중식': '중식', '중국요리': '중식',
             '일식': '일식·회', '초밥': '일식·회', '회': '일식·회', '해물,생선': '일식·회',
             '돈까스,우동': '일식·회', '양식': '양식·피자', '피자': '양식·피자',
             '치킨': '치킨', '카페': '카페·디저트', '커피전문점': '카페·디저트',
             '디저트카페': '카페·디저트', '제과,베이커리': '베이커리', '떡,한과': '베이커리',
             '호프,요리주점': '호프·주점'}
for pid in SEL['food']:
    p = K[pid]
    t = town(p)
    sub = FOOD_CATS.get(p['cat2'])
    if not sub:
        continue
    road = p['road'] or e(p['addr'])
    ri_txt = ri(p)
    nm = p['name']
    hours, _, _ = parse_hours(pid)
    rev = p.get('review') or 0
    kind = p['cat2']
    if sub == '카페·디저트':
        base = f'{road}의 카페.'
    elif sub == '베이커리':
        base = f'{road}의 빵집.'
    elif sub == '호프·주점':
        base = f'{road}의 호프·주점.'
    else:
        base = f'{road}의 {kind} 음식점.'
    desc = base + (f' 영업시간 {hours}.' if hours else '') + (f' 카카오 리뷰 {rev}건.' if rev >= 10 else '')
    places.append({
        'n': nm, 'g': 'food', 'sub': sub, 'addr': road, 'jibun': ri_txt, 'tel': p.get('tel') or '',
        'hours': hours, 'desc': desc, 'tags': ' '.join([nm, kind or '', sub, ri_txt, '예산', '맛집 카페 음식점']),
        'naver': f'https://map.naver.com/p/search/{q(nm + " 예산")}',
        'kakao': f'https://place.map.kakao.com/{pid}', 'lat': p['lat'], 'lng': p['lng'],
        'cat': 'food', 'kakao_id': int(pid),
        'evidence': [{'type': 'kakao', 'detail': f'카카오맵 장소 {pid} · 리뷰 {rev}건'}, {'type': 'naver', 'detail': '네이버지도 검색 확인'}],
        'town': t, 'features': [], 'review': rev,
    })
    stat[('food', t)] += 1

# ── 공원·놀이터·키즈카페 ───────────────────────────────────
parks = []
for pid in SEL['park']:
    p = K[pid]
    t = town(p)
    road = p['road'] or e(p['addr'])
    ri_txt = ri(p)
    nm = p['name']
    hours, _, _ = parse_hours(pid)
    if p['cat2'] == '키즈카페':
        g, sub = 'park_kids', '키즈카페'
        desc = f'{road}의 키즈카페.'
    else:
        g, sub = 'park_play', '놀이터·공원'
        desc = f'{road}의 공원.'
    if hours:
        desc += f' 운영시간 {hours}.'
    parks.append({
        'n': nm, 'g': g, 'sub': sub, 'addr': road, 'jibun': ri_txt, 'tel': p.get('tel') or '',
        'hours': hours, 'fee': '무료' if g == 'park_play' else None, 'desc': desc,
        'features': [], 'tags': ' '.join([nm, sub, ri_txt, '예산', '공원 놀이터 키즈카페']),
        'naver': f'https://map.naver.com/p/search/{q(nm + " 예산")}',
        'kakao': f'https://place.map.kakao.com/{pid}', 'lat': p['lat'], 'lng': p['lng'],
        'cat': 'park', 'evidence': [{'type': 'kakao', 'detail': f'카카오맵 장소 {pid}'},
                                    {'type': 'naver', 'detail': '네이버지도 검색 확인'}],
        'town': t,
    })
    stat[('park', t)] += 1

json.dump({'places': places, 'parks': parks}, open('work/naepo/yesan/data_base.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('places', len(places), 'parks', len(parks))
for k, v in sorted(stat.items()):
    print(' ', k, v)

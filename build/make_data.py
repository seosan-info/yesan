# -*- coding: utf-8 -*-
"""예산 생활정보 — seosancity 기준 DATA 조립.

입력
  work/yesan/data.json                 (기존 검증 데이터: 병의원·약국 103, 마트 26, 공원 22, 나들이 16, 축제 4, 버스 38)
  work/yesan/raw/panel.json            (카카오 place panel: 요일별 영업시간)
  work/yesan/build/fit.json            (운동·체육 수집·교차확인 결과)
  work/yesan/build/deal_stores.json    (브랜드별 예산군 매장 확인 결과)
  work/../seosancity/index.html        (브랜드 이벤트 원자료 — deals)
출력
  work/yesan/build/data_yesan.json
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.join(HERE, '..')
WS = os.path.join(WY, '..', '..')
SRC_HTML = os.path.join(WY, '..', 'seosancity', 'index.html')
WD = {'월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6, '일': 0}


def jload(p):
    return json.load(open(p, encoding='utf-8'))


def hx_from_oh(oh):
    if not oh:
        return None
    per = (oh.get('all') or {}).get('periods')
    src = []
    if per:
        for pd in per:
            for d in (pd.get('days') or []):
                src.append((d.get('day_of_the_week'), d.get('on_days')))
    else:
        for pd in ((oh.get('week_from_today') or {}).get('week_periods') or []):
            for d in (pd.get('days') or []):
                src.append(((d.get('day_of_the_week_desc') or '')[:1], d.get('on_days')))
    table = {}
    for day, on in src:
        w = WD.get(day)
        if w is None:
            continue
        table.setdefault(w, set())
        desc = ((on or {}).get('start_end_time_desc') or '').strip()
        m = re.match(r'^(\d{1,2}):(\d{2})\s*~\s*(\d{1,2}):(\d{2})$', desc)
        if not m:
            continue
        table[w].add((f'{int(m.group(1)):02d}:{m.group(2)}', f'{int(m.group(3)):02d}:{m.group(4)}'))
    if not table:
        return None
    if len(table) == 7 and all(v == {('00:00', '24:00')} for v in table.values()):
        return 'always'
    groups = {}
    for w, spans in table.items():
        groups.setdefault(tuple(sorted(spans)), []).append(w)
    parts = []
    for spans, wds in groups.items():
        if not spans:
            continue
        wds.sort()
        runs, cur = [], [wds[0]]
        for w in wds[1:]:
            if w == cur[-1] + 1:
                cur.append(w)
            else:
                runs.append(cur); cur = [w]
        runs.append(cur)
        lab = ','.join(f'{r[0]}' if len(r) == 1 else f'{r[0]}-{r[-1]}' for r in runs)
        for s, e in spans:
            if s != e:
                parts.append(f'{lab} {s}-{e}')
    return '; '.join(parts) or None


def day_tokens(tok):
    """'월·목·금', '토~일', '매일', '월~금' → [1,4,5]"""
    tok = tok.strip()
    if not tok:
        return []
    if tok in ('매일', '월~일', '연중무휴'):
        return [0, 1, 2, 3, 4, 5, 6]
    out = []
    for part in re.split(r'[·,]', tok):
        part = part.strip()
        if not part:
            continue
        m = re.match(r'^([월화수목금토일])\s*~\s*([월화수목금토일])$', part)
        if m:
            a, b = WD[m.group(1)], WD[m.group(2)]
            i = a
            while True:
                out.append(i)
                if i == b:
                    break
                i = (i + 1) % 7
            continue
        for ch in part:
            if ch in WD:
                out.append(WD[ch])
    return sorted(set(out))


def hx_from_text(text):
    """'월·목·금 09:00 ~ 19:00 · 토~일 09:00 ~ 16:00' → hx"""
    if not text:
        return None
    if '24시간' in text:
        return 'always'
    segs = []
    for chunk in re.split(r'\s*·\s*', text):
        m = re.match(r'^(.*?)\s*(\d{1,2}):(\d{2})\s*[~-]\s*(\d{1,2}):(\d{2})', chunk.strip())
        if not m:
            continue
        days = day_tokens(m.group(1))
        if not days:
            continue
        s = f'{int(m.group(2)):02d}:{m.group(3)}'
        e = f'{int(m.group(4)):02d}:{m.group(5)}'
        if s == e:
            continue
        dlab = []
        # 연속 요일 묶기
        runs, cur = [], [days[0]]
        for d in days[1:]:
            if d == cur[-1] + 1:
                cur.append(d)
            else:
                runs.append(cur); cur = [d]
        runs.append(cur)
        dlab = ','.join(f'{r[0]}' if len(r) == 1 else f'{r[0]}-{r[-1]}' for r in runs)
        segs.append(f'{dlab} {s}-{e}')
    return '; '.join(segs) or None


def lessons_hours(text):
    return text


def fix_jibun(j):
    j = (j or '').strip()
    j = re.sub(r'^(충청남도|충남)\s*예산군\s*', '', j)
    return j


def short_hours(hx):
    if not hx:
        return None
    if hx == 'always':
        return '24시간'
    names = {0: '일', 1: '월', 2: '화', 3: '수', 4: '목', 5: '금', 6: '토'}
    out = []
    for seg in hx.split(';'):
        m = re.match(r'^([0-6](?:-[0-6])?(?:,[0-6](?:-[0-6])?)*) (\d{2}:\d{2})-(\d{2}:\d{2})$', seg.strip())
        if not m:
            continue
        dlab = []
        for r in m.group(1).split(','):
            if '-' in r:
                a, b = r.split('-')[:2]
                dlab.append(f'{names[int(a)]}~{names[int(b)]}')
            else:
                dlab.append(names[int(r)])
        out.append('·'.join(dlab) + f' {m.group(2)}~{m.group(3)}')
    return ' · '.join(out) if out else None


CVS_RE = re.compile(r'^(GS25|CU|세븐일레븐|이마트24|로컬편의점)')


def build():
    d = jload(os.path.join(WY, 'data.json'))
    panel = jload(os.path.join(WY, 'raw', 'panel.json'))
    fit = jload(os.path.join(HERE, 'fit.json'))
    dst = jload(os.path.join(HERE, 'deal_stores.json'))
    src = open(SRC_HTML, encoding='utf-8').read()
    i = src.index('const DATA = ')
    j = src.index('\n', i)
    sc = json.loads(src[i + len('const DATA = '):j].rstrip(' ;'))
    brand_src = {b['id']: b for b in sc['deals']['brands']}

    places = []
    for p in d['places']:
        g = p['g']
        sub = p.get('sub')
        if CVS_RE.match(p['n']):
            g, sub = 'mart_cvs', '편의점'
        if g == 'mart_market':
            sub = '전통시장'
        kak = str(p.get('kakao_id') or '')
        hx = hx_from_oh((panel.get(kak) or {}).get('open_hours')) or hx_from_text(p.get('hours'))
        badges = [b for b in (p.get('badges') or [])
                  if b.get('k') not in ('off', 'check') and '똑' not in (b.get('t') or '')]
        q = {
            'n': p['n'], 'g': g, 'sub': sub, 'addr': p['addr'],
            'jibun': fix_jibun(p.get('jibun')), 'tel': p.get('tel') or '',
            'hours': p.get('hours'), 'desc': p['desc'], 'tags': p.get('tags', ''),
            'specs': p.get('spec') or [], 'badges': badges,
            'naver': p.get('naver'), 'kakao': p.get('kakao'),
            'lat': p.get('lat'), 'lng': p.get('lng'), 'cat': p['cat'],
            'kakao_id': p.get('kakao_id'), 'evidence': p.get('evidence') or [],
            'features': p.get('features') or [], 'hours_note': None,
            'naver_id': None, 'town': p.get('town'),
            'night': p.get('night'), 'holiday': p.get('holiday'),
        }
        if hx:
            q['hx'] = hx
        places.append(q)

    # 같은 주소·같은 전화가 두 이름으로 올라온 중복 정리 (2026-12-05 재점검)
    #  · 현대슈퍼 / 현대할인마트 신례원점: 창신로 53, 041-334-3823 으로 동일.
    #    네이버지도에 '현대할인마트 신례원점'(리뷰 218)이 영업 중으로 남아 있고
    #    구글 지도는 '현대슈퍼'를 폐업으로 표시해 옛 이름 쪽을 뺀다.
    DROP_NAMES = {'현대슈퍼'}
    _seen = {}
    _clean = []
    for p in places:
        key = (re.sub(r'\s+', '', p.get('addr') or ''), re.sub(r'\D', '', p.get('tel') or ''))
        if p['n'] in DROP_NAMES:
            continue
        if key[1] and key in _seen:
            continue
        _seen[key] = p['n']
        _clean.append(p)
    places = _clean

    parks = []
    for p in d['parks']:
        parks.append({
            'n': p['n'], 'g': p['g'], 'sub': p.get('sub'), 'addr': p['addr'],
            'jibun': fix_jibun(p.get('jibun')), 'tel': p.get('tel') or '',
            'hours': p.get('hours'), 'fee': p.get('fee') or '무료',
            'desc': p['desc'], 'features': p.get('features') or [],
            'tags': p.get('tags', ''), 'naver': p.get('naver'), 'kakao': p.get('kakao'),
            'lat': p.get('lat'), 'lng': p.get('lng'), 'cat': 'park',
            'evidence': p.get('evidence') or [], 'town': p.get('town'),
        })

    places.extend(parks)
    parks_out = []

    kids = []
    for k in d['kids']:
        kids.append({
            'n': k['n'], 'region': k.get('region'), 'band': k.get('band'),
            'age': k.get('age'), 'fee': k.get('fee'), 'hours': k.get('hours'),
            'desc': k['desc'], 'kakao': k.get('kakao'), 'naver': k.get('naver'),
            'cat': 'kids', 'origin': k.get('origin'), 'indoor': bool(k.get('indoor')),
            'kind': k.get('kind'), 'src': k.get('src'), 'lat': k.get('lat'), 'lng': k.get('lng'),
            'min': k.get('min'), 'km': k.get('km'), 'drive_from': k.get('drive_from'),
            'tags': k.get('tags', ''), 'town': k.get('town') or ('예산읍' if k.get('band') == '예산' else None),
        })

    TL = {'겨울 볼거리': '공연', '축제': '축제·행사', '공연·체험': '체험·프로그램', '리조트 행사': '축제·행사'}
    events = []
    for e in d['events']:
        q = dict(e)
        q['tlabel'] = TL.get(e.get('tlabel'), e.get('tlabel'))
        if q['tlabel'] == '공연':
            q['kind'] = 'perf'
        events.append(q)
    # 운동·체육
    DROP_FIT = {'한국권투연맹', '산성리어린이공원 물놀이장', '발연리어린이공원 물놀이장'}
    for p in fit:
        if not p.get('naver') or p['n'] in DROP_FIT:
            continue
        nm = p['n']
        nv = p['naver']
        if nm.startswith('아이원') and '의향로' not in p['addr']:
            continue
        if nm.startswith('시에스타'):
            continue
        name = {'베어짐 예산점': '베어짐 헬스&PT', 'KBF복싱클럽': '케이비에프 복싱클럽',
                '골프존파크 예산홀인원스크린점': '골프존파크 예산 홀인원스크린',
                '스카이실내골프연습장': '스카이스크린골프존', '아이원': '아이원스포츠클럽',
                '서오헬스': '서오헬스클럽'}.get(nm, nm)
        sub = {'fit_public': {'예산윤봉길체육관': '공공체육·수영', '예지원 야외수영장': '공공체육·수영',
                              '예산학생수영장': '공공체육·수영', '삽교국민체육센터': '공공체육·수영',
                              '송산리주민체육관': '공공체육·수영', '매헌1체육관': '공공체육·수영',
                              '매헌2체육관': '공공체육·수영', '무한천체육공원 파크골프장': '골프',
                              '프렌즈스크린 예산점': '골프'}.get(nm, '공공체육·수영'),
               'fit_golf': '골프', 'fit_yoga': '요가·필라테스', 'fit_martial': '태권도·무예',
               'fit_gym': '헬스·PT'}[p['g']]
        if nm == '무한천체육공원 파크골프장':
            sub = '골프'
        addr = nv['addr'] if nv and nv.get('addr') else p['addr']
        if len(addr.split()) <= 3:
            addr = p['addr']
        if nm == '리치코리아 휘트니스':
            sub = '헬스·PT'
        hours = short_hours(p.get('hx')) or p.get('hours')
        jib = (p.get('jibun_addr') or '').strip()
        road = ''
        m = re.search(r'예산군\s+\S+\s+(\S+로\S*|\S+길\S*)', p['addr'])
        if m:
            road = m.group(1)
        loc = re.sub(r'^충\w* ?예산군\s*', '', jib)
        loc = ' '.join(loc.split()[:3]) if loc else (road or p['town'])
        label = {'fit_public': '공공 체육시설', 'fit_golf': '골프 연습 시설',
                 'fit_yoga': '요가·필라테스 스튜디오', 'fit_martial': '무예·격투 수련관',
                 'fit_gym': '헬스장'}[p['g']]
        tail = {'fit_public': ' 프로그램·대관 일정은 시설로 확인하세요.',
                'fit_golf': ' 타석 예약 상황은 전화로 확인하는 편이 좋습니다.',
                'fit_yoga': ' 수업 시간표는 매장에 문의하세요.',
                'fit_martial': ' 체험 수업 여부는 도장으로 문의하세요.',
                'fit_gym': ' 일일권·회원권 요금은 매장에 문의하세요.'}[p['g']]
        review = p.get('reviews') or 0
        desc = f'{loc}의 {label}입니다. ' + (f'{hours} 운영합니다.' if hours else '운영 시간은 매장에 문의하세요.')
        if p['g'] == 'fit_gym' and review >= 10:
            desc += f' 카카오맵 리뷰 {review}건이 쌓인 곳입니다.'
        if hours or p['g'] in ('fit_public', 'fit_golf'):
            desc += tail
        q = {
            'n': name, 'g': p['g'], 'sub': sub, 'addr': addr, 'desc': desc, 'town_label': p['town'],
            'jibun': fix_jibun(p.get('jibun_addr', '')), 'tel': p.get('tel') or (nv or {}).get('tel') or '',
            'hours': hours, 'tags': '',
            'specs': [], 'badges': [], 'naver': p.get('naver_url') or (
                'https://map.naver.com/p/search/' + __import__('urllib.parse', fromlist=['quote']).quote(name + ' 예산')),
            'kakao': p.get('kakao') or ('https://place.map.kakao.com/' + str(p['id'])),
            'lat': p.get('lat'), 'lng': p.get('lng'), 'cat': 'fit',
            'kakao_id': int(p['id']) if str(p['id']).isdigit() else p['id'],
            'evidence': [{'type': 'kakao', 'detail': '카카오맵 장소 ' + str(p['id'])},
                         {'type': 'naver', 'detail': '네이버지도 검색 확인'}],
            'features': [], 'hours_note': p.get('hours_desc'), 'naver_id': None,
            'town': p['town'], 'reviews': p.get('reviews') or 0,
        }
        if p.get('hx'):
            q['hx'] = p['hx']
        places.append(q)

    # 내주변할인
    deals_brands = []
    for bid, v in dst.items():
        if not v['stores'] or bid == 'emart':
            continue
        b = brand_src.get(bid)
        if not b:
            continue
        stores = [s for s in v['stores'] if 'ATM' not in s['n'] and not s['n'].startswith('동행복권판매점')]
        if not stores:
            continue
        stores.sort(key=lambda s: (s['town'] != '예산읍', s['n']))
        for s in stores:
            s['hours'] = s.get('hours') or '매장 문의'
        n = len(stores)
        areas = '예산읍' if all(s['town'] == '예산읍' for s in stores) else ('삽교읍' if all(s['town'] == '삽교(내포)' for s in stores) else '예산읍·삽교읍')
        desc = re.sub(r'^서산 시내권 [^.]*?\.\s*', '', b.get('desc', '')).strip()
        # 서산 시내권 매장 사정이 붙어 온 문구는 예산에 맞지 않아 뺀다 (2026-12-05 재점검)
        desc = desc.replace('※목요일 1+1 행사 제외 매장(성연 테크노밸리점만 온라인 1+1 진행). ', '')
        if not desc:
            desc = b.get('desc', '')
        nb = dict(b)
        ev2 = []
        # 원자료에서 이미 404가 난 공식 링크 교체 (2026-12-05 실 클릭 확인)
        URL_FIX = {
            'https://order.banolimpizza.com/event': 'https://order.banolimpizza.com/event/list?eventStatus=ongoing',
        }
        for e in (b.get('events') or []):
            e = dict(e)
            e['d'] = (e.get('d') or '').replace('(서산점·서산테크노밸리점 포함)', '(예산점 포함)')
            e['u'] = URL_FIX.get(e.get('u'), e.get('u'))
            ev2.append(e)
        nb['events'] = ev2
        # 오늘(2026-12-05) 기준으로 이벤트가 끝난 브랜드는 '이벤트 중'에서 뺀다
        def ev_dates(w):
            w = w or ''
            out = []
            for y, mo, d2 in re.findall(r'(\d{4})\.(\d{1,2})\.(\d{1,2})', w):
                out.append((int(y), int(mo), int(d2)))
            w2 = re.sub(r'\d{4}\.\d{1,2}\.\d{1,2}', ' ', w)
            for mo, d2 in re.findall(r'(?<![\d.])(\d{1,2})\.(\d{1,2})(?!\d)', w2):
                out.append((2026, int(mo), int(d2)))
            return out
        ends = []
        for e in (nb.get('events') or []):
            ends.extend(ev_dates(e.get('w')))
        nb['live'] = bool(ends) and max(ends) >= (2026, 12, 5)
        if not nb['live'] and (nb.get('events')):
            nb['note'] = ((nb.get('note') or '') + ' 12월 이벤트는 기간이 지나 지난 혜택으로 표시합니다.').strip()
        nb['stores'] = [{
            'n': s['n'], 'addr': s['addr'], 'full': s['addr'], 'hours': s['hours'],
            'tel': s['tel'], 'lat': s['lat'], 'lng': s['lng'],
            'kakao': s['kakao'], 'naver': s['naver'], 'town': s['town'],
        } for s in stores]
        nb['desc'] = f'{areas} {n}곳. {desc}'
        nb['note'] = (b.get('note') or '')
        nb['city'] = '예산'
        deals_brands.append(nb)

    meta = {
        'n_all': len(places) + len(parks) + len(kids),
        'n_place': len([p for p in places if p['cat'] != 'kids']),
        'n_kid': len(kids),
        'n_park': len(parks),
        'n_event': len(events),
        'n_deal': len(deals_brands),
        'months': ['2026-12', '2027-01', '2027-02'],
        'updated': '2026-12-05',
    }
    data = {'places': places, 'parks': parks_out, 'kids': kids, 'events': events,
            'deals': {'brands': deals_brands, 'updated': '2026-12-05'}, 'meta': meta}
    json.dump(data, open(os.path.join(HERE, 'data_yesan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('places', len(places), 'parks', len(parks_out), 'kids', len(kids),
          'events', len(events), 'deals', len(deals_brands))
    # 점검
    print('fit', sum(1 for p in places if p['cat'] == 'fit'),
          'with hx', sum(1 for p in places if p.get('hx')),
          '/', len(places))
    import collections
    print(collections.Counter((p['cat'], p['g']) for p in places))


if __name__ == '__main__':
    build()

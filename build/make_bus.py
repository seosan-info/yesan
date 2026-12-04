# -*- coding: utf-8 -*-
"""예산 버스 자료 정리 — 농어촌버스 38노선 · 시외 5 · 기차 · 정류장(지도용).

정류장 좌표는 네이버지도 검색으로 확인한 값만 넣는다(2026-12-05).
출력: work/yesan/build/bus_yesan.json
"""
import json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(WY, '..', 'seosan_city', 'naver'))
import nv_map as NV

STOP_QUERIES = [
    ('예산종합터미널', '예산종합버스터미널', '예산읍 금오대로 35-14'),
    ('쌍송정류장', '쌍송 정류장 예산', '예산읍 예산로 243-1'),
    ('예산역', '예산역', '예산읍 역전로 83'),
    ('삽교역', '삽교역', '삽교읍 삽교역로 101-14'),
    ('내포신도시고속시외정류소', '내포신도시고속시외버스정류소', '삽교읍 목리'),
    ('신례원정류소', '신례원정류소', '예산읍 신례원리 253-8'),
    ('덕산스파정류소', '덕산스파정류소', '덕산면 사동리 88-19'),
    ('예산군청', '예산군청', '예산읍 군청로 22'),
    ('삽교읍행정복지센터', '삽교읍사무소', '삽교읍 두리3길 33'),
]


def find_stop(label, q, addr_hint):
    try:
        items = re.findall(NV.ITEM, NV.search(q))
    except Exception:
        items = []
    for it in items:
        nm = NV._unesc(it[1])
        addr = NV._unesc(it[4] or it[3])
        lat, lng = float(it[6]), float(it[7])
        if label in nm or nm in label or ('정류' in nm and label.replace('정류장', '') in nm):
            return {'name': label, 'naver_name': nm, 'no': '', 'addr': addr,
                    'lat': lat, 'lng': lng, 'naver_id': it[0]}
    if items:
        it = items[0]
        return {'name': label, 'naver_name': NV._unesc(it[1]), 'no': '',
                'addr': NV._unesc(it[4] or it[3]), 'lat': float(it[6]), 'lng': float(it[7]),
                'naver_id': it[0]}
    return {'name': label, 'naver_name': '', 'no': '', 'addr': addr_hint,
            'lat': None, 'lng': None, 'naver_id': None}


def parse_times(s):
    out = []
    for part in re.split(r'\s*·\s*', s or ''):
        part = part.strip()
        m = re.match(r'^(\d{1,2}:\d{2})(?:\s*\((.*?)\))?', part)
        if m:
            ann = (m.group(2) or '').strip()
            if re.search(r'\d+\s*일\s*\d+\s*회', ann):
                ann = ''
            out.append([m.group(1), ann])
    return out


def main():
    d = json.load(open(os.path.join(WY, 'data.json'), encoding='utf-8'))
    b = d['bus']
    # TAGO(국토교통부) 예산군 정류장 ID — 2026-12-05 실호출(BusSttnInfoInqireService, cityCode 34370)로
    # 이름·좌표가 50~300m 안에서 맞는 정류장만 골랐다. 정류장 모달의 실시간 도착에 쓴다.
    TAGO_STOPS = {
        '예산종합터미널': ['CNB298001003', 'CNB298000809'],
        '쌍송정류장': ['CNB298001231', 'CNB298000569'],          # TAGO 이름 '쌍송배기'
        '예산역': ['CNB298001100', 'CNB298000582', 'CNB298000255'],
        '삽교역': ['CNB298000538'],
        '내포신도시고속시외정류소': ['CNB298000029', 'CNB297000040'],
        '신례원정류소': ['CNB298001218'],                          # TAGO 이름 '신례원터미널'
        '덕산스파정류소': ['CNB298000192', 'CNB298000829'],        # TAGO 이름 '스파캐슬'
        '예산군청': ['CNB298000992', 'CNB298000660'],
        '삽교읍행정복지센터': ['CNB298000301', 'CNB298000665'],    # TAGO 이름 '삽교읍'
    }
    stops = []
    for label, q, hint in STOP_QUERIES:
        s = find_stop(label, q, hint)
        s['tago'] = TAGO_STOPS.get(label, [])
        print(label, '->', s['naver_name'], s['lat'], s['lng'], flush=True)
        stops.append(s)
        time.sleep(0.25)

    city = []
    for r in b['city_routes']:
        times = sorted(set(x.zfill(5) if re.match(r'^\d:\d{2}$', x) else x for x in r['times']))
        city.append({'no': r['no'], 'dest': r['dest'], 'times': times,
                     'first': times[0] if times else '', 'last': times[-1] if times else ''})

    inter = []
    for i, r in enumerate(b['inter']):
        times = parse_times(r['times'])
        cnt = re.search(r'1일\s*\d+회', r['times'])
        n_decl = int(re.search(r'\d+', cnt.group(0)).group(0)) if cnt else 0
        inter.append({
            'id': 'inter-' + str(i + 1), 'dest': r['dest'], 'kind': r['kind'],
            'fare': '', 'dur': r.get('dur') or '',
            'dirs': [{'d': '', 'p': '', 't': times}],
            'times': [t[0] for t in times],
            'book': 'bustago', 'srch': r['dest'],
            'note': (cnt.group(0) if cnt else '') + (' · 예산종합터미널 출발' if True else ''),
            # 확인한 시각이 하루 운행 편수보다 적으면 '하루 N회'라고 단정하지 않는다
            'partial': bool(n_decl and len(times) < n_decl),
        })
    tr = b['train']
    for i, r in enumerate(tr['rows']):
        inter.append({
            'id': 'train-' + str(i + 1), 'dest': r['from'], 'kind': '기차',
            'fare': r.get('fare') or '', 'dur': r.get('dur') or '',
            'dirs': [{'d': '', 'p': '', 't': [[r.get('first', ''), '첫차'], [r.get('last', ''), '막차']]}],
            'times': [r.get('first', ''), r.get('last', '')],
            'book': 'korail', 'srch': r['from'],
            'note': f"{r.get('count', '')} · {tr.get('note', '')[:60]}",
        })

    out = {'city': city, 'stops': stops, 'inter': inter,
           'term': {'name': '예산종합버스터미널', 'addr': '충남 예산군 예산읍 금오대로 35-14',
                    'tel': '041-333-2921', 'date': '2026. 12. 5.'},
           'note_city': b.get('city_note'), 'src_city': b.get('city_src'),
           'src_inter': b.get('inter_src'), 'src_train': tr.get('src')}
    json.dump(out, open(os.path.join(HERE, 'bus_yesan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('city', len(city), 'inter', len(inter), 'stops', len([s for s in stops if s['lat']]))


if __name__ == '__main__':
    main()

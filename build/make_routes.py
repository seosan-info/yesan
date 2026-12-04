# -*- coding: utf-8 -*-
"""예산 농어촌버스 노선도(routes.json) 생성 — TAGO 예산군(34370).

  python3 build/make_routes.py     # build/bus_yesan.json 의 38개 노선 → ../routes.json

Worker(seosan-bus.aitalk-private.workers.dev)는 경로(path=)만 중계하므로
  · getRouteNoList  &cityCode=34370&routeNo=N  → routeid 목록
  · getRouteAcctoThrghSttnList &cityCode=34370&routeId=… → 정류장 순서
를 직접 부른다. 한 노선번호에 방향별 routeid가 2개 오면 각각을 코스(cs)로 담는다.
"""
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..'))
API = 'https://seosan-bus.aitalk-private.workers.dev/?path='
CITY = '34370'
OUT = os.path.join(WY, 'routes.json')

B = json.load(open(os.path.join(HERE, 'bus_yesan.json'), encoding='utf-8'))
NOS = [str(r['no']) for r in B['city']]


def get(path, **kw):
    q = urllib.parse.urlencode({'cityCode': CITY, **kw})
    url = API + path + '&' + q + '&_=' + str(int(time.time() * 1000))
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (yesan-site build)'})
            with urllib.request.urlopen(req, timeout=25) as r:
                j = json.loads(r.read().decode('utf-8'))
            it = j.get('response', {}).get('body', {}).get('items')
            if isinstance(it, dict):
                it = it.get('item')
            if not it:
                return []
            return [x for x in (it if isinstance(it, list) else [it]) if isinstance(x, dict)]
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return []


routes, missing = [], []
for no in NOS:
    cands = [c for c in get('BusRouteInfoInqireService/getRouteNoList', routeNo=no, numOfRows=30)
             if str(c.get('routeno')).strip() == no]
    if not cands:
        missing.append(no)
        print('no route', no)
        continue
    cs = []
    for c in cands[:4]:
        rid = c.get('routeid')
        stops = get('BusRouteInfoInqireService/getRouteAcctoThrghSttnList', routeId=rid, numOfRows=300)
        stops.sort(key=lambda x: int(x.get('nodeord') or 0))
        pts = [[str(s.get('nodenm') or '').strip(), str(s.get('nodenm') or '').strip(),
                str(s.get('nodeid') or ''),
                round(float(s.get('gpslati')), 6) if s.get('gpslati') else None,
                round(float(s.get('gpslong')), 6) if s.get('gpslong') else None] for s in stops]
        pts = [p for p in pts if p[3] is not None and p[4] is not None]
        if len(pts) < 2:
            continue
        cs.append({'f': pts[0][0], 't': pts[-1][0],
                   'shape': 'oneway' if str(c.get('updowncd')) != '0' else 'loop',
                   'stops': [[p[0], p[2], p[3], p[4]] for p in pts]})
        time.sleep(0.25)
    if not cs:
        missing.append(no)
        print('no stops', no)
        continue
    routes.append({
        'no': no,
        'type': cands[0].get('routetp') or '농어촌버스',
        'k': 'https://map.kakao.com/?q=' + urllib.parse.quote(no + '번버스 예산'),
        'ko': [no + ' ' + cs[0]['f'] + '→' + cs[0]['t']],
        'cs': cs,
    })
    print(no, len(cs), '코스', sum(len(x['stops']) for x in cs), '정류장')

json.dump({'updated': '2026-12-05',
           'source': 'TAGO 국가대중교통정보센터 예산군(34370) · 카카오맵 버스노선',
           'routes': routes},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('written', OUT, len(routes), 'routes · missing', missing)

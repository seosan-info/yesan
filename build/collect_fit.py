# -*- coding: utf-8 -*-
"""예산군 삽교읍·예산읍 운동·체육 시설 수집 — 카카오맵 검색 + 네이버지도 교차확인.

결과: work/yesan/build/fit_raw.json (수집·검증 원자료)
"""
import json, os, re, subprocess, sys, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fit_raw.json')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'seosan_city', 'naver'))
import nv_map as NV

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
REGIONS = {'sapgyo': '예산 삽교읍', 'yesaneup': '예산 예산읍'}
KWS = ['헬스', '헬스장', '헬스클럽', '피트니스', 'PT', '요가', '필라테스', '수영장',
       '국민체육센터', '체육센터', '체육관', '태권도', '합기도', '유도', '검도', '복싱',
       '주짓수', '클라이밍', '골프연습장', '스크린골프', '파크골프', '실내골프',
       '배드민턴', '탁구', '줄넘기', '방송댄스', '무용', '크로스핏', '스포츠센터']
BAD_CATE = ('부동산', '병원', '의원', '약국', '학원', '교습소', '음식', '카페', '미용', '피부')


def ksearch(q, page=1):
    u = ('https://search.map.kakao.com/mapsearch/map.daum?q=' + urllib.parse.quote(q)
         + f'&msFlag=A&sort=0&page={page}')
    r = subprocess.run(['curl', '-s', '-m', '20', '-H', f'User-Agent: {UA}',
                        '-H', 'Referer: https://map.kakao.com/', u],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def in_scope(addr):
    a = addr or ''
    return ('예산군 삽교읍' in a) or ('예산군 예산읍' in a)


def norm(s):
    return re.sub(r'\s+', '', str(s or '')).lower()


def naver_check(name, town):
    """네이버지도 모바일 검색에서 같은 이름을 확인. 있으면 (주소, 전화) 반환."""
    try:
        h = NV.search(f'{name} 예산')
        items = re.findall(NV.ITEM, h)
    except Exception:
        return None
    key = norm(name)
    for it in items:
        nm = norm(it[1])
        if nm == key or key in nm or nm in key:
            addr = it[4] or it[3]
            if '예산' not in addr:
                continue
            return {'id': it[0], 'name': it[1], 'cate': it[2], 'addr': addr, 'tel': it[5]}
    return None


def main():
    data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'places': {}, 'done': []}
    places, done = data['places'], set(data['done'])
    t0 = time.time()
    for rk, rq in REGIONS.items():
        for kw in KWS:
            q = f'{rq} {kw}'
            if q in done:
                continue
            if time.time() - t0 > 420:
                print('budget', flush=True)
                break
            got = 0
            for page in (1, 2, 3):
                j = ksearch(q, page)
                pls = j.get('place') or []
                if not pls:
                    break
                for p in pls:
                    cid = p.get('confirmid')
                    if not cid:
                        continue
                    addr = p.get('new_address') or p.get('address') or ''
                    if not in_scope(addr) and not in_scope(p.get('address')):
                        continue
                    cate = ' '.join([p.get('cate_name_depth1', ''), p.get('cate_name_depth2', ''),
                                     p.get('cate_name_depth3', ''), p.get('last_cate_name', '')])
                    name = p.get('name', '')
                    if any(b in cate for b in BAD_CATE) and not re.search(r'헬스|요가|필라테스|수영|체육|태권|무술|골프', name + cate):
                        continue
                    if not re.search(r'스포츠|체육|헬스|요가|필라테스|수영|태권|합기|유도|검도|복싱|주짓수|클라이밍|골프|배드민턴|탁구|무용|댄스|줄넘기', cate + ' ' + name):
                        continue
                    cur = places.get(cid) or {}
                    if not cur:
                        cur = {
                            'id': cid, 'n': name, 'kakao_cate': cate,
                            'last_cate': p.get('last_cate_name', ''),
                            'addr': p.get('new_address') or p.get('address') or '',
                            'jibun_addr': p.get('address') or '',
                            'tel': p.get('tel') or '',
                            'lat': p.get('lat'), 'lng': p.get('lon'),
                            'reviews': p.get('reviewCount') or 0,
                            'homepage': p.get('homepage') or '',
                            'town': '삽교(내포)' if rk == 'sapgyo' else '예산읍',
                            'kws': [], 'naver': None,
                        }
                        got += 1
                    if kw not in cur['kws']:
                        cur['kws'].append(kw)
                    places[cid] = cur
                n = j.get('page_count') or 0
                if page * 15 >= n:
                    break
            done.add(q)
            print(q, 'new', got, 'total', len(places), flush=True)
            time.sleep(0.4)
    data = {'places': places, 'done': sorted(done)}
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', len(places))


def verify():
    data = json.load(open(OUT, encoding='utf-8'))
    places = data['places']
    todo = [p for p in places.values() if not p.get('naver')]
    print('to verify', len(todo))
    for i, p in enumerate(todo):
        p['naver'] = naver_check(p['n'], p['town'])
        print(i + 1, p['n'], '->', 'OK' if p['naver'] else 'no', flush=True)
        time.sleep(0.3)
    data['places'] = places
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'verify':
        verify()
    else:
        main()

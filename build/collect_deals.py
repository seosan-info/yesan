# -*- coding: utf-8 -*-
"""내주변할인 — 브랜드별 예산군(삽교읍·예산읍) 매장 확인.

서산 시내권(seosancity) deals 의 브랜드 48개를 기준으로, 각 브랜드가 예산군 삽교읍·예산읍에
매장이 있는지 카카오맵에서 확인한다. 결과: work/yesan/build/deal_stores.json
"""
import json, os, re, subprocess, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'deal_stores.json')
SRC = os.path.join(HERE, '..', '..', 'seosancity', 'index.html')
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
REGIONS = ['예산 예산읍', '예산 삽교읍']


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


def brands():
    s = open(SRC, encoding='utf-8').read()
    i = s.index('const DATA = ')
    j = s.index('\n', i)
    d = json.loads(s[i + len('const DATA = '):j].rstrip(' ;'))
    return d['deals']['brands']


def main():
    data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    for b in brands():
        bid = b['id']
        if bid in data:
            continue
        token = b['name']
        found = {}
        for rq in REGIONS:
            for page in (1, 2):
                j = ksearch(f'{rq} {token}', page)
                for p in (j.get('place') or []):
                    addr = p.get('new_address') or p.get('address') or ''
                    if '예산군' not in addr:
                        continue
                    if not ('삽교읍' in addr or '예산읍' in addr):
                        continue
                    nm = p.get('name') or ''
                    if not re.search(re.escape(token.replace(' ', '')[:3]), nm.replace(' ', '')):
                        continue
                    cid = p.get('confirmid')
                    found[cid] = {
                        'n': nm, 'addr': addr,
                        'jibun': p.get('address') or '',
                        'tel': p.get('tel') or '',
                        'lat': p.get('lat'), 'lng': p.get('lon'),
                        'kakao_id': cid,
                        'naver': 'https://map.naver.com/p/search/' + urllib.parse.quote(nm + ' 예산'),
                        'kakao': 'https://place.map.kakao.com/' + str(cid),
                        'town': '삽교(내포)' if '삽교읍' in addr else '예산읍',
                    }
                n = j.get('page_count') or 0
                if page * 15 >= n:
                    break
                time.sleep(0.3)
            time.sleep(0.3)
        data[bid] = {'name': b['name'], 'stores': list(found.values())}
        print(bid, b['name'], len(found), flush=True)
        json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done', sum(1 for v in data.values() if v['stores']), 'brands with stores')


if __name__ == '__main__':
    main()

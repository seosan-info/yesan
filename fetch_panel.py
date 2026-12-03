# -*- coding: utf-8 -*-
"""카카오 place panel3 — 영업시간·공휴일·카드태그 수집 (예산)."""
import json, os, subprocess, sys, time

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
OUT = 'work/naepo/yesan/raw/panel.json'
cache = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
K = json.load(open('work/naepo/yesan/raw/kakao_search.json', encoding='utf-8'))['places']
targets = json.load(open('work/naepo/yesan/raw/panel_targets.json', encoding='utf-8')) if os.path.exists('work/naepo/yesan/raw/panel_targets.json') else list(K)


def town(p):
    a = p['addr'] + ' ' + p['road']
    return '삽교(내포)' if '삽교읍' in a else ('예산읍' if '예산읍' in a else None)


todo = [i for i in targets if i in K and i not in cache]
print('todo', len(todo), flush=True)
for n, pid in enumerate(todo):
    r = subprocess.run(['curl', '-s', '-m', '20', '-H', f'User-Agent: {UA}',
                        '-H', 'Referer: https://place.map.kakao.com/',
                        f'https://place-api.map.kakao.com/places/panel3/{pid}'],
                       capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        d = None
    cache[pid] = {'open_hours': (d or {}).get('open_hours'),
                  'summary': (d or {}).get('summary'),
                  'panel_card_tags': (d or {}).get('panel_card_tags'),
                  'name': (d or {}).get('name') or K[pid]['name']}
    if n % 50 == 0:
        json.dump(cache, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        print('fetched', n, flush=True)
    time.sleep(0.08)
json.dump(cache, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('done', len(cache))

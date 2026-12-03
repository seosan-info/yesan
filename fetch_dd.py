# -*- coding: utf-8 -*-
"""똑닥(ddocdoc)에서 병의원 접수·예약 지원 여부 확인 (예산)."""
import json, os, re, subprocess, time, urllib.parse

OUT = 'work/naepo/yesan/raw/ddocdoc.json'
cache = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
sel = json.load(open('work/naepo/yesan/raw/selected.json', encoding='utf-8'))
K = json.load(open('work/naepo/yesan/raw/kakao_search.json', encoding='utf-8'))['places']
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')


def get(url):
    r = subprocess.run(['curl', '-s', '-m', '25', '-H', f'User-Agent: {UA}',
                        '-H', 'Accept: text/markdown', url], capture_output=True, text=True)
    return r.stdout


todo = [i for i in sel['clinic'] if K[i]['cat2'] != '약국' and i not in cache]
print('todo', len(todo), flush=True)
for pid in todo:
    p = K[pid]
    s = get('https://ddocdoc.com/search/hospital?keyword=' + urllib.parse.quote('예산 ' + p['name']))
    blocks = [b for b in re.split(r'\n## ', s) if b.strip()]
    if blocks and '병원 검색 결과' in blocks[0].split('\n')[0]:
        blocks = blocks[1:]
    rec = {'q': p['name'], 'n': len(blocks), 'raw_head': s[:400]}
    if blocks:
        b = blocks[0]
        m = re.search(r'똑닥 이용[:：]\s*(.+)', b)
        d = re.search(r'상세:\s*(\S+)', b)
        rec.update({'title': b.split('\n')[0].strip(),
                    'dd': (m.group(1).strip() if m else ''),
                    'url': (d.group(1) if d else '')})
    cache[pid] = rec
    json.dump(cache, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    time.sleep(0.5)
print('done', len(cache))

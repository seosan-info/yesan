# -*- coding: utf-8 -*-
"""네이버지도 검색 결과를 헤드리스 브라우저로 읽어 (이름, 주소) 목록을 만든다.

새 네이버지도(m.map.naver.com SPA)는 서버 렌더 HTML을 주지 않으므로 화면에서 읽는다.
결과: work/naepo/yesan/raw/naver_browser.json
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

OUT = 'work/naepo/yesan/raw/naver_browser.json'
QUERIES = json.load(open('work/naepo/yesan/raw/nv_queries.json', encoding='utf-8'))

data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}

JS = r"""
() => {
  const out = [];
  document.querySelectorAll('li').forEach(li => {
    const nm = li.querySelector('strong');
    const ad = li.querySelector('button[aria-label^="주소보기"]') || li.querySelector('button[aria-label*="주소"]');
    if (!nm) return;
    const name = (nm.innerText || '').trim();
    const addr = ad ? (ad.getAttribute('aria-label') || '').replace('주소보기', '').trim() : '';
    if (!name) return;
    out.push([name, addr]);
  });
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 420, 'height': 900},
                    user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
                               '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    t0 = time.time()
    for q in QUERIES:
        if q in data:
            continue
        if time.time() - t0 > 250:
            print('budget', flush=True)
            break
        try:
            pg.goto('https://m.map.naver.com/search2/search.naver?query=' + q.replace(' ', '%20'), timeout=25000)
            pg.wait_for_timeout(2600)
            rows = pg.evaluate(JS)
            data[q] = rows
            print(f'{q:26s} n={len(rows)}', flush=True)
        except Exception as e:
            print('ERR', q, str(e)[:80], flush=True)
        json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    b.close()
print('done', len(data))

# -*- coding: utf-8 -*-
"""예산 사이트 로컬 렌더 검증 — 콘솔 오류·잘림·탭별 카드 수·스크린샷."""
import json, sys, os
from playwright.sync_api import sync_playwright

URL = 'file:///workspace/work/naepo/yesan/index.html'
OUT = 'work/naepo/yesan/shots'
os.makedirs(OUT, exist_ok=True)
res = {'errors': [], 'sizes': {}, 'tabs': {}}

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, tag in ((360, 800, '360'), (390, 844, '390'), (1280, 900, '1280')):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2 if w < 500 else 1)
        pg.on('console', lambda m, tag=tag: res['errors'].append([tag, m.type, m.text[:200]]) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e, tag=tag: res['errors'].append([tag, 'pageerror', str(e)[:300]]))
        pg.goto(URL)
        pg.wait_for_timeout(1200)
        res['sizes'][tag] = pg.evaluate("""() => ({
            docW: document.documentElement.scrollWidth, vw: innerWidth,
            h1: (document.querySelector('h1')||{}).innerText,
            count: (document.getElementById('count')||{}).innerText,
            tabs: [...document.querySelectorAll('.tab')].map(t=>t.innerText.replace(/\\n/g,' ')),
            cards: document.querySelectorAll('#list .card').length,
            food: (document.body.innerText.includes('맛집') || document.body.innerHTML.includes('data-tier="food"')) })""")
        pg.screenshot(path=f'{OUT}/local-{tag}-top.png')
        if tag == '390':
            for i, name in enumerate(['clinic', 'mart', 'park', 'kids', 'events', 'bus']):
                pg.click(f'.tab[data-tier="{name}"]')
                pg.wait_for_timeout(500)
                c = pg.evaluate("() => ({count: document.querySelector('#count').innerText, cards: document.querySelectorAll('#list .card, #list .tcard').length, h: document.documentElement.scrollHeight})")
                res['tabs'][name] = c
                pg.screenshot(path=f'{OUT}/local-390-{name}.png')
            for sub in ('inter', 'train'):
                pg.click('.tab[data-tier="bus"]')
                pg.wait_for_timeout(300)
                pg.click(f'.subs button[data-sub="{sub}"]')
                pg.wait_for_timeout(400)
                res['tabs']['bus-' + sub] = pg.evaluate("() => ({count: document.querySelector('#count').innerText, cards: document.querySelectorAll('#list .tcard').length})")
                pg.screenshot(path=f'{OUT}/local-390-bus-{sub}.png')
            # 동네 필터
            pg.click('.tab[data-tier="clinic"]')
            pg.wait_for_timeout(300)
            base = pg.evaluate("() => document.querySelector('#count').innerText")
            pg.click('#townrow button[data-town="삽교(내포)"]')
            pg.wait_for_timeout(400)
            sap = pg.evaluate("() => document.querySelector('#count').innerText")
            pg.click('#townrow button[data-town="예산읍"]')
            pg.wait_for_timeout(400)
            ys = pg.evaluate("() => document.querySelector('#count').innerText")
            res['tabs']['town'] = [base, sap, ys]
            pg.screenshot(path=f'{OUT}/local-390-town-yesan.png')
        pg.close()
    b.close()

json.dump(res, open('work/naepo/yesan/local_check.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])

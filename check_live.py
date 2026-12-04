# -*- coding: utf-8 -*-
"""예산 사이트 라이브 검증 — 360·390·1280px, 콘솔 오류·가로 넘침·탭별 카드 수."""
import json, os
from playwright.sync_api import sync_playwright

URL = 'https://seosan-info.github.io/yesan/?notrack=1'
OUT = 'work/naepo/yesan/shots'
os.makedirs(OUT, exist_ok=True)
res = {'url': URL, 'errors': [], 'sizes': {}, 'tabs': {}}

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, tag in ((360, 800, '360'), (390, 844, '390'), (1280, 900, '1280')):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2 if w < 500 else 1)
        pg.on('console', lambda m, tag=tag: res['errors'].append([tag, m.type, m.text[:200]]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e, tag=tag: res['errors'].append([tag, 'pageerror', str(e)[:300]]))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(1200)
        res['sizes'][tag] = pg.evaluate("""() => ({
            docW: document.documentElement.scrollWidth, vw: innerWidth,
            h1: (document.querySelector('h1')||{}).innerText,
            count: (document.getElementById('count')||{}).innerText,
            dup: document.querySelectorAll('#list .card').length,
            title: document.title,
            food: (document.body.innerText.includes('맛집') || document.body.innerHTML.includes('data-tier="food"')) })""")
        pg.screenshot(path=f'{OUT}/live-{tag}-top.png')
        if tag == '390':
            for name in ('clinic', 'mart', 'park', 'kids', 'events'):
                pg.click(f'.tab[data-tier="{name}"]')
                pg.wait_for_timeout(450)
                res['tabs'][name] = pg.evaluate("() => ({count: document.querySelector('#count').innerText, cards: document.querySelectorAll('#list .card').length})")
                pg.screenshot(path=f'{OUT}/live-390-{name}.png')
            for sub in ('city', 'inter', 'train'):
                pg.click('.tab[data-tier="bus"]')
                pg.wait_for_timeout(250)
                pg.click(f'#subs button[data-sub="{sub}"]')
                pg.wait_for_timeout(400)
                res['tabs']['bus-' + sub] = pg.evaluate("() => ({count: document.querySelector('#count').innerText, cards: document.querySelectorAll('#list .tcard').length})")
                pg.screenshot(path=f'{OUT}/live-390-bus-{sub}.png')
        pg.close()
    b.close()

json.dump(res, open('work/naepo/yesan/live_check.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:2500])

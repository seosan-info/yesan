# -*- coding: utf-8 -*-
"""라이브 검증 — https://seosan-info.github.io/yesan/?notrack=1 (360·390·1280)."""
import json, os
from playwright.sync_api import sync_playwright

URL = 'https://seosan-info.github.io/yesan/?notrack=1'
SHOT = '/workspace/tmp/yesan-shots'
os.makedirs(SHOT, exist_ok=True)
TIERS = ['clinic', 'mart', 'fitness', 'park', 'kids', 'events', 'deal', 'bus', 'fav']


def run(w, h, tag):
    errs, reqfail = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('requestfailed', lambda r: reqfail.append(r.url) if 'site_stats' not in r.url else None)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        out = {'w': w, 'errors': [], 'docW': pg.evaluate('document.documentElement.scrollWidth'),
               'vw': pg.evaluate('window.innerWidth'), 'tabs': []}
        for t in TIERS:
            pg.click(f'[data-tier="{t}"]')
            pg.wait_for_timeout(450)
            out['tabs'].append(pg.evaluate("""() => ({
                cards: document.querySelectorAll('#list article.card').length,
                count: document.getElementById('count').textContent,
                overflow: document.documentElement.scrollWidth > window.innerWidth + 1
            })"""))
            if t in ('clinic', 'deal', 'bus', 'events'):
                pg.screenshot(path=os.path.join(SHOT, f'live-{tag}-{t}.png'))
        # 시외 탭
        pg.click('[data-tier="bus"]'); pg.wait_for_timeout(300)
        pg.click('#subs [data-sub="inter"]'); pg.wait_for_timeout(600)
        out['inter_cards'] = pg.evaluate("document.querySelectorAll('#list .tcard').length")
        pg.screenshot(path=os.path.join(SHOT, f'live-{tag}-bus-inter.png'))
        # 정류장 모달
        pg.click('[data-tier="bus"]'); pg.wait_for_timeout(400)
        pg.click('.nstop-hub'); pg.wait_for_timeout(900)
        out['smodal'] = pg.evaluate("!document.getElementById('smodal').hidden")
        pg.screenshot(path=os.path.join(SHOT, f'live-{tag}-stopmodal.png'))
        pg.evaluate("document.querySelector('[data-sclose]').click()")
        # 동네 필터
        pg.click('[data-tier="clinic"]'); pg.wait_for_timeout(300)
        pg.click('#townrow [data-town="예산읍"]'); pg.wait_for_timeout(400)
        out['town_yesan'] = pg.evaluate("document.getElementById('count').textContent")
        pg.click('#townrow [data-town="삽교(내포)"]'); pg.wait_for_timeout(400)
        out['town_sapgyo'] = pg.evaluate("document.getElementById('count').textContent")
        pg.click('#townrow [data-town="all"]'); pg.wait_for_timeout(300)
        # 탭 전환 스크롤
        pg.evaluate("window.scrollTo(0, 2400)"); pg.wait_for_timeout(300)
        pg.click('[data-tier="mart"]'); pg.wait_for_timeout(700)
        out['scroll'] = pg.evaluate("""() => ({y: Math.round(window.scrollY),
            tb: Math.round(document.querySelector('.toolbar').getBoundingClientRect().top),
            first: Math.round((document.querySelector('#list h2.grp')||{getBoundingClientRect:()=>({top:0})}).getBoundingClientRect().top)})""")
        out['errors'] = errs
        out['requestfailed'] = reqfail[:5]
        b.close()
    return out


res = []
for w, h, tag in [(390, 844, 'm390'), (360, 760, 'm360'), (1280, 900, 'd1280')]:
    r = run(w, h, tag)
    res.append(r)
    print(tag, 'errors', r['errors'], 'reqfail', r['requestfailed'], 'docW', r['docW'])
    for t in r['tabs']:
        print('   ', t['cards'], '|', t['count'][:58], '| overflow', t['overflow'])
    print('    inter', r['inter_cards'], 'smodal', r['smodal'], 'town', r['town_yesan'][:30], '/', r['town_sapgyo'][:30], 'scroll', r['scroll'])
json.dump(res, open('/workspace/tmp/yesan-shots/live_check.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

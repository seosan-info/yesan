# -*- coding: utf-8 -*-
"""로컬 기능 점검 2 — 즐겨찾기 · 지금 문 연 곳 · 검색 · 시외 탭 · 설치 모달 · 스크롤."""
import json, os
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..'))
URL = 'file://' + os.path.join(WY, 'index.html') + '?notrack=1'
SHOT = os.path.join(HERE, 'shots')

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(URL); pg.wait_for_timeout(1000)
    out = {}

    # 지금 문 연 곳 칩
    pg.click('[data-tier="clinic"]'); pg.wait_for_timeout(300)
    out['subs_clinic'] = pg.evaluate("[...document.querySelectorAll('#subs button')].map(b=>b.textContent.trim())")
    has_open = pg.evaluate("!!document.querySelector('#subs [data-sub=\"opennow\"]')")
    out['opennow_chip'] = has_open
    if has_open:
        pg.click('#subs [data-sub="opennow"]'); pg.wait_for_timeout(400)
        out['opennow_count'] = pg.evaluate("document.getElementById('count').textContent")
        pg.click('#subs [data-sub="opennow"]'); pg.wait_for_timeout(300)

    # 즐겨찾기
    pg.evaluate("document.querySelector('#list article.card [data-fav]').click()")
    pg.wait_for_timeout(300)
    out['fav_tab_count'] = pg.evaluate("document.querySelector('[data-tier=\"fav\"]').textContent.trim()")
    pg.click('[data-tier="fav"]'); pg.wait_for_timeout(400)
    out['fav_cards'] = pg.evaluate("document.querySelectorAll('#list article.card').length")
    pg.screenshot(path=os.path.join(SHOT, 'm390-fav.png'))

    # 검색
    pg.click('[data-tier="clinic"]'); pg.wait_for_timeout(200)
    pg.fill('#q', '치과'); pg.wait_for_timeout(400)
    out['search'] = pg.evaluate("document.getElementById('count').textContent")
    pg.click('#clear'); pg.wait_for_timeout(200)

    # 시외 탭
    pg.click('[data-tier="bus"]'); pg.wait_for_timeout(300)
    pg.click('#subs [data-sub="inter"]'); pg.wait_for_timeout(500)
    out['inter'] = pg.evaluate("""() => ({cards: document.querySelectorAll('#list .tcard').length,
        kinds: [...new Set([...document.querySelectorAll('#list .tbadge')].map(x=>x.textContent.trim()))],
        first: (document.querySelector('#list .tcard .tc-d')||{}).textContent})""")
    pg.screenshot(path=os.path.join(SHOT, 'm390-bus-inter.png'))
    # 시간대 필터
    pg.click('#list .tchip[data-band="ev"]'); pg.wait_for_timeout(300)
    out['inter_evening'] = pg.evaluate("document.querySelectorAll('#list .tcard').length")
    pg.click('#list .tchip[data-band="ev"]'); pg.wait_for_timeout(200)
    # 기차 종류 필터
    pg.click('#list .tchip[data-kind="기차"]'); pg.wait_for_timeout(300)
    out['inter_train'] = pg.evaluate("document.querySelectorAll('#list .tcard').length")
    pg.click('#list .tchip[data-kind="기차"]'); pg.wait_for_timeout(200)

    # 설치 모달
    pg.click('#installBtn'); pg.wait_for_timeout(500)
    out['imodal'] = pg.evaluate("!document.getElementById('imodal').hidden")
    pg.screenshot(path=os.path.join(SHOT, 'm390-imodal.png'))
    pg.evaluate("document.getElementById('imclose').click()")

    # 스크롤 후 탭 전환
    pg.click('[data-tier="clinic"]'); pg.wait_for_timeout(300)
    pg.evaluate("window.scrollTo(0, 2200)"); pg.wait_for_timeout(400)
    before = pg.evaluate("window.scrollY")
    pg.click('[data-tier="mart"]'); pg.wait_for_timeout(600)
    after = pg.evaluate("({y: window.scrollY, tbTop: document.querySelector('.toolbar').getBoundingClientRect().top, firstGroup: (document.querySelector('#list h2.grp')||{getBoundingClientRect:()=>({top:0})}).getBoundingClientRect().top})")
    out['scroll'] = {'before': before, **after}
    pg.screenshot(path=os.path.join(SHOT, 'm390-tabscroll.png'))

    out['errors'] = errs
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))

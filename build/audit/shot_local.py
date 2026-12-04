# -*- coding: utf-8 -*-
"""390 모바일: 첫 화면(배너) + 농어촌버스 카드 + 노선도 모달 캡처/검증 (로컬 HTTP)."""
import os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..', '..'))
PORT = 8766
SHOT = os.path.join(WY, 'build', 'shots')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(('127.0.0.1', PORT), partial(Quiet, directory=WY))
threading.Thread(target=srv.serve_forever, daemon=True).start()

errors, failed = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: failed.append(str(r.status) + ' ' + r.url[:140]) if r.status >= 400 else None)
    pg.goto('http://127.0.0.1:%d/index.html?notrack=1' % PORT)
    pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(SHOT, 'local-top-390.png'))
    print('top overflow', pg.evaluate('document.documentElement.scrollWidth'), pg.evaluate('window.innerWidth'))
    pg.click('#tabs button[data-tier="bus"]')
    pg.wait_for_timeout(800)
    # 카드 영역으로 스크롤해서 캡처
    pg.evaluate("""() => { const c=[...document.querySelectorAll('#list article.card[data-g="city"]')];
        const x=c.find(y=>((y.querySelector('h3')||{}).textContent||'').indexOf('544-2')>-1);
        if(x) x.scrollIntoView({block:'center'}); }""")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'local-bus-cards-390.png'))
    for no in (['544-2', '632'] if len(sys.argv) < 2 else sys.argv[1:]):
        ok = pg.evaluate("""(no) => { const c=[...document.querySelectorAll('#list article.card[data-g="city"]')]
            .find(y=>((y.querySelector('h3')||{}).textContent||'').trim()===(no+'번'));
            if(!c) return false; c.querySelector('button[data-route]').click(); return true; }""", no)
        if not ok:
            pg.evaluate("(no) => bmOpen(no)", no)
        pg.wait_for_timeout(5000)
        info = pg.evaluate("""() => ({
            open: !document.getElementById('bmodal').hidden,
            title: document.getElementById('bmtitle').textContent,
            stops: document.querySelectorAll('#bmstops li').length,
            first: (document.querySelector('#bmstops li .snm')||{}).textContent,
            courses: document.querySelectorAll('#bmtabs button[data-course]').length,
            tiles: document.querySelectorAll('#bmmap img.leaflet-tile').length,
            live: (document.getElementById('bmlivetxt')||{}).textContent,
            overflow: document.documentElement.scrollWidth > window.innerWidth + 1
        })""")
        print(no, ok, info)
        pg.screenshot(path=os.path.join(SHOT, 'local-route-modal-%s-390.png' % no))
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(600)
    b.close()
print('errors', errors)
print('failed', failed)

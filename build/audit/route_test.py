# -*- coding: utf-8 -*-
"""노선도 버튼·모달 로컬 검증 — 390×844 모바일, 632·544-2·530·501."""
import json, os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..', '..'))
PORT = 8765
SHOT = os.path.join(WY, 'build', 'shots')
os.makedirs(SHOT, exist_ok=True)
NOS = ['632', '544-2', '530', '501']
URL = 'http://127.0.0.1:%d/index.html?notrack=1' % PORT


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), partial(Quiet, directory=WY))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def pick_card(pg, no):
    return pg.evaluate("""(no) => {
        const cards = [...document.querySelectorAll('#list article.card[data-g="city"]')];
        const c = cards.find(x => ((x.querySelector('h3')||{}).textContent||'').trim().replace(/\\s+/g,'') === no + '번');
        if (!c) return 'card not found: ' + cards.slice(0,4).map(x=>((x.querySelector('h3')||{}).textContent||'').trim()).join('|');
        const b = c.querySelector('button[data-route]');
        if (!b) return 'no button';
        b.scrollIntoView({block:'center'});
        b.click();
        return 'ok';
    }""", no)


def run(w, h):
    serve()
    errors, failed = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: failed.append(str(r.status) + ' ' + r.url[:160]) if r.status >= 400 else None)
        pg.goto(URL)
        pg.wait_for_timeout(1200)
        pg.click('#tabs button[data-tier="bus"]')
        pg.wait_for_timeout(800)
        out = {'buttons': pg.evaluate("""() => ({
            cityCards: document.querySelectorAll('#list article.card[data-g="city"]').length,
            routeButtons: document.querySelectorAll('#list article.card[data-g="city"] button[data-route]').length,
            liveLinks: document.querySelectorAll('#list article.card[data-g="city"] .acts a.live').length,
            kakaoLeft: [...document.querySelectorAll('#list article.card[data-g="city"] .acts a')].filter(a=>/카카오맵 버스/.test(a.textContent)).length
        })"""), 'routes': []}
        pg.screenshot(path=os.path.join(SHOT, 'route-cards-%d.png' % w))
        for no in NOS:
            r = pick_card(pg, no)
            pg.wait_for_timeout(5000)
            info = pg.evaluate("""() => {
                const m = document.getElementById('bmodal');
                return {
                    open: !!m && !m.hidden,
                    title: (document.getElementById('bmtitle')||{}).textContent,
                    stops: document.querySelectorAll('#bmstops li').length,
                    firstStop: (document.querySelector('#bmstops li .snm')||{}).textContent,
                    courses: document.querySelectorAll('#bmtabs button[data-course]').length,
                    tiles: document.querySelectorAll('#bmmap img.leaflet-tile').length,
                    live: (document.getElementById('bmlivebar')||{}).hidden === false,
                    liveTxt: ((document.getElementById('bmlivetxt')||{}).textContent || '').trim().slice(0, 80),
                    overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                    docW: document.documentElement.scrollWidth, vw: window.innerWidth
                };
            }""")
            if no == NOS[0]:
                pg.screenshot(path=os.path.join(SHOT, 'route-modal-%d.png' % w))
            out['routes'].append({'no': no, 'pick': r, **info})
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(500)
        b.close()
    out['errors'] = errors
    out['failed'] = failed
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    run(*(int(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (390, 844))

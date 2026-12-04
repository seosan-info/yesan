# -*- coding: utf-8 -*-
"""조회수 필터 점검 — http 로컬 서버에서 notrack/track/me 동작과 Firebase 호출 여부."""
import http.server, json, os, socketserver, threading, functools, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..'))
PORT = 8123

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WY)
srv = socketserver.TCPServer(('127.0.0.1', PORT), Handler)
srv.allow_reuse_address = True
threading.Thread(target=srv.serve_forever, daemon=True).start()

base = f'http://127.0.0.1:{PORT}/'
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 800})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});")
    pg = ctx.new_page()
    hits = []
    pg.on('request', lambda r: hits.append(r.url) if 'site_stats' in r.url else None)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))

    pg.goto(base + '?notrack=1'); pg.wait_for_timeout(1500)
    out['after_notrack_flag'] = pg.evaluate("localStorage.getItem('stat_notrack')")
    out['after_notrack_hits'] = len(hits)

    hits.clear()
    pg.goto(base); pg.wait_for_timeout(1500)
    out['plain_reload_hits'] = len(hits)
    out['plain_flag'] = pg.evaluate("localStorage.getItem('stat_notrack')")

    hits.clear()
    pg.goto(base + '?track=1'); pg.wait_for_timeout(1200)
    out['after_track_flag'] = pg.evaluate("localStorage.getItem('stat_notrack')")
    hits.clear()
    pg.reload(); pg.wait_for_timeout(1800)
    out['track_reload_hits'] = len(hits)
    out['track_first_url'] = hits[0][:120] if hits else None

    hits.clear()
    pg.goto(base + '?me=1'); pg.wait_for_timeout(1200)
    out['me_flag'] = pg.evaluate("localStorage.getItem('stat_ignore_me')")
    hits.clear()
    pg.reload(); pg.wait_for_timeout(1500)
    out['me_reload_hits'] = len(hits)
    out['errors'] = errs
    b.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1))

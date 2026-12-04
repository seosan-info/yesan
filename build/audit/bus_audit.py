# -*- coding: utf-8 -*-
"""버스 탭 집중 점검 — 정류장 검색·거점 칩·모달·실시간 도착·노선 링크."""
import json, sys, urllib.parse
from playwright.sync_api import sync_playwright

URL = sys.argv[1]
OUT = sys.argv[2]

def run(browser, w, h, label):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=(w < 500), has_touch=(w < 500))
    pg = ctx.new_page()
    errs, perr, failed = [], [], []
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: perr.append(str(e)[:300]))
    pg.on('response', lambda r: failed.append((r.status, r.url[:140])) if r.status >= 400 else None)
    pg.goto(URL, wait_until='networkidle', timeout=60000)
    pg.click('#tabs button[data-tier="bus"]')
    pg.wait_for_timeout(600)
    out = {'label': label, 'routes': pg.eval_on_selector_all('#list .card', 'e=>e.length')}
    # 카카오 버스 링크 38개
    hrefs = pg.eval_on_selector_all('#list .card .acts a[href*="map.kakao.com"]', 'els=>els.map(e=>e.href)')
    out['kakao_links'] = len(hrefs)
    out['kakao_sample'] = hrefs[:3]
    out['kakao_bad'] = [h for h in hrefs if 'map.kakao.com' not in h or '%EC%98%88%EC%82%B0' not in h]
    # 검색
    pg.fill('#nstopQ', '삽교')
    pg.wait_for_timeout(300)
    out['search_count'] = pg.eval_on_selector_all('.bstops li', 'e=>e.length')
    pg.fill('#nstopQ', '')
    pg.wait_for_timeout(200)
    out['all_stops'] = pg.eval_on_selector_all('.bstops li', 'e=>e.length')
    # 거점 칩 → 모달 + 실시간 도착
    hub = pg.query_selector_all('.nstop-hub')
    out['hubs'] = [b.inner_text().strip() for b in hub]
    for i, b in enumerate(hub[:3]):
        b.click()
        pg.wait_for_timeout(2500)
        m = {'hub': b.inner_text().strip()}
        m['modal'] = pg.is_visible('#smodal')
        m['title'] = pg.inner_text('#smname') if pg.query_selector('#smname') else ''
        m['map_tiles'] = pg.eval_on_selector_all('#smmap img', 'e=>e.length')
        m['links'] = pg.eval_on_selector_all('#smlinks a', 'els=>els.map(e=>e.href).slice(0,4)')
        m['arr_box'] = pg.is_visible('#smarr')
        m['arr_text'] = (pg.inner_text('#smarr') if pg.query_selector('#smarr') else '')[:220].replace('\n', ' | ')
        m['arr_items'] = pg.eval_on_selector_all('#smarrList li', 'e=>e.length')
        out.setdefault('modals', []).append(m)
        pg.click('#smodal .sm-x')
        pg.wait_for_timeout(300)
    # 첫 탭 정류장 '지도' 버튼
    btn = pg.query_selector('.bstops .bsgo')
    if btn:
        btn.click()
        pg.wait_for_timeout(2500)
        out['row_modal'] = {'open': pg.is_visible('#smodal'),
            'arr_items': pg.eval_on_selector_all('#smarrList li', 'e=>e.length'),
            'arr_text': (pg.inner_text('#smarr') if pg.query_selector('#smarr') else '')[:200].replace('\n', ' | ')}
        pg.click('#smodal .sm-x')
        pg.wait_for_timeout(200)
    # 시외·고속·기차
    pg.click('#subs button[data-sub="inter"]')
    pg.wait_for_timeout(700)
    out['inter'] = {'cards': pg.eval_on_selector_all('#list .tcard', 'e=>e.length'),
        'book_links': pg.eval_on_selector_all('#list .tbook', 'els=>els.map(e=>({t:e.innerText,h:e.href}))'),
        'meta': pg.eval_on_selector_all('#list .tc-m', 'els=>els.map(e=>e.innerText)'),
        'countbar': pg.inner_text('#count')}
    # 시외 검색
    if pg.query_selector('#tq'):
        pg.fill('#tq', '서울')
        pg.wait_for_timeout(400)
        out['inter_search_seoul'] = pg.eval_on_selector_all('#list .tcard', 'e=>e.length')
    out['console_errors'] = errs
    out['pageerrors'] = perr
    out['http_failed'] = [x for x in failed if 'site_stats' not in x[1]]
    ctx.close()
    return out

with sync_playwright() as p:
    b = p.chromium.launch()
    res = {'390': run(b, 390, 844, '390'), 'desktop': run(b, 1280, 900, 'desktop')}
    b.close()
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in res.items():
    print('====', k, 'routes', v['routes'], 'kakao', v['kakao_links'], 'bad', len(v['kakao_bad']), 'stops', v['all_stops'], 'search 삽교', v['search_count'])
    for m in v.get('modals', []):
        print('   hub', m['hub'], 'modal', m['modal'], 'tiles', m['map_tiles'], 'arr', m['arr_items'], '|', m['arr_text'][:120])
    print('   row modal', v.get('row_modal'))
    print('   inter', v['inter']['cards'], [x['t'] for x in v['inter']['book_links']], v['inter']['meta'])
    print('   errors', v['console_errors'], v['pageerrors'], v['http_failed'][:3])

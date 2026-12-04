# -*- coding: utf-8 -*-
"""예산 생활정보 라이브 전수 점검 — 9탭·하위칩·모달·가로넘침·콘솔오류·타동네 버튼."""
import json, sys, time
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'https://seosan-info.github.io/yesan/?notrack=1'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'build/audit/live_audit.json'
VIEWPORTS = [(390, 844, '390'), (360, 800, '360'), (1280, 900, 'desktop')]

RESULT = {}

def tabs_of(page):
    return page.eval_on_selector_all('#tabs button[data-tier]',
        'els => els.map(e => ({id:e.dataset.tier, label:e.innerText.replace(/\\n/g," "), num:e.querySelector(".num")?e.querySelector(".num").innerText:null}))')

def cards(page):
    return page.eval_on_selector_all('#list > *',
        '''els => {
          let cards=0, grp=0;
          els.forEach(e=>{ if(e.classList.contains('card')) cards++; else grp++; });
          return {cards, groups:grp};
        }''')

def overflow(page):
    return page.evaluate('''() => {
      const de=document.documentElement;
      const bad=[];
      document.querySelectorAll('body *').forEach(el=>{
        const r=el.getBoundingClientRect();
        if(r.width>0 && r.right>de.clientWidth+1.5) bad.push({tag:el.tagName, cls:(el.className||'').toString().slice(0,40), right:Math.round(r.right), w:Math.round(r.width)});
      });
      return {docW:de.scrollWidth, clientW:de.clientWidth, bad:bad.slice(0,8)};
    }''')

def audit_view(browser, w, h, name):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=(w < 500), has_touch=(w < 500),
        user_agent=('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' if w < 500 else None))
    page = ctx.new_page()
    logs, errors, failed = [], [], []
    page.on('console', lambda m: (logs.append({'type': m.type, 'text': m.text[:300]}) if m.type in ('error', 'warning') else None))
    page.on('pageerror', lambda e: errors.append(str(e)[:400]))
    page.on('requestfailed', lambda r: failed.append({'url': r.url[:160], 'err': (r.failure or '')[:120]}))
    page.on('response', lambda r: (failed.append({'url': r.url[:160], 'status': r.status}) if r.status >= 400 and 'site_stats' not in r.url else None))
    resp = page.goto(URL, wait_until='networkidle', timeout=60000)
    page.wait_for_timeout(600)
    out = {'status': resp.status if resp else None, 'overflow_top': overflow(page), 'tabs': tabs_of(page), 'tabs_detail': []}
    for t in out['tabs']:
        page.click(f'#tabs button[data-tier="{t["id"]}"]')
        page.wait_for_timeout(350)
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(120)
        d = {'id': t['id'], 'label': t['label'], 'count': page.inner_text('#count'),
             'cards': cards(page), 'overflow': overflow(page), 'subs': [], 'scrollY_after_tab': page.evaluate('window.scrollY')}
        subs = page.eval_on_selector_all('#subs button[data-sub], #subs button[data-t], #subs button[data-m]',
                 'els => els.map(e => ({key:e.dataset.sub||e.dataset.t||e.dataset.m, label:e.innerText.replace(/\\n/g," ")}))')
        for s in subs:
            attr = 'data-sub' if 'sub' in s and s.get('key') else None
            sel = None
            for a in ('sub', 't', 'm'):
                if page.query_selector(f'#subs button[data-{a}="{s["key"]}"]'):
                    sel = f'#subs button[data-{a}="{s["key"]}"]'
                    break
            if not sel:
                continue
            page.click(sel)
            page.wait_for_timeout(220)
            sd = {'key': s['key'], 'label': s['label'], 'count': page.inner_text('#count'), 'cards': cards(page),
                  'overflow_bad': len(overflow(page)['bad'])}
            d['subs'].append(sd)
        # 버스 탭: 정류장 지도 모달
        if t['id'] == 'bus':
            d['bus'] = {}
            try:
                page.click('#subs button[data-sub="city"]')
                page.wait_for_timeout(300)
                d['bus']['city_rows'] = page.eval_on_selector_all('#list .card', 'els=>els.length')
                d['bus']['first_route'] = page.inner_text('#list .card h3') if page.query_selector('#list .card h3') else None
                # 첫 카카오버스 링크 href
                d['bus']['kakao_bus_href'] = page.get_attribute('#list .card .acts a', 'href')
                # 정류장 지도 버튼
                btns = page.query_selector_all('.bstops .bsgo, .bstops button')
                d['bus']['stop_buttons'] = len(btns)
                if btns:
                    btns[0].click()
                    page.wait_for_timeout(900)
                    d['bus']['modal_open'] = page.is_visible('#smodal')
                    d['bus']['modal_title'] = page.inner_text('#smtitle') if page.query_selector('#smtitle') else ''
                    d['bus']['modal_map_html_len'] = page.eval_on_selector('#smmap', 'e=>e.innerHTML.length')
                    d['bus']['modal_img'] = page.eval_on_selector_all('#smmap img', 'els=>els.map(e=>e.src).slice(0,2)')
                    d['bus']['modal_links'] = page.eval_on_selector_all('#smodal a, #smmap a', 'els=>els.map(e=>e.href).filter(h=>h&&!h.startsWith("javascript"))')
                    page.click('#smodal .sm-x')
                    page.wait_for_timeout(400)
                    d['bus']['modal_closed'] = not page.is_visible('#smodal')
            except Exception as e:
                d['bus']['error'] = str(e)[:300]
        if t['id'] == 'deal':
            d['deal'] = {}
            d['deal']['brands'] = page.eval_on_selector_all('#list .dcard', 'els=>els.length')
            d['deal']['whole_map'] = page.eval_on_selector_all('#list .dcard .acts a', 'els=>els.map(e=>({t:e.innerText,h:e.href})).filter(x=>x.h.includes("map.naver"))')
            d['deal']['store_map_links'] = page.eval_on_selector_all('#list .dcard .brlist a', 'els=>els.slice(0,6).map(e=>({t:e.innerText,h:e.href}))')
        d['console_errors'] = [x for x in logs if x['type'] == 'error']
        out['tabs_detail'].append(d)
    # 검색
    try:
        page.click('#tabs button[data-tier="clinic"]')
        page.fill('#q', '치과')
        page.wait_for_timeout(400)
        out['search_dental'] = page.inner_text('#count')
        page.fill('#q', '')
        page.wait_for_timeout(250)
    except Exception as e:
        out['search_error'] = str(e)[:200]
    out['console_errors'] = [x for x in logs if x['type'] == 'error']
    out['console_warnings'] = [x for x in logs if x['type'] == 'warning'][:5]
    out['pageerrors'] = errors
    out['failed_requests'] = failed[:10]
    ctx.close()
    return out

def hero_buttons(browser):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844})
    page = ctx.new_page()
    res = {}
    popups = []
    page.on('popup', lambda p: popups.append(p.url))
    page.goto(URL, wait_until='networkidle', timeout=60000)
    links = page.eval_on_selector_all('.hero-cta a', 'els=>els.map(e=>({t:e.innerText.trim(), h:e.href, target:e.getAttribute("target")}))')
    res['links'] = links
    for i, ln in enumerate(links):
        page.goto(URL, wait_until='domcontentloaded')
        page.wait_for_timeout(400)
        a = page.query_selector_all('.hero-cta a')[i]
        with page.expect_navigation(wait_until='domcontentloaded', timeout=45000) as nav:
            a.click()
        resp = nav.value
        page.wait_for_timeout(1200)
        res[ln['t']] = {'url': page.url, 'status': resp.status if resp else None, 'title': page.title(),
                        'h1': (page.inner_text('h1') if page.query_selector('h1') else '')[:80]}
    res['popups'] = popups
    ctx.close()
    return res

def tracking(browser):
    """조회수 제외 키 동작 — navigator.webdriver 를 false 로 두고 Firebase PATCH 를 가로챈다."""
    out = {}
    ctx = browser.new_context(viewport={'width': 390, 'height': 844})
    ctx.add_init_script('Object.defineProperty(navigator,"webdriver",{get:()=>false})')
    patches = []
    ctx.route('**/site_stats/**', lambda route: (patches.append(route.request.method + ' ' + route.request.url.split('/')[-1]), route.fulfill(status=200, body='{}')))
    page = ctx.new_page()
    def go(url, ms=1500):
        page.goto(url, wait_until='domcontentloaded')
        page.wait_for_timeout(ms)
    go(URL)
    out['plain_first'] = {'patches': list(patches)}
    # notrack 설정 후 재접속
    patches.clear()
    go('https://seosan-info.github.io/yesan/?notrack=1')
    out['notrack_param'] = {'patches': list(patches), 'ls': page.evaluate('({...localStorage})')}
    patches.clear()
    go('https://seosan-info.github.io/yesan/')
    out['after_notrack_plain'] = {'patches': list(patches)}
    # track 해제
    patches.clear()
    go('https://seosan-info.github.io/yesan/?track=1')
    out['track_param'] = {'patches': list(patches), 'ls': page.evaluate('({...localStorage})')}
    patches.clear()
    go('https://seosan-info.github.io/yesan/')
    out['after_track_plain'] = {'patches': list(patches)}
    # me=1
    patches.clear()
    go('https://seosan-info.github.io/yesan/?me=1')
    out['me_param'] = {'patches': list(patches), 'ls': page.evaluate('({...localStorage})')}
    patches.clear()
    go('https://seosan-info.github.io/yesan/')
    out['after_me_plain'] = {'patches': list(patches)}
    ctx.close()
    return out

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, name in VIEWPORTS:
        t0 = time.time()
        RESULT[name] = audit_view(b, w, h, name)
        RESULT[name]['secs'] = round(time.time() - t0, 1)
    RESULT['hero'] = hero_buttons(b)
    RESULT['tracking'] = tracking(b)
    b.close()

json.dump(RESULT, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', OUT)
for v in ('390', '360', 'desktop'):
    r = RESULT[v]
    print(v, 'status', r['status'], 'overflow', r['overflow_top']['docW'], r['overflow_top']['clientW'],
          'errors', len(r['console_errors']), 'pageerrors', len(r['pageerrors']), 'failed', len(r['failed_requests']))
    for d in r['tabs_detail']:
        print('   ', d['id'], d['count'].replace('\n', ' ')[:40], d['cards'], 'ovf', len(d['overflow']['bad']), 'subs', len(d['subs']), 'subovf', sum(s['overflow_bad'] for s in d['subs']))
print('hero', json.dumps(RESULT['hero'], ensure_ascii=False)[:600])
print('tracking', json.dumps(RESULT['tracking'], ensure_ascii=False))

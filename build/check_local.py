# -*- coding: utf-8 -*-
"""로컬 index.html 검증 — 탭 9개 · 카운트 · 콘솔 오류 · 레이아웃(360/390/1280)."""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..'))
URL = 'file://' + os.path.join(WY, 'index.html') + '?notrack=1'
SHOT = os.path.join(WY, 'build', 'shots')
os.makedirs(SHOT, exist_ok=True)

TIERS = ['clinic', 'mart', 'fitness', 'park', 'kids', 'events', 'deal', 'bus', 'fav']


def run(w, h, tag):
    errors, logs = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.on('console', lambda m: (errors.append(m.text) if m.type == 'error' else logs.append(m.text)))
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.goto(URL)
        pg.wait_for_timeout(1200)
        out = {'w': w, 'tabs': [], 'errors': errors, 'docW': pg.evaluate('document.documentElement.scrollWidth'),
               'vw': pg.evaluate('window.innerWidth')}
        for t in TIERS:
            pg.click(f'[data-tier="{t}"]')
            pg.wait_for_timeout(400)
            info = pg.evaluate("""() => ({
                count: (document.getElementById('count')||{}).textContent,
                cards: document.querySelectorAll('#list article.card').length,
                groups: document.querySelectorAll('#list h2.grp, #list h2.mhead').length,
                subs: [...document.querySelectorAll('#subs button')].map(b=>b.textContent.trim()),
                listH: (document.getElementById('list')||{}).scrollHeight,
                overflow: document.documentElement.scrollWidth > window.innerWidth + 1
            })""")
            out['tabs'].append({'tab': t, **info})
            pg.screenshot(path=os.path.join(SHOT, f'{tag}-{t}.png'), full_page=False)
        # 동네 필터
        pg.click('[data-tier="clinic"]')
        pg.wait_for_timeout(300)
        pg.click('#townrow [data-town="예산읍"]')
        pg.wait_for_timeout(400)
        out['town_yesan_clinic'] = pg.evaluate("document.getElementById('count').textContent")
        pg.click('#townrow [data-town="삽교(내포)"]')
        pg.wait_for_timeout(400)
        out['town_sapgyo_clinic'] = pg.evaluate("document.getElementById('count').textContent")
        pg.click('#townrow [data-town="all"]')
        pg.wait_for_timeout(300)
        # 할인 카드 지도 버튼(다지점)
        pg.click('[data-tier="deal"]')
        pg.wait_for_timeout(400)
        out['deal_map'] = pg.evaluate("""() => {
            const c=[...document.querySelectorAll('#list article.dcard')];
            const multi=c.find(x=>x.querySelectorAll('.brlist li').length>1);
            if(!multi) return null;
            return {rows: multi.querySelectorAll('.brlist li').length,
                    rowMaps: multi.querySelectorAll('.brlist .brmap').length,
                    naver: [...multi.querySelectorAll('.acts .btn')].map(a=>a.textContent.trim()+"|"+a.getAttribute('href')).pop()};
        }""")
        out['deal_map_single'] = pg.evaluate("""() => {
            const c=[...document.querySelectorAll('#list article.dcard')];
            const one=c.find(x=>x.querySelectorAll('.brlist li').length===1);
            if(!one) return null;
            return [...one.querySelectorAll('.acts .btn')].map(a=>a.textContent.trim()+"|"+a.getAttribute('href')).pop();
        }""")
        # 버스
        pg.click('[data-tier="bus"]')
        pg.wait_for_timeout(500)
        out['bus'] = pg.evaluate("""() => ({
            cards: document.querySelectorAll('#list article.card').length,
            stops: document.querySelectorAll('#nstopBody article').length,
            hub: document.querySelectorAll('.nstop-hub').length,
            count: document.getElementById('count').textContent
        })""")
        # 정류장 검색
        pg.fill('#nstopQ', '삽교')
        pg.wait_for_timeout(300)
        out['bus_search'] = pg.evaluate("document.querySelectorAll('#nstopBody article').length")
        pg.click('.nstop-hub')
        pg.wait_for_timeout(700)
        out['smodal_open'] = pg.evaluate("!document.getElementById('smodal').hidden")
        pg.screenshot(path=os.path.join(SHOT, f'{tag}-bus-stop-modal.png'))
        out['errors_after'] = errors
        pg.click('[data-tier="bus"]') if False else None
        b.close()
    return out


if __name__ == '__main__':
    res = []
    for w, h, tag in [(390, 844, 'm390'), (360, 760, 'm360'), (1280, 900, 'd1280')]:
        r = run(w, h, tag)
        res.append(r)
        print(tag, 'errors', r['errors'], 'docW', r['docW'], 'vw', r['vw'])
        for t in r['tabs']:
            print('  ', t['tab'], '|', t['cards'], 'cards |', t['count'][:60] if t['count'] else '', '| overflow', t['overflow'])
        print('  town', r['town_yesan_clinic'], '/', r['town_sapgyo_clinic'])
        print('  deal', r['deal_map'], '|', r['deal_map_single'])
        print('  bus', r['bus'], 'search', r['bus_search'], 'smodal', r['smodal_open'])
    json.dump(res, open(os.path.join(HERE, 'check_local.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

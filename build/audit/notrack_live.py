# -*- coding: utf-8 -*-
"""조회수 제외 키 호환 — 같은 origin(seosan-info.github.io)의 성연·서산·당진·내포(site_notrack)와 예산(stat_notrack)."""
import json
from playwright.sync_api import sync_playwright

YESAN = 'https://seosan-info.github.io/yesan/'
SEOSAN = 'https://seosan-info.github.io/seosancity/'

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    ctx.add_init_script('Object.defineProperty(navigator,"webdriver",{get:()=>false})')
    patches = []
    ctx.route('**/site_stats/**', lambda r: (patches.append((r.request.method, r.request.url.split('/')[-1])), r.fulfill(status=200, body='{}')))
    pg = ctx.new_page()
    out = {}
    def go(u, ms=1800):
        pg.goto(u, wait_until='domcontentloaded')
        pg.wait_for_timeout(ms)
    # 1) 기준: 예산 일반 접속 → 1건
    patches.clear(); go(YESAN)
    out['1_yesan_plain'] = list(patches)
    # 2) 서산에서 ?notrack=1 → 예산 접속 0건이어야
    patches.clear(); go(SEOSAN + '?notrack=1')
    out['2_seosan_notrack'] = {'ls': pg.evaluate('({...localStorage})'), 'patches_here': list(patches)}
    patches.clear(); go(YESAN)
    out['3_yesan_after_seosan_notrack'] = list(patches)
    # 3) 예산에서 ?track=1 → 다시 집계
    patches.clear(); go(YESAN + '?track=1')
    out['4_yesan_track'] = {'ls': pg.evaluate('({...localStorage})'), 'patches_here': list(patches)}
    patches.clear(); go(SEOSAN)
    out['5_seosan_after_track'] = list(patches)
    # 4) 예산에서 ?notrack=1 → 두 키 모두 저장, 서산도 0건
    patches.clear(); go(YESAN + '?notrack=1')
    out['6_yesan_notrack'] = {'ls': pg.evaluate('({...localStorage})'), 'patches_here': list(patches)}
    patches.clear(); go(SEOSAN)
    out['7_seosan_after_yesan_notrack'] = list(patches)
    patches.clear(); go(YESAN)
    out['8_yesan_plain_again'] = list(patches)
    # 5) ?me=1 / ?me=0
    patches.clear(); go(YESAN + '?me=1')
    out['9_yesan_me'] = {'ls': pg.evaluate('({...localStorage})'), 'patches_here': list(patches)}
    patches.clear(); go(YESAN)
    out['10_yesan_after_me'] = list(patches)
    patches.clear(); go(YESAN + '?me=0')
    out['11_yesan_me0'] = {'ls': pg.evaluate('({...localStorage})'), 'patches_here': list(patches)}
    patches.clear(); go(YESAN)
    out['12_yesan_after_me0'] = list(patches)
    ctx.close()
    b.close()

json.dump(out, open('build/audit/notrack_live.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, '→', v)

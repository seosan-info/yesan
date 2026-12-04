from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,name in ((390,'390'),(360,'360')):
        ctx=b.new_context(viewport={'width':w,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2)
        pg=ctx.new_page()
        pg.goto('https://seosan-info.github.io/yesan/',wait_until='networkidle')
        pg.click('#tabs button[data-tier="deal"]'); pg.wait_for_timeout(800)
        # CU 다지점 카드 찾기
        card=pg.query_selector('#list .dcard')
        cards=pg.query_selector_all('#list .dcard')
        target=None
        for c in cards:
            if 'CU' in (c.query_selector('h3').inner_text() if c.query_selector('h3') else ''): target=c;break
        target=target or card
        target.screenshot(path=f'/workspace/downloads/yesan-deal-{name}.png')
        print(name, 'cards', len(cards), 'ovf', pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'))
        ctx.close()
    b.close()

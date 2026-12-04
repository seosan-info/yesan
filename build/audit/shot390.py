from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2)
    pg=ctx.new_page()
    pg.goto('https://seosan-info.github.io/yesan/',wait_until='networkidle')
    pg.wait_for_timeout(3500)
    pg.screenshot(path='/workspace/downloads/yesan-recheck-390.png')
    pg.click('#tabs button[data-tier="bus"]'); pg.wait_for_timeout(700)
    pg.query_selector_all('.nstop-hub')[0].click(); pg.wait_for_timeout(2500)
    pg.screenshot(path='/workspace/downloads/yesan-recheck-390-bus.png')
    b.close()
print('ok')

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context()
    ctx.add_init_script('Object.defineProperty(navigator,"webdriver",{get:()=>false})')
    reqs=[]
    ctx.route('**/site_stats/**', lambda r: (reqs.append((r.request.method, r.request.url, r.request.post_data)), r.fulfill(status=200, body='{}')))
    pg=ctx.new_page()
    pg.on('console', lambda m: print('CONSOLE',m.type,m.text[:200]))
    pg.goto('https://seosan-info.github.io/yesan/', wait_until='load')
    pg.wait_for_timeout(4000)
    print('REQS',reqs)
    print('LS',pg.evaluate('({...localStorage})'))
    print('webdriver',pg.evaluate('navigator.webdriver'))
    print('off', pg.evaluate('typeof statOff==="function" ? statOff() : "none"'))
    b.close()

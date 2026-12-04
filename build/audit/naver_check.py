from playwright.sync_api import sync_playwright
import sys,json
urls=json.load(open(sys.argv[1]))
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg=ctx.new_page()
    for u in urls:
        try:
            r=pg.goto(u,wait_until='domcontentloaded',timeout=30000)
            pg.wait_for_timeout(2500)
            body=pg.inner_text('body')[:400].replace('\n',' | ')
            print('==',r.status if r else None,'|',pg.title(),'|',body[:200])
        except Exception as e:
            print('== ERR',str(e)[:150])
    b.close()

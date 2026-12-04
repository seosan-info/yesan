from playwright.sync_api import sync_playwright
import sys,re
ids=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg=ctx.new_page()
    for pid in ids:
        pg.goto(f'https://place.map.kakao.com/{pid}',wait_until='domcontentloaded',timeout=45000)
        pg.wait_for_timeout(3500)
        t=pg.title()
        txt=pg.inner_text('body')[:1200].replace('\n',' | ')
        print('=====',pid,'| title:',t)
        print(txt)
    b.close()

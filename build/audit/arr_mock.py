from playwright.sync_api import sync_playwright
import json
SAMPLE={"response":{"header":{"resultCode":"00"},"body":{"items":{"item":[
 {"routeid":"CNB298000103","routeno":"544-2","routetp":"농어촌버스","arrtime":"300","arrprevstationcnt":"3","vehicletime":"2026-12-05 08:00:00.000"},
 {"routeid":"CNB298000129","routeno":"530","arrtime":"60","arrprevstationcnt":"1"}
]}}}}
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844})
    def handler(route):
        u=route.request.url
        if 'ArvlInfoInqireService' in u:
            route.fulfill(status=200,content_type='application/json',body=json.dumps(SAMPLE))
        else:
            route.continue_()
    ctx.route('**seosan-bus.aitalk-private.workers.dev/**', handler)
    pg=ctx.new_page()
    pg.goto('http://127.0.0.1:8113/index.html?notrack=1',wait_until='networkidle')
    pg.click('#tabs button[data-tier="bus"]'); pg.wait_for_timeout(500)
    pg.query_selector_all('.nstop-hub')[0].click()
    pg.wait_for_timeout(2000)
    print(pg.inner_text('#smarr').replace('\n',' | '))
    print('rows', pg.eval_on_selector_all('#smarrList li','e=>e.length'))
    b.close()

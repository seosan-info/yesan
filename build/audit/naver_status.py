from playwright.sync_api import sync_playwright
import sys,json
items=json.load(open(sys.argv[1]))  # [{name, url}]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg=ctx.new_page()
    for it in items:
        try:
            pg.goto(it['url'],wait_until='domcontentloaded',timeout=35000)
            pg.wait_for_timeout(2200)
            txt=''
            for f in pg.frames:
                try:
                    t=f.inner_text('body')
                    if it['name'][:6].replace(' ','') in t.replace(' ',''):
                        txt=t; break
                except Exception: pass
            status='UNKNOWN'
            for k in ['폐업','영업 중','영업종료','영업 종료','휴업','정보 없음','삭제된']:
                if k in txt: status=(status+',' if status!='UNKNOWN' else '')+k
            print(json.dumps({'n':it['name'],'status':status,'head':txt.replace('\n',' | ')[:160]},ensure_ascii=False))
        except Exception as e:
            print(json.dumps({'n':it['name'],'status':'ERR','head':str(e)[:120]},ensure_ascii=False))
    b.close()

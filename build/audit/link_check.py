import json,re,sys,concurrent.futures as cf, requests
d=json.load(open('build/data_yesan.json',encoding='utf-8'))
urls={}
def add(u,origin):
    if not u or not u.startswith('http'): return
    urls.setdefault(u,[]).append(origin)
for p in d['places']:
    add(p.get('naver'),'place:'+p['n']); add(p.get('kakao'),'place:'+p['n'])
for k in d['kids']:
    add(k.get('naver'),'kid:'+k['n']); add(k.get('kakao'),'kid:'+k['n'])
for e in d['events']:
    add(e.get('link'),'event:'+e['name'])
for b in d['deals']['brands']:
    for s in b['stores']:
        add(s.get('naver'),'store:'+b['name']+'/'+s['n']); add(s.get('kakao'),'store:'+b['name']+'/'+s['n'])
    for e in b['events']:
        add(e.get('u'),'brand:'+b['name'])
print('unique urls',len(urls))
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'}
def chk(u):
    try:
        r=requests.get(u,headers=H,timeout=20,allow_redirects=True,stream=True)
        return (r.status_code,u)
    except Exception as e:
        return ('ERR:'+type(e).__name__,u)
res=[]
with cf.ThreadPoolExecutor(max_workers=12) as ex:
    for s,u in ex.map(chk,urls):
        res.append((s,u))
bad=[(s,u) for s,u in res if s!=200 and s!='403']
print('checked',len(res),'non-200(403 kakao excluded)',len(bad))
for s,u in bad[:30]: print(' ',s,u,urls[u][:2])
from collections import Counter
print(Counter(s for s,u in res))
json.dump([{'status':s,'url':u,'why':urls[u]} for s,u in res],open('build/audit/links.json','w'),ensure_ascii=False,indent=1)

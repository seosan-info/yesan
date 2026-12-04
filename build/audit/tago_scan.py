import json,urllib.request,urllib.parse
B='https://seosan-bus.aitalk-private.workers.dev/'
def get(path):
    u=B+'?'+path
    try:
        with urllib.request.urlopen(u,timeout=25) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {'err':str(e)}
def body(j):
    return ((j.get('response') or {}).get('body') or {}) if isinstance(j,dict) else {}
for cc in range(34000,34261,10):
    b=body(get(f'path=BusSttnInfoInqireService/getSttnNoList&numOfRows=1&pageNo=1&cityCode={cc}'))
    it=(b.get('items') or {}).get('item') or []
    it=it if isinstance(it,list) else [it]
    print(cc, b.get('totalCount'), it[0].get('nodenm') if it and it[0] else '')

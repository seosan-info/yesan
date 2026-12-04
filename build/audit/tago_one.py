import json,sys
try:
    d=json.load(sys.stdin)
except Exception as e:
    print('PARSE_ERR'); sys.exit()
b=((d.get('response') or {}).get('body') or {})
it=(b.get('items') or {}).get('item') or []
it=it if isinstance(it,list) else [it]
print(b.get('totalCount'), it[0].get('nodenm') if it and it[0] else '')

B="https://seosan-bus.aitalk-private.workers.dev/"
for cc in $(seq 34410 10 34800); do
  r=$(curl -s --max-time 15 "$B?path=BusSttnInfoInqireService/getSttnNoList&numOfRows=2&pageNo=1&cityCode=$cc")
  echo "$cc $(echo "$r" | python3 -c "
import json,sys
try:
 d=json.load(sys.stdin); b=((d.get('response') or {}).get('body') or {})
 it=(b.get('items') or {}).get('item') or []
 it=it if isinstance(it,list) else [it]
 print(b.get('totalCount'), ' | '.join(x.get('nodenm','') for x in it[:2]))
except Exception as e: print('ERR')")"
done

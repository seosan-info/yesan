# -*- coding: utf-8 -*-
"""예산군(삽교읍·예산읍) 네이버지도 모바일 검색 수집 — 교차검증용.

결과: work/naepo/yesan/raw/naver_search.json
"""
import json, os, sys, time

sys.path.insert(0, 'work/seosan_city/naver')
import nv_map as N

OUT = 'work/naepo/yesan/raw/naver_search.json'
REGIONS = {'sapgyo': '예산 삽교읍', 'yesaneup': '예산 예산읍'}
KWS = {
    'med': ['약국', '병원', '의원', '치과', '한의원', '내과', '이비인후과', '소아과', '산부인과',
            '안과', '피부과', '정형외과', '신경외과', '비뇨기과', '가정의학과', '재활의학과',
            '정신과', '한방병원', '요양병원', '종합병원', '건강검진', '응급실'],
    'mart': ['대형마트', '하나로마트', '이마트에브리데이', '편의점', '로컬푸드', '직판장',
             '전통시장', '상설시장', '슈퍼', '마트', '농산물'],
    'play': ['공원', '놀이터', '키즈카페', '체험', '박물관', '도서관', '수영장',
             '예당호', '출렁다리', '모노레일', '수덕사', '황새', '추사', '온천', '캠핑'],
    'food': ['맛집', '한식', '국밥', '칼국수', '고기', '삼겹살', '중식', '일식', '초밥',
             '양식', '파스타', '치킨', '분식', '떡볶이', '냉면', '카페', '커피', '베이커리',
             '디저트', '족발', '보쌈', '곱창'],
}


def main(kind='med', budget=280):
    data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'items': {}, '_done': []}
    items, done = data['items'], set(data['_done'])
    t0 = time.time()
    tasks = [f'{rq} {kw}' for rq in REGIONS.values() for kw in KWS[kind]]
    for q in tasks:
        if q in done:
            continue
        if time.time() - t0 > budget:
            print('budget', flush=True)
            break
        h = N.search(q)
        if len(h) < 5000:
            time.sleep(10)
            h = N.search(q)
        res = N.parse(h)
        for it in res:
            items.setdefault(it['id'], dict(it, queries=[]))
            if q not in items[it['id']]['queries']:
                items[it['id']]['queries'].append(q)
        done.add(q)
        json.dump({'items': items, '_done': sorted(done)}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'{q:24s} n={len(res):3d} total={len(items)} left={len(tasks)-len(done)}', flush=True)
        time.sleep(2.2)
    print('done', len(done), 'of', len(tasks), 'items', len(items))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'med',
         int(sys.argv[2]) if len(sys.argv) > 2 else 280)

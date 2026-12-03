# -*- coding: utf-8 -*-
"""예산군(삽교읍·예산읍) 후보 수집 — 카카오맵 검색 엔드포인트.

지역 한정 질의(예: '예산 삽교읍 약국')로 읍 단위 결과를 끝까지 넘기며 confirmid로 합친다.
결과: work/naepo/yesan/raw/kakao_search.json
"""
import json, os, subprocess, sys, time, urllib.parse

OUT = 'work/naepo/yesan/raw/kakao_search.json'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')

REGIONS = {'sapgyo': '예산 삽교읍', 'yesaneup': '예산 예산읍'}

KWS = {
    'med': ['약국', '한약국', '병원', '의원', '치과', '한의원', '한방병원', '요양병원', '종합병원',
            '보건소', '보건지소', '내과', '이비인후과', '소아과', '소아청소년과', '산부인과', '안과',
            '피부과', '정형외과', '신경외과', '비뇨기과', '가정의학과', '재활의학과', '정신과',
            '정신건강의학과', '신경과', '외과', '마취통증의학과', '영상의학과', '건강검진',
            '응급의료', '공공심야약국', '심야약국', '달빛어린이병원'],
    'mart': ['대형마트', '하나로마트', '농협하나로', '이마트에브리데이', '홈플러스', '롯데마트',
             '편의점', 'GS25', 'CU편의점', '세븐일레븐', '이마트24', '로컬푸드', '직판장',
             '전통시장', '상설시장', '슈퍼', '마트', '농산물'],
    'food': ['한식', '국밥', '칼국수', '고기', '중식', '일식', '양식', '치킨',
             '분식', '카페', '베이커리'],
    'play': ['공원', '놀이터', '키즈카페', '어린이', '체험', '박물관', '미술관', '도서관',
             '수영장', '예당호', '출렁다리', '모노레일', '수덕사', '황새', '추사', '온천',
             '캠핑', '전망대', '둘레길'],
}

PER_PAGE = 15


def search(q, page=1):
    u = ('https://search.map.kakao.com/mapsearch/map.daum?q=' + urllib.parse.quote(q)
         + f'&msFlag=A&sort=0&page={page}')
    r = subprocess.run(['curl', '-s', '-m', '20', '-H', f'User-Agent: {UA}',
                        '-H', 'Referer: https://map.kakao.com/', u],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def main(budget=900):
    os.makedirs('work/naepo/yesan/raw', exist_ok=True)
    data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'places': {}, '_done': []}
    places, done = data['places'], set(data['_done'])
    t0 = time.time()
    tasks = [(rk, rq, cat, kw) for rk, rq in REGIONS.items() for cat, kws in KWS.items() for kw in kws]
    for rk, rq, cat, kw in tasks:
        q = f'{rq} {kw}'
        if q in done:
            continue
        if time.time() - t0 > budget:
            print('budget exhausted', flush=True)
            break
        got = 0
        cap = {'med': 10, 'mart': 14, 'food': 12, 'play': 10}[cat]
        for page in range(1, cap + 1):
            d = search(q, page)
            items = d.get('place') or []
            for it in items:
                cid = str(it.get('confirmid'))
                rec = places.setdefault(cid, {
                    'id': cid, 'name': it.get('name', ''), 'tel': it.get('tel', ''),
                    'addr': it.get('address', ''), 'road': it.get('new_address', ''),
                    'lat': it.get('lat'), 'lng': it.get('lon'),
                    'review': it.get('reviewCount', 0), 'cat2': it.get('last_cate_name', ''),
                    'cats': [it.get('cate_name_depth1', ''), it.get('cate_name_depth2', ''),
                             it.get('cate_name_depth3', ''), it.get('cate_name_depth4', '')],
                    'img': it.get('img', ''), 'home': it.get('homepage', ''),
                    'queries': [], 'topcat': [],
                })
                if q not in rec['queries']:
                    rec['queries'].append(q)
                if cat not in rec['topcat']:
                    rec['topcat'].append(cat)
            got += len(items)
            if len(items) < PER_PAGE:
                break
            time.sleep(1.0)
        done.add(q)
        json.dump({'places': places, '_done': sorted(done)}, open(OUT, 'w', encoding='utf-8'),
                  ensure_ascii=False)
        print(f'{q:26s} got={got:3d} total={len(places)} left={len(tasks)-len(done)}', flush=True)
        time.sleep(0.7)
    print('done', len(done), 'of', len(tasks), 'places', len(places))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 900)

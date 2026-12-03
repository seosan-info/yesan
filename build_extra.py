# -*- coding: utf-8 -*-
"""예산 사이트 — 나들이·축제·교통 데이터 + 최종 data.json 조립."""
import json, math, urllib.parse

BASE = 'work/naepo/yesan/raw/'
base = json.load(open('work/naepo/yesan/data_base.json', encoding='utf-8'))
BUS = json.load(open(BASE + 'bus_sapgyo.json', encoding='utf-8'))

# 기준점: 예산읍 예산군청 / 삽교읍사무소
YESAN = (36.67936, 126.84485)
SAPGYO = (36.68570, 126.73800)


def km(a, b, c, d):
    R = 6371
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def drive(lat, lng, origin=YESAN):
    d = km(origin[0], origin[1], lat, lng)
    return max(5, int(round((d * 1.35 / 45 * 60 + 4) / 5.0) * 5)), round(d, 1)


def nv(name):
    return 'https://map.naver.com/p/search/' + urllib.parse.quote(name + ' 예산')


def kk(pid):
    return f'https://place.map.kakao.com/{pid}'


kids = [
    dict(n='예당호 출렁다리', region='응봉면', band='예산', age='전 연령', indoor=False,
         fee='무료 (주차도 무료)', hours='동절기(12~2월) 09:00~20:00 · 3~11월 09:00~22:00 · 매월 첫째 월요일 휴무',
         desc='예당저수지를 가로지르는 길이 402m 출렁다리. 가운데 64m 주탑이 황새가 날개를 편 모양입니다. 다리 위에서 호수와 예당관광지가 한눈에 보이고, 겨울에는 해 질 무렵 레이저 영상쇼(17:30·18:30)도 열립니다.',
         lat=36.63878987, lng=126.80193109, kakao='https://place.map.kakao.com/14454653',
         src='https://www.yesan.go.kr/bridge/sub02_01.do', kind='attraction',
         tags='예당호 출렁다리 응봉면 예산 나들이 산책 야경'),
    dict(n='예당호 모노레일', region='응봉면', band='예산', age='전 연령', indoor=False,
         fee='성인 8,000 · 청소년 7,000 · 어린이 6,000 (예산군민 50%)',
         hours='월~목 09:00~18:00(매표 17:30까지) · 토·일·공휴일 09:00~20:00(19:30까지) · 금요일은 현장 안내 확인',
         desc='출렁다리 입구에서 타는 1,320m 호수 옆 순환 모노레일. 한 바퀴에 22~24분 걸리고, 주말에는 현장 발권이 일찍 마감되니 도착하면 먼저 표를 사는 편이 좋습니다.',
         lat=36.63739656, lng=126.79968157, kakao='https://place.map.kakao.com/20729518',
         src='https://www.yesan.go.kr/tour/', kind='attraction',
         tags='예당호 모노레일 응봉면 예산 아이 나들이 체험'),
    dict(n='예산황새공원', region='광시면', band='예산', age='전 연령', indoor=False,
         fee='무료', hours='동절기(11~2월) 09:00~17:00 · 매주 월요일, 1월 1일, 설·추석 당일 휴관',
         desc='황새 복원 사업을 하는 공원. 황새오픈장에서 날개 편 황새를 가까이서 보고, 황새문화관에서 생태 설명을 들을 수 있습니다. 아이와 걷기 좋은 평지 코스입니다.',
         lat=36.54310074, lng=126.79955658, kakao='https://place.map.kakao.com/11418803',
         src='https://www.yesan.go.kr/stork.do', kind='attraction',
         tags='예산황새공원 광시면 예산 아이 나들이 생태 체험'),
    dict(n='수덕사', region='덕산면', band='예산', age='전 연령', indoor=False,
         fee='입장 무료 · 주차 소형 2,000원', hours='일몰 전까지 (사찰 사정에 따라 다름)',
         desc='덕숭산 자락의 천년 고찰. 겨울 설경과 고즈넉한 마당이 좋고, 수덕여관·이응로 사적지와 함께 둘러보기 좋습니다. 템플스테이 프로그램도 운영합니다.',
         lat=36.66332186, lng=126.6226683, kakao='https://place.map.kakao.com/8144531',
         src='https://www.yesan.go.kr/tour/sub06_06.do', kind='attraction',
         tags='수덕사 덕산면 예산 사찰 나들이 산책'),
    dict(n='내포보부상촌', region='덕산면', band='예산', age='전 연령', indoor=False,
         fee='어른 11,000 · 청소년 9,000 · 어린이 7,000 (단체 할인)',
         hours='방문 전 확인 (계절별 운영시간 변동)',
         desc='조선 후기 내포 지역 보부상의 삶을 재현한 테마마을. 옛 장터와 객주집, 체험 프로그램이 있고 덕산온천지구와 가까워 함께 묶기 좋습니다.',
         lat=36.69122327, lng=126.65005889, kakao='https://place.map.kakao.com/8243819',
         src='https://www.yesan.go.kr/tour/sub06_06.do', kind='attraction',
         tags='내포보부상촌 덕산면 예산 아이 나들이 체험 역사'),
    dict(n='아그로랜드 태신목장', region='고덕면', band='예산', age='전 연령', indoor=False,
         fee='어른 12,000 · 어린이 9,000 · 주차 무료',
         hours='방문 전 확인 (계절별 운영시간 변동)',
         desc='넓은 초지에서 젖소·양·말을 만나는 목장 체험. 트랙터 마차와 우유 시음 프로그램이 있고, 경사가 완만해 유모차로도 돌 수 있습니다.',
         lat=36.80188596, lng=126.70826689, kakao='https://place.map.kakao.com/11407748',
         src='https://www.yesan.go.kr/tour/sub06_06.do', kind='attraction',
         tags='아그로랜드 태신목장 고덕면 예산 아이 목장 체험'),
    dict(n='윤봉길의사기념관', region='덕산면', band='예산', age='초등 이상', indoor=True,
         fee='무료', hours='09:00~18:00 (월요일 휴관, 방문 전 확인)',
         desc='매헌 윤봉길 의사의 생애와 의거를 정리한 기념관. 덕산온천지구 안쪽에 있어 수덕사·보부상촌과 함께 도는 코스로 많이 묶습니다.',
         lat=36.68655936, lng=126.65139581, kakao='https://place.map.kakao.com/8143349',
         src='https://www.yesan.go.kr/tour/', kind='attraction',
         tags='윤봉길의사기념관 덕산면 예산 역사 아이 체험'),
    dict(n='의좋은형제공원', region='대흥면', band='예산', age='전 연령', indoor=False,
         fee='무료', hours='상시 개방',
         desc='「의좋은 형제」 동화를 테마로 만든 공원. 예당호 남쪽 대흥슬로시티 안에 있고, 옛 관아 대흥동헌과 함께 걸을 수 있습니다. 11월에는 의좋은형제축제가 열립니다.',
         lat=36.60678389, lng=126.79173779, kakao='https://place.map.kakao.com/19157623',
         src='https://www.yesan.go.kr/tour/', kind='attraction',
         tags='의좋은형제공원 대흥면 예산 슬로시티 아이 산책'),
    dict(n='추사김정희선생고택', region='신암면', band='예산', age='전 연령', indoor=False,
         fee='무료 (추사기념관 포함)', hours='09:00~18:00 (방문 전 확인)',
         desc='추사 김정희가 태어난 고택. 사랑채와 안채, 추사기념관이 이어지고 주변 추사로에 산책로가 있습니다. 조용히 걷기 좋은 곳입니다.',
         lat=36.7468782, lng=126.79863818, kakao='https://place.map.kakao.com/8100555',
         src='https://www.yesan.go.kr/tour/sub06_06.do', kind='attraction',
         tags='추사고택 신암면 예산 역사 나들이 산책'),
    dict(n='봉수산자연휴양림', region='대흥면', band='예산', age='전 연령', indoor=False,
         fee='성인 1,000원대 · 숙박 별도 (예약제)', hours='09:00~18:00 (숙박객 별도)',
         desc='예당호 남쪽 봉수산 자락의 휴양림. 숲길과 물놀이장, 숙박동이 있고 겨울에는 조용히 산책하기 좋습니다. 숙박은 예약이 필요합니다.',
         lat=36.59816814, lng=126.78120641, kakao='https://place.map.kakao.com/10381535',
         src='https://www.yesan.go.kr/tour/', kind='attraction',
         tags='봉수산자연휴양림 대흥면 예산 숲 산책 숙박'),
    dict(n='향천사', region='예산읍', band='예산', age='전 연령', indoor=False,
         fee='무료', hours='일몰 전까지',
         desc='예산읍 동쪽 향천사로에 있는 사찰. 예산 시내에서 차로 10분 거리라 아이와 짧게 다녀오기 좋습니다.',
         lat=36.69015308, lng=126.86082599, kakao='https://place.map.kakao.com/8143450',
         src='https://www.yesan.go.kr/tour/sub06_06.do', kind='attraction',
         tags='향천사 예산읍 예산 사찰 산책'),
    dict(n='해미읍성', region='서산 해미면', band='1h', age='전 연령', indoor=False,
         fee='무료', hours='09:00~18:00 (성곽 상시 개방)',
         desc='조선 시대 읍성 가운데 원형이 가장 잘 남은 곳. 성곽을 따라 한 바퀴 돌 수 있고, 회화나무와 관아 건물이 있어 아이와 걷기 좋습니다.',
         lat=36.7139, lng=126.5497, kakao='https://place.map.kakao.com/8144844',
         src='https://www.seosan.go.kr/', kind='attraction',
         tags='해미읍성 서산 아이 나들이 성곽 산책'),
    dict(n='남당항', region='홍성 서부면', band='1h', age='전 연령', indoor=False,
         fee='무료 (주차 유료)', hours='상시',
         desc='홍성의 항구. 겨울에는 붉은 대하 철이 끝나고 조용하지만, 바닷바람과 낙조를 보러 오는 사람이 꾸준합니다. 수산시장에서 해산물을 사 먹기 좋습니다.',
         lat=36.536932, lng=126.4688936, kakao='https://place.map.kakao.com/10185776',
         src='https://www.hongseong.go.kr/', kind='attraction',
         tags='남당항 홍성 아이 나들이 바다 낙조'),
    dict(n='왜목마을', region='당진 석문면', band='1h', age='전 연령', indoor=False,
         fee='무료', hours='상시',
         desc='해가 뜨고 지는 것을 같은 자리에서 볼 수 있는 해안 마을. 방파제와 해수욕장이 이어져 아이와 갯바위를 구경하기 좋습니다.',
         lat=37.04492375, lng=126.52461546, kakao='https://place.map.kakao.com/12119286',
         src='https://www.dangjin.go.kr/', kind='attraction',
         tags='왜목마을 당진 아이 나들이 바다 일출'),
    dict(n='피나클랜드', region='아산 영인면', band='1h', age='전 연령', indoor=False,
         fee='시즌별 상이 (방문 전 확인)', hours='09:00~18:00 (계절별 변동)',
         desc='사계절 수목원. 겨울에는 실내 온실과 조명 장식 위주로 운영합니다. 넓어서 유모차를 챙기면 편합니다.',
         lat=36.87371263, lng=126.92727011, kakao='https://place.map.kakao.com/13302536',
         src='https://www.pinnacleland.co.kr/', kind='attraction',
         tags='피나클랜드 아산 수목원 아이 나들이'),
    dict(n='독립기념관', region='천안 목천읍', band='1h', age='초등 이상', indoor=True,
         fee='무료 (주차 별도)', hours='09:30~17:00 (월요일 휴관)',
         desc='겨울에도 실내 전시가 많아 아이와 다녀오기 좋은 곳. 상설전시관과 겨레의 탑, 야외 전시물을 반나절에 돌 수 있습니다.',
         lat=36.78366949, lng=127.22280833, kakao='https://place.map.kakao.com/7834305',
         src='https://www.i815.or.kr/', kind='attraction',
         tags='독립기념관 천안 아이 실내 나들이 역사'),
]
for k in kids:
    m, d = drive(k['lat'], k['lng'])
    k['min'], k['km'] = m, d
    k['drive_from'] = '예산읍'
    k['naver'] = nv(k['n'])
    k['cat'] = 'kids'
    k['origin'] = 'curated'

events = [
    dict(kind='festival', tlabel='겨울 볼거리', name='예당호 레이저 영상쇼', months=['2026-12', '2027-01', '2027-02'],
         region='예산', venue='예당관광지 음악분수 주변', address='충남 예산군 응봉면 예당관광로 161',
         period='2026-12-01~2027-02-28', time='12~1월 17:30·18:30 / 2월 18:30 (매주 월요일 휴무)',
         age='전 연령', fee='무료',
         desc='겨울에는 음악분수가 멈추고 레이저 영상쇼만 운영합니다. 연출 장소가 음악분수 주변 수면으로 바뀌어 물 위에 비치는 레이저를 봅니다. 눈·비·강풍에는 취소될 수 있습니다.',
         link='https://www.yesan.go.kr/bridge/sub02_01.do', status='확정 (예산군 관광시설사업소 2026-11-30 보도)',
         lat=36.63878987, lng=126.80193109),
    dict(kind='festival', tlabel='축제', name='2026 예당호 해맞이 행사', months=['2027-01'],
         region='예산', venue='예당호 수변무대 일원', address='충남 예산군 응봉면 예당관광로 161',
         period='2027-01-01 (예정)', time='06:40~ (지난해 기준)',
         age='전 연령', fee='무료 (떡국 나눔)',
         desc='해맞이 대북 공연과 떡국 나눔으로 새해를 여는 행사. 2027년 일정은 아직 공지되지 않아 지난해 진행 내용을 기준으로 적었습니다. 예산군 공지가 올라오면 확정됩니다.',
         link='https://www.yesan.go.kr/', status='미확정 — 2027년 일정 공지 전 (2026-11-28 기준)',
         lat=36.6390, lng=126.8005),
    dict(kind='perf', tlabel='공연·체험', name='수덕사 템플스테이 「메리~ 붓다!」', months=['2026-12'],
         region='예산', venue='수덕사', address='충남 예산군 덕산면 수덕사안길 79',
         period='2026-12월 운영', time='프로그램별 상이 (예약제)',
         age='초등·미취학 동반 가능', fee='1인 50,000원',
         desc='12월 소리명상·도자기 체험 프로그램. 12월 31일~1월 1일에는 해넘이·해맞이 프로그램이 따로 올라와 있습니다. 예약은 템플스테이 누리집에서 합니다.',
         link='https://www.templestay.com/', status='프로그램별 인원·요금 확인 필요 (041-330-7789)',
         lat=36.66332186, lng=126.6226683),
    dict(kind='festival', tlabel='리조트 행사', name='리솜 스파캐슬 사과탕', months=['2026-12'],
         region='예산', venue='리솜 스파캐슬 유담탕', address='충남 예산군 덕산면 온천단지3로 45',
         period='2026-12-27까지 토·일·12-25', time='14:00~16:00',
         age='전 연령', fee='리조트 이용객 (스파 입장료 별도)',
         desc='예산 사과를 통째로 띄운 야외 온천탕. 음식물 반입은 안 되고 페트병 음료·이유식만 됩니다. 리조트 사정으로 바뀔 수 있어 방문 전 확인이 필요합니다.',
         link='https://www.resom.co.kr/', status='리조트 이벤트 페이지 기준 (2026-11-23) · 방문 전 확인',
         lat=36.6942, lng=126.6558),
]
for ev in events:
    ev.update({'tlabel': ev['tlabel'], 'drive_min': drive(ev['lat'], ev['lng'])[0]})

# ── 교통 ──────────────────────────────────────────────────
city = []
for r in BUS:
    ts = [t for t in r['times'] if t and not t.startswith('(')]
    if not ts:
        continue
    city.append({'no': r['no'], 'dest': r['dest'], 'times': ts, 'first': ts[0], 'last': ts[-1]})
city.sort(key=lambda x: (x['first'], x['no']))

bus = {
    'updated': '2026-12-04',
    'city_routes': city,
    'city_src': '예산군청 농어촌버스 종합배차시간표(2024.03 시행, 예산종합터미널 출발) · 예산교통',
    'city_note': '표의 시각은 예산종합터미널 출발 기준입니다. 쌍송정류장 출발 시각은 군청 시간표에 함께 있습니다. 막차·공휴일 감회는 예산교통(041-333-2921)에 확인하세요.',
    'inter': [
        {'dest': '서울 남부터미널', 'kind': '시외', 'dur': '약 2시간', 'times': '07:00(수덕사 경유) · 12:00 · 15:00(수덕사) · 19:00 (1일 4회)'},
        {'dest': '서울 동서울터미널', 'kind': '시외', 'dur': '약 2시간 10분', 'times': '10:35 · 18:30 (1일 2회)'},
        {'dest': '서울 호남터미널', 'kind': '시외', 'dur': '약 2시간', 'times': '07:10 · 10:10 · 14:10 · 17:10 · 20:30 (리솜스파캐슬 경유, 1일 5회)'},
        {'dest': '대전복합터미널', 'kind': '시외', 'dur': '약 1시간 10~50분', 'times': '06:40~19:55 (1일 8회)'},
        {'dest': '대전서부터미널', 'kind': '시외', 'dur': '약 2시간', 'times': '06:51~19:03 (1일 22회)'},
    ],
    'inter_src': '예산군 문화관광 「교통정보」(최종수정 2026-08-27) · 예산종합버스터미널 041-333-2921~2',
    'train': {
        'stations': [
            {'n': '예산역', 'line': '장항선', 'addr': '충남 예산군 예산읍 역전로 84', 'tel': '041-335-7788'},
            {'n': '삽교역', 'line': '장항선', 'addr': '충남 예산군 삽교읍 삽교역로 102', 'tel': ''},
        ],
        'rows': [
            {'from': '예산역 → 용산역', 'count': '1일 15회', 'first': '07:06', 'last': '22:02',
             'dur': '무궁화 1시간 51~2시간 1분 · ITX-새마을 1시간 46~52분',
             'fare': '무궁화 8,300원 · ITX-새마을 12,300원'},
            {'from': '삽교역 → 용산역', 'count': '1일 11회', 'first': '06:58', 'last': '21:53',
             'dur': '약 2시간', 'fare': '무궁화 8,800원 · 새마을 13,100원'},
            {'from': '삽교역 → 예산역', 'count': '1일 14회', 'first': '06:09', 'last': '21:53',
             'dur': '6~9분', 'fare': '무궁화 2,600원 · ITX-마음·새마을 4,800원'},
        ],
        'note': '장항선·서해선 일반열차 기준입니다. KTX·SRT는 예산·삽교에 서지 않아 천안아산역에서 갈아타야 합니다. 시각은 코레일 시간표(2026-12-04 조회)이고, 코레일톡에서 다시 확인하세요.',
        'src': '코레일 열차시간표(2026-12-04 조회) · letskorail.com',
    },
}

meta = {
    'updated': '2026-12-04',
    'months': ['2026-12', '2027-01', '2027-02'],
}

data = {'places': base['places'], 'parks': base['parks'], 'kids': kids, 'events': events,
        'bus': bus, 'meta': meta}
import re as _re
# 세부 분류 통합 (탭 칩 수를 줄여 첫 화면이 길어지지 않게)
_SUB = {'국밥·탕': '국밥·면·분식', '면·분식': '국밥·면·분식',
        '안과': '안과·피부과', '피부과·비뇨기과': '안과·피부과',
        '정신건강의학과': '전문과', '재활·통증': '전문과'}
for _p in base['places']:
    if _p.get('sub') in _SUB:
        _p['sub'] = _SUB[_p['sub']]
# 하나로마트 중복 표기 정리 (같은 주소)
_seen, _out = {}, []
for _p in data['places']:
    if _p.get('cat') == 'mart' and '하나로' in _p['n']:
        _key = _p['addr'].replace('충남 ', '').strip()
        if _key in _seen:
            _cur = _seen[_key]
            if (_p.get('hours') and not _cur.get('hours')) or (bool(_p.get('hours')) == bool(_cur.get('hours')) and len(_p['n']) < len(_cur['n'])):
                _out[_out.index(_cur)] = _p
                _seen[_key] = _p
            continue
        _seen[_key] = _p
    _out.append(_p)
data['places'] = _out
for _p in data['places']:
    if _p.get('hours'):
        if _p.get('cat') == 'food':
            _p['desc'] = _re.sub(r'\s*영업시간 [^.]*\.', '', _p['desc'])
        elif _p.get('cat') in ('clinic', 'pharm'):
            _p['desc'] = _re.sub(r'\s*진료시간 [^.]*\.', '', _p['desc'])
json.dump(data, open('work/naepo/yesan/data.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('kids', len(kids), 'events', len(events), 'city', len(city))
print('tube', city[:3])

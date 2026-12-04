# -*- coding: utf-8 -*-
"""예산 생활정보 사이트 index.html 생성 — 당진 시내권 템플릿 구조·디자인 계승."""
import json, re

SRC = 'work-littly/dangjincity/index.html'
OUT = 'work/naepo/yesan/index.html'
D = json.load(open('work/naepo/yesan/data.json', encoding='utf-8'))

_n_clinic = sum(1 for x in D['places'] if x['cat'] in ('clinic', 'pharm'))
_n_mart = sum(1 for x in D['places'] if x['cat'] == 'mart')
_n_park = len(D['parks'])
_n_kid = len(D['kids'])
_n_event = len(D['events'])
_n_total = _n_clinic + _n_mart + _n_park + _n_kid

s = open(SRC, encoding='utf-8').read()


def replace_const(src, name, value_text):
    i = src.index('const ' + name + ' = ')
    j = i + len('const ' + name + ' = ')
    depth = 0
    instr = None
    while j < len(src):
        c = src[j]
        if instr:
            if c == '\\':
                j += 2
                continue
            if c == instr:
                instr = None
        else:
            if c in '"\'':
                instr = c
            elif c in '{[':
                depth += 1
            elif c in '}]':
                depth -= 1
            elif c == ';' and depth == 0:
                break
        j += 1
    return src[:i] + 'const ' + name + ' = ' + value_text + src[j:]


# ── 1. head ───────────────────────────────────────────────
TITLE = '예산 생활정보 | 삽교(내포)·예산읍 병원·약국·마트 %d곳 · 나들이·축제·버스' % _n_total
s = re.sub(r'<title>[^<]*</title>', '<title>' + TITLE + '</title>', s, count=1)

DESC = ('충남 예산군 삽교읍(내포 예산권)과 예산읍 생활 정보를 한 장에. '
        '병의원·약국 %d곳, 마트·시장 %d곳, 공원·놀이터·키즈카페 %d곳, '
        '예당호 출렁다리·수덕사·황새공원 등 나들이 %d곳, 겨울 축제·공연 %d건, '
        '농어촌버스·시외버스·장항선 예산역·삽교역 시간표까지 2026년 12월 4일 기준으로 정리했습니다.'
        % (_n_clinic, _n_mart, _n_park, _n_kid, _n_event))
s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + DESC + '">', s, count=1)
s = s.replace('https://seosan-info.github.io/dangjincity/', 'https://seosan-info.github.io/yesan/')
s = s.replace('당진 시내권 생활정보', '예산 생활정보')
s = s.replace('당진 시내권', '예산')
s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="예산 생활정보 한 장 — 삽교·예산읍 병원·마트부터 나들이·버스까지">', s, count=1)
s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + DESC + '">', s, count=1)
s = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="예산 생활정보 한 장 — 삽교·예산읍 병원·마트부터 나들이·버스까지">', s, count=1)
s = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="' + DESC + '">', s, count=1)
s = s.replace('<meta name="theme-color" content="#f5f6f2">', '<meta name="theme-color" content="#f5f6f2">')
# 앱 이름·아이콘 설명
s = s.replace('성연면 산책로를 걷는 가족 일러스트', '예산의 호수와 들길을 걷는 가족 일러스트')

# ── 2. 히어로 · 툴바 · 푸터 ────────────────────────────────
s = s.replace('<h1><span class="mark">예산 생활정보</span></h1>', '<h1><span class="mark">예산 생활정보</span></h1>')
hero_old_start = s.index('<div class="hero-cta">')
hero_old_end = s.index('</div>\n    </div>\n  </div>\n</header>', hero_old_start)
hero_new = '''<div class="hero-cta">
        <a class="go" href="https://seosan-info.github.io/naepo/" target="_blank" rel="noopener" aria-label="내포·홍성 생활정보로 이동 (새 탭)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.2s6.6-5.9 6.6-10.6a6.6 6.6 0 1 0-13.2 0C5.4 15.3 12 21.2 12 21.2Z"/><circle cx="12" cy="10.2" r="2.4"/></svg>
          내포·홍성
        </a>
        <a class="go" href="https://seosan-info.github.io/boryeong/" target="_blank" rel="noopener" aria-label="보령 시내권 생활정보로 이동 (새 탭)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.2s6.6-5.9 6.6-10.6a6.6 6.6 0 1 0-13.2 0C5.4 15.3 12 21.2 12 21.2Z"/><circle cx="12" cy="10.2" r="2.4"/></svg>
          보령
        </a>
      '''
s = s[:hero_old_start] + hero_new + s[hero_old_end:]

s = s.replace('placeholder="나들이·지역·연령 검색"', 'placeholder="이름·진료과·지역 검색"')

# 동네 필터 (검색창과 큰 분류 사이)
s = s.replace('''    <div class="tabs" id="tabs" role="tablist" aria-label="큰 분류"></div>''',
              '''    <div class="townrow" id="townrow" role="group" aria-label="동네 선택">
      <button type="button" data-town="all" aria-pressed="true">전체</button>
      <button type="button" data-town="삽교(내포)" aria-pressed="false">삽교(내포)</button>
      <button type="button" data-town="예산읍" aria-pressed="false">예산읍</button>
    </div>
    <div class="tabs" id="tabs" role="tablist" aria-label="큰 분류"></div>''')

TOWN_CSS = '''
/* ── 동네 필터 ─────────────────────────────────────────── */
.townrow{display:flex;gap:6px;margin:10px 0 2px;flex-wrap:wrap}
.townrow button{appearance:none;border:1px solid var(--line);background:#fff;color:var(--ink2);
  font:inherit;font-size:12.8px;font-weight:700;letter-spacing:-.02em;padding:7px 13px;border-radius:999px;
  cursor:pointer;transition:.15s;white-space:nowrap}
.townrow button:hover{border-color:var(--green-l)}
.townrow button[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff}
@media (max-width:420px){.townrow button{font-size:12.2px;padding:6px 11px}}
'''
s = s.replace('</style>', TOWN_CSS + '</style>', 1)

# 푸터
s = s.replace('예산 생활정보 · 최종 업데이트 2026. 12. 02. · 네이버지도·카카오맵 교차확인',
              '예산 생활정보 · 최종 업데이트 2026. 12. 04. · 카카오맵·네이버지도 교차확인')
s = s.replace('최종 업데이트 2026. 12. 02.', '최종 업데이트 2026. 12. 04.')
s = s.replace('entry.1841348271=%EB%8B%B9%EC%A7%84%20%EC%8B%9C%EB%82%B4%EA%B6%8C',
              'entry.1841348271=%EC%98%88%EC%82%B0%20%EC%82%BD%EA%B5%90%C2%B7%EC%98%88%EC%82%B0%EC%9D%8D')

# ── 3. 데이터·분류 상수 ────────────────────────────────────
DT = json.dumps({
    'places': D['places'], 'parks': D['parks'], 'kids': D['kids'],
    'events': D['events'], 'deals': {'brands': [], 'updated': '2026-12-04'},
    'bus': dict(D['bus'], BUS={}), 'meta': D['meta'],
}, ensure_ascii=False)
s = replace_const(s, 'DATA', DT)

TIERS = [
    {'id': 'clinic', 'label': '🏥 병의원·약국', 'sm': '🏥 병의원·약국', 'icon': 'medical', 'cat': 'clinic',
     'cats': ['clinic', 'pharm'],
     'subs': [['소아청소년과', '소아청소년과'], ['내과·가정의학과', '내과·가정의학과'], ['이비인후과', '이비인후과'],
              ['정형외과·외과', '정형외과·외과'], ['산부인과', '산부인과'], ['안과·피부과', '안과·피부과'],
              ['전문과', '그 외 전문과'], ['일반의원', '일반의원'], ['치과', '치과'],
              ['한의원·한방', '한의원·한방'], ['종합병원·응급', '종합병원·응급'], ['약국', '약국'],
              ['night', '🌙 야간진료'], ['holiday', '🗓 일·공휴일 진료']]},
    {'id': 'mart', 'label': '🛒 마트·시장', 'sm': '🛒 마트·시장', 'icon': 'mart', 'cat': 'mart',
     'subs': [['대형마트·슈퍼', '대형마트·슈퍼'], ['동네마트·식자재', '동네마트·식자재'],
              ['전통시장', '전통시장'], ['편의점', '편의점']]},
    {'id': 'park', 'label': '🛝 놀이터·키즈', 'sm': '🛝 놀이터·키즈', 'icon': 'park', 'cat': 'park',
     'subs': [['놀이터·공원', '놀이터·공원'], ['키즈카페', '키즈카페']]},
    {'id': 'kids', 'label': '🚗 나들이·명소', 'sm': '🚗 나들이·명소', 'icon': 'kids', 'cat': 'kids',
     'subs': [['예산', '예산 군내'], ['1h', '차로 1시간 이내']]},
    {'id': 'events', 'label': '🎉 축제·공연', 'sm': '🎉 축제·공연', 'icon': 'ev', 'cat': 'events', 'subs': []},
    {'id': 'bus', 'label': '🚌 교통·버스', 'sm': '🚌 교통·버스', 'icon': 'bus',
     'subs': [['city', '시내·농어촌버스'], ['inter', '시외버스'], ['train', '기차']]},
    {'id': 'fav', 'label': '⭐ 즐겨찾기', 'sm': '⭐ 즐겨찾기', 'icon': 'star', 'subs': []},
]
json.dump(TIERS, open('work/naepo/yesan/tiers.json', 'w', encoding='utf-8'), ensure_ascii=False)
# JS 리터럴 (id/label 문자열만 쓰므로 JSON 그대로 안전)
s = replace_const(s, 'TIERS', json.dumps(TIERS, ensure_ascii=False))

GROUP_TITLE = {
    'clinic': '병원 · 의원', 'pharm': '약국',
    'mart_big': '대형마트 · 슈퍼', 'mart_small': '동네마트 · 식자재',
    'mart_market': '전통시장', 'mart_cvs': '편의점',
    'park_play': '근린공원 · 놀이터', 'park_kids': '키즈카페 · 실내놀이터',
    '예산': '예산군 안 나들이 · 명소', '1h': '차로 1시간 이내 나들이',
}
s = replace_const(s, 'GROUP_TITLE', json.dumps(GROUP_TITLE, ensure_ascii=False))

BLOCKS = {
    'all': ['clinic', 'pharm', 'mart_big', 'mart_small', 'mart_market', 'mart_cvs',
            'park_play', 'park_kids', '예산', '1h'],
    'clinic': ['clinic', 'pharm'],
    'mart': ['mart_big', 'mart_small', 'mart_market', 'mart_cvs'],
    'park': ['park_play', 'park_kids'],
    'kids': ['예산', '1h'],
    'events': [], 'bus': [],
}
s = replace_const(s, 'BLOCKS', json.dumps(BLOCKS, ensure_ascii=False))

META = {
    'clinic': {'c': '#2f6ea8', 'tint': '#e9f1f8', 'icon': 'medical'},
    'pharm': {'c': '#2c7d78', 'tint': '#e6f2f1', 'icon': 'pill'},
    'mart_big': {'c': '#4a6b3f', 'tint': '#edf3e8', 'icon': 'mart'},
    'mart_small': {'c': '#5f6b46', 'tint': '#f0f2e8', 'icon': 'mart'},
    'mart_market': {'c': '#a97512', 'tint': '#fbf2dd', 'icon': 'building'},
    'mart_cvs': {'c': '#5d7a3c', 'tint': '#eff4e7', 'icon': 'cvs'},
    'park_play': {'c': '#3f7f4f', 'tint': '#eaf3ec', 'icon': 'park'},
    'park_kids': {'c': '#7a5a2f', 'tint': '#f4efe5', 'icon': 'kids'},
    'kids': {'c': '#4b6b7a', 'tint': '#ecf2f4', 'icon': 'kids'},
    'festival': {'c': '#a8450f', 'tint': '#fdeadd', 'icon': 'star'},
    'perf': {'c': '#2f5f9e', 'tint': '#eaf0f9', 'icon': 'ev'},
}
s = replace_const(s, 'META', json.dumps(META, ensure_ascii=False))

s = replace_const(s, 'STAT_URL', "'https://pickle-office-hwan-default-rtdb.asia-southeast1.firebasedatabase.app/site_stats/yesan.json'")
s = replace_const(s, 'TERM_ROUTES', '[]')
s = replace_const(s, 'BUS_SW', '[]')
s = replace_const(s, 'TERM_INFO', '{}')

# ── 4. 로직 패치 ──────────────────────────────────────────
s = s.replace("const state = { tier:'kids', sub:'all', evm:'all', evt:'all', q:'', pos:null };",
              "const state = { tier:'all', sub:'all', evm:'all', evt:'all', q:'', pos:null, town:'all' };")

s = s.replace("""  if (tier === 'clinic' || tier === 'mart' || tier === 'park') return o.sub === sub;""",
              """  if (tier === 'clinic' || tier === 'mart' || tier === 'park') return o.sub === sub;""")

s = s.replace("""  if (key === '1h' || key === '2h'){
    return KIDS.filter(k => k.band === key && inSub(k, tier, state.sub) && matchQ(k));
  }
  const pool = key.indexOf('park_') === 0 ? PARKS : PLACES;
  return pool.filter(p => p.g === key && inSub(p, tier, state.sub) && matchQ(p));""",
              """  if (key === '1h' || key === '2h' || key === '예산'){
    return KIDS.filter(k => k.band === key && inSub(k, tier, state.sub) && matchQ(k));
  }
  const pool = key.indexOf('park_') === 0 ? PARKS : PLACES;
  return pool.filter(p => p.g === key && inSub(p, tier, state.sub) && matchQ(p) && townOK(p));""")

s = s.replace("function blockItems(key, tier, q){",
              "const townOK = o => state.town === 'all' || !o.town || o.town === state.town;\nfunction blockItems(key, tier, q){")

s = s.replace("p.jibun.replace(/^충남 당진시 /, '')", "p.jibun.replace(/^충남 예산군 /, '')")

s = s.replace("""  el.q.placeholder = id === 'fav' ? '즐겨찾기에서 검색'
    : id === 'deal' ? '브랜드·이벤트·매장 검색'
    : id === 'events' ? '축제·공연·지역 검색'
    : id === 'kids' ? '나들이·지역·연령 검색'
    : '이름·진료과·지역 검색';""",
              """  el.q.placeholder = id === 'fav' ? '즐겨찾기에서 검색'
    : id === 'events' ? '축제·공연·지역 검색'
    : id === 'kids' ? '나들이·지역·연령 검색'
    : '이름·진료과·지역 검색';
  const tr = document.getElementById('townrow');
  if (tr) tr.style.display = (id === 'bus' || id === 'events' || id === 'fav') ? 'none' : '';""")

# 동네 칩 바인딩 + 하단 버스/기차 렌더러 (스크립트 끝에 추가)
EXTRA_JS = r'''

/* ── 동네 필터 ─────────────────────────────────────────── */
(function(){
  const row = document.getElementById('townrow');
  if (!row) return;
  row.addEventListener('click', e => {
    const b = e.target.closest('button[data-town]');
    if (!b) return;
    state.town = b.getAttribute('data-town');
    row.querySelectorAll('button').forEach(x =>
      x.setAttribute('aria-pressed', String(x === b)));
    render();
  });
})();

/* ── 교통·버스: 농어촌버스 · 시외버스 · 기차 ───────────── */
function busCount(id){
  const B = DATA.bus;
  if (id === 'city') return (B.city_routes || []).length;
  if (id === 'inter') return (B.inter || []).length;
  if (id === 'train') return (B.train || {}).rows ? B.train.rows.length : 0;
  return 0;
}
function busTimes(list){
  return `<div class="tc-times${list.length > 12 ? ' many' : ''}">` +
    list.map(t => `<span class="tt">${termEsc(t)}</span>`).join('') + `</div>`;
}
function renderCity(){
  const B = DATA.bus, rows = B.city_routes || [];
  el.count.innerHTML = `<b>${rows.length}</b>개 노선의 예산터미널 출발 시각`;
  el.list.innerHTML = `
  <div class="tlist">
    ${rows.map(r => `<article class="tcard" data-open="true">
      <div class="tc-h"><span class="tbadge ix">농어촌</span>
        <b class="tc-d">${termEsc(r.no)}번</b>
        <span class="tbadge sy">${r.first === r.last ? termEsc(r.first) : termEsc(r.first) + ' ~ ' + termEsc(r.last)}</span></div>
      <p class="tc-m">${termEsc(r.dest.split('.').slice(0, 5).join(' · '))}${r.dest.split('.').length > 5 ? ' 외' : ''} · 하루 ${r.times.length}회</p>
      <div class="tdirs"><div class="tdir">${busTimes(r.times)}</div></div>
    </article>`).join('')}
  </div>
  <p class="bupd"><span class="bchip">${termEsc(B.updated)} 확인</span> ${termEsc(B.city_src)}</p>
  <p class="ttnote">${termEsc(B.city_note)}</p>
  <p class="ttnote">내포신도시 쪽은 <b>510번</b>(내포신도시환승센터 ↔ 예산종합버스터미널)이 잇습니다. 환승센터 출발 첫차 10:00 · 막차 21:50(국가대중교통정보센터 노선 정보)입니다.</p>`;
}
function renderInter(){
  const B = DATA.bus, T = B.train;
  el.count.innerHTML = `<b>${(B.inter || []).length}</b>개 시외 노선 · 기차 ${T.rows.length}개 구간`;
  el.list.innerHTML = `
  <div class="tlist">
    ${(B.inter || []).map(r => `<article class="tcard" data-open="true">
      <div class="tc-h"><span class="tbadge ${r.kind === '고속' ? 'fx' : 'ix'}">${termEsc(r.kind)}</span>
        <b class="tc-d">${termEsc(r.dest)}</b></div>
      <p class="tc-m">${termEsc(r.dur)}</p>
      <div class="tdirs"><div class="tdir"><div class="tc-times">${termEsc(r.times)}</div></div></div>
    </article>`).join('')}
  </div>
  <p class="bupd"><span class="bchip">2026-12-04 확인</span> ${termEsc(B.inter_src)}</p>
  <h3 class="grp-h" style="margin-top:26px">장항선 예산역 · 삽교역</h3>
  <div class="tlist">
    ${T.rows.map(r => `<article class="tcard" data-open="true">
      <div class="tc-h"><span class="tbadge ix">기차</span><b class="tc-d">${termEsc(r.from)}</b></div>
      <p class="tc-m">${termEsc(r.count)} · ${termEsc(r.first)} ~ ${termEsc(r.last)} · ${termEsc(r.dur)}</p>
      <div class="tdirs"><div class="tdir"><div class="tc-times">${termEsc(r.fare)}</div></div></div>
    </article>`).join('')}
  </div>
  <p class="ttnote">${termEsc(T.note)}</p>
  <p class="bupd"><span class="bchip">출처</span> ${termEsc(T.src)}</p>`;
}
function renderBus(){
  if (state.sub === 'train' || state.sub === 'inter') renderInter();
  else renderCity();
}
'''

# ── 6-0. 탭 전환 상단 스크롤 — sticky .toolbar 의 offsetTop 오작동 수정 ──
#   offsetTop 은 흐름상 위치라서 위에 붙은 특가 띠(dock) 높이를 반영하지 못하고,
#   스크롤 중에는 실제 화면 위치와도 어긋난다. 잠깐 맨 위로 올려 툴바의 흐름상
#   위치를 잰 뒤 그 지점으로 맞추는 scrollListTop() 으로 교체한다.
_SCROLL_OLD = """  const tb = document.querySelector('.toolbar');
  if (window.scrollY > tb.offsetTop) window.scrollTo({ top: tb.offsetTop, behavior:'smooth' });
}"""
_SCROLL_NEW = """  scrollListTop();
}

function scrollListTop(){
  const tb = document.querySelector('.toolbar');
  if (!tb) return;
  const stick = parseFloat(getComputedStyle(tb).top) || 0;
  if (tb.getBoundingClientRect().top > stick + 1) return;
  const de = document.documentElement, keep = de.style.scrollBehavior;
  de.style.scrollBehavior = 'auto';
  void de.offsetHeight;  /* 스타일을 지금 반영 — 미루면 html 의 scroll-behavior:smooth 가 그대로 먹어 부드럽게 흘러간다 */
  window.scrollTo({ top: 0, behavior: 'auto' });
  const y = Math.round(tb.getBoundingClientRect().top);
  /* 툴바는 top:stick 에 붙어 있으니 그만큼 빼야 목록 첫 줄이 툴바 밑에 가리지 않는다 */
  if (y > stick) window.scrollTo({ top: y - stick, behavior: 'auto' });
  de.style.scrollBehavior = keep;
}"""
assert s.count(_SCROLL_OLD) == 1, 'scroll fix target not found: %d' % s.count(_SCROLL_OLD)
s = s.replace(_SCROLL_OLD, _SCROLL_NEW)

# ── 6. 렌더러 직접 패치 (문자열 정확 일치) ─────────────────
s = s.replace("const fn = key.indexOf('park_') === 0 ? parkCard : (key === '1h' || key === '2h') ? kidCard : placeCard;",
              "const fn = key.indexOf('park_') === 0 ? parkCard : (key === '1h' || key === '2h' || key === '예산') ? kidCard : placeCard;")
s = s.replace("""  if (state.tier === 'bus'){
    if (!TERM_ROUTES.length && !BUS_SW.length){
      el.subs.classList.remove('on'); el.subs.innerHTML = ''; return;
    }
    el.subs.classList.add('on');
    el.subs.innerHTML = chipRow(null, TIERS.find(x => x.id === 'bus').subs
      .map(([id, label]) => [id, label, busCount(id), state.sub === id]), 'sub', 'split2');
    return;
  }""",
"""  if (state.tier === 'bus'){
    el.subs.classList.add('on');
    el.subs.innerHTML = chipRow(null, TIERS.find(x => x.id === 'bus').subs
      .map(([id, label]) => [id, label, busCount(id), state.sub === id]), 'sub');
    return;
  }""")

s = s.replace("const where = state.tier === 'all' ? '' : `<span class=\"where\">${t.label}${subLabel ? ' · ' + subLabel : ''}</span> `;",
              "const where = state.tier === 'all' ? '' : `<span class=\"where\">${t.label.replace(/^[^가-힣]+/, '')}${subLabel ? ' · ' + subLabel : ''}</span> `;")
s = s.replace("<dt>${isPark ? '이용' : '영업'}</dt>", "<dt>${isPark ? '이용' : ((p.cat === 'clinic' || p.cat === 'pharm') ? '진료' : '영업')}</dt>")

i = s.rindex('</script>')
s = s[:i] + EXTRA_JS + '\n' + s[i:]


# ── 5. 남은 당진 문구 정리 ─────────────────────────────────
s = s.replace("clinic:'병의원·약국 목록을 확인해 채우는 중입니다.',", "clinic:'병의원·약국 목록을 확인해 채우는 중입니다.',")
s = s.replace("deal:'당진·서산권 매장이 있는 프랜차이즈 할인·이벤트를 확인해 채우는 중입니다.',", "deal:'할인·이벤트를 확인해 채우는 중입니다.',")
s = s.replace("bus:'당진 시내버스·시외버스 시간표를 확인해 채우는 중입니다.'", "bus:'농어촌버스·시외버스 시간표를 확인해 채우는 중입니다.'")
s = s.replace("const NS_DEF = { lat: 36.8936, lng: 126.6291 };   /* 당진 시내 중심(당진시청) — 위치를 못 받을 때 */",
              "const NS_DEF = { lat: 36.6794, lng: 126.8449 };   /* 예산읍 중심(예산군청) — 위치를 못 받을 때 */")
s = s.replace('당진 시내 중심(당진시청) 기준으로 보여드립니다', '예산읍 중심(예산군청) 기준으로 보여드립니다')
s = s.replace("('당진 ' + name)", "('예산 ' + name)")
s = s.replace("'당진 ' + name + '번버스'", "'예산 ' + name + '번버스'")
s = s.replace("encodeURIComponent('당진 ' + s.n)", "encodeURIComponent('예산 ' + s.n)")
s = s.replace("encodeURIComponent(no + '번버스 당진')", "encodeURIComponent(no + '번버스 예산')")
s = s.replace("encodeURIComponent(num + '번버스 당진')", "encodeURIComponent(num + '번버스 예산')")

open(OUT, 'w', encoding='utf-8').write(s)
print('written', OUT, len(s))

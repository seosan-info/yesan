# -*- coding: utf-8 -*-
"""예산 생활정보 사이트 빌드 — seosan-info/seosancity 최신 main 을 기준 템플릿으로 삼는다.

  입력: ../../seosancity/index.html (템플릿), data_yesan.json, bus_yesan.json
  출력: ../../yesan/index.html  (+ sw.js, manifest.json, 아이콘, og.jpg, banner.jpg 복제)

빌드 방식: 템플릿에서 '예산'과 무관한 부분(구조·CSS·렌더러)은 그대로 두고,
지역명·데이터·히어로 타지역 버튼·버스/할인 코드만 바꾼다. 치환 대상이 사라지면
assert 로 멈춘다(템플릿이 바뀌면 조용히 옛 화면이 나가지 않도록).
"""
import json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
WY = os.path.abspath(os.path.join(HERE, '..'))
WS = os.path.abspath(os.path.join(WY, '..'))
TPL = os.path.join(WS, 'seosancity', 'index.html')
OUT = os.path.join(WY, 'index.html')


def jload(p):
    return json.load(open(p, encoding='utf-8'))


def dump(o):
    return json.dumps(o, ensure_ascii=False, separators=(', ', ': '))


D = jload(os.path.join(HERE, 'data_yesan.json'))
B = jload(os.path.join(HERE, 'bus_yesan.json'))

DATA_JS = 'const DATA = ' + dump(D) + ';'
BUS_JS = 'const BUS = ' + dump({'city': B['city'], 'stops': B['stops']}) + ';'
ROUTES_JS = 'const ROUTE_NOS = ' + dump([r['no'] for r in B['city']]) + ';'
TERM_INFO_JS = 'const TERM_INFO = ' + dump(B['term']) + ';'
TERM_ROUTES_JS = 'const TERM_ROUTES = ' + dump(B['inter']) + ';'

FORM = ('https://docs.google.com/forms/d/e/1FAIpQLSefxkluYM6Zz8fv6xk2s-F1BMDFyric_NjiFbKfHNaK-ny4jw/'
        'viewform?usp=pp_url&entry.1841348271=%EC%98%88%EC%82%B0%20%EC%82%BD%EA%B5%90%C2%B7%EC%98%88%EC%82%B0%EC%9D%8D')

N_PLACE = D['meta']['n_place'] + D['meta']['n_park']

CNT = {}
for _p in D['places']:
    CNT[_p['g']] = CNT.get(_p['g'], 0) + 1
N_MED = CNT.get('clinic', 0) + CNT.get('pharm', 0)
N_MART = sum(v for k, v in CNT.items() if k.startswith('mart_'))
N_FIT = sum(v for k, v in CNT.items() if k.startswith('fit_'))
N_PARK = sum(v for k, v in CNT.items() if k.startswith('park_'))
N_KID = len(D['kids'])
N_EV = len(D['events'])
N_DEAL = len(D['deals']['brands'])
N_CITY = len(B['city'])
N_ALL = N_MED + N_MART + N_FIT + N_PARK

TITLE = f"예산 생활정보 | 병의원·약국·마트·운동 {N_ALL}곳 · 축제·공연 {N_EV}건"
DESC = (f"충남 예산군 삽교읍·예산읍 생활 정보를 한 장에. 병의원·약국 {N_MED}, 마트·시장 {N_MART}, "
        f"운동·체육 {N_FIT}, 놀이터·키즈 {N_PARK}곳, 차로 1시간 안 아이 나들이 {N_KID}곳, "
        f"2026년 12월~2027년 2월 축제·공연 {N_EV}건, 12월 할인·이벤트 {N_DEAL}개 브랜드, "
        f"예산 농어촌버스 {N_CITY}개 노선까지 2026년 12월 5일 기준 공식 자료와 지도 교차확인으로 정리했습니다.")

TOWN_CSS = """/* ── 동네 필터 ─────────────────────────────────────────── */
.townrow{display:flex;gap:6px;margin:10px 0 2px;flex-wrap:wrap}
.townrow button{appearance:none;border:1px solid var(--line);background:#fff;color:var(--ink2);
  font:inherit;font-size:12.8px;font-weight:700;letter-spacing:-.02em;padding:7px 13px;border-radius:999px;
  cursor:pointer;transition:.15s;white-space:nowrap}
.townrow button:hover{border-color:var(--green-l)}
.townrow button[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff}
@media (max-width:420px){.townrow button{font-size:12.2px;padding:7px 11px}}
</style>
"""

TOWN_HTML = """    <div class="townrow" id="townrow" role="group" aria-label="동네 선택">
      <button type="button" data-town="all" aria-pressed="true">전체</button>
      <button type="button" data-town="삽교(내포)" aria-pressed="false">삽교(내포)</button>
      <button type="button" data-town="예산읍" aria-pressed="false">예산읍</button>
    </div>
"""

HERO_HTML = """      <div class="hero-cta">
        <a class="go" href="https://seosan-info.github.io/naepo/" rel="noopener" aria-label="내포·홍성 생활정보로 이동">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.2s6.6-5.9 6.6-10.6a6.6 6.6 0 1 0-13.2 0C5.4 15.3 12 21.2 12 21.2Z"/><circle cx="12" cy="10.2" r="2.4"/></svg>
          내포·홍성
        </a>
        <a class="go" href="https://seosan-info.github.io/boryeong/" rel="noopener" aria-label="보령 시내권 생활정보로 이동">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.2s6.6-5.9 6.6-10.6a6.6 6.6 0 1 0-13.2 0C5.4 15.3 12 21.2 12 21.2Z"/><circle cx="12" cy="10.2" r="2.4"/></svg>
          보령
        </a>
      </div>
"""

# ── 버스: 예산 시내(농어촌버스) 화면 + 정류장 찾기 패널 ───────────────────
BUS_CITY_JS = r"""function busCount(sub){
  if (sub === 'inter') return TERM_ROUTES.length;
  return (BUS.city || []).length;
}
function renderBus(){ if (state.sub === 'inter') renderInter(); else renderCity(); }

function renderCity(){
  const rows = BUS.city || [];
  el.count.innerHTML = `<b>${rows.length}</b>개 노선 <span class="where">· 예산종합터미널 출발</span>`;
  const cards = rows.map(r => {
    const times = (r.times || []).map(t => `<span class="tt">${t}</span>`).join('');
    const dest = String(r.dest || '').split('.').filter(Boolean).join(' · ');
    return `<article class="card" data-cat="busroute" data-g="city" style="--c:#2f6b8f;--tint:#e8f1f6">
      <div class="card-top">
        <span class="ico">${svg('bus')}</span>
        <div class="card-id"><h3>${r.no}번</h3><span class="chip">농어촌버스 · ${(r.times || []).length}회</span></div>
        ${favBtn('cbus:' + r.no)}
      </div>
      <div class="badges"><span class="badge">첫차 ${r.first || '—'}</span><span class="badge">막차 ${r.last || '—'}</span></div>
      <p class="desc">${dest} 방면</p>
      <div class="tc-times many">${times}</div>
      <div class="acts"><button class="btn solid" type="button" data-route="${r.no}">${svg('pin')}노선도</button>${liveBtn(r.no, 'btn')}</div>
    </article>`;
  }).join('');
  el.list.innerHTML = nsShell()
    + `<h2 class="grp" style="--tint:#e8f1f6;--c:#2f6b8f"><span class="gi">${svg('bus')}</span>농어촌버스 ${rows.length}개 노선<span class="gn">예산종합터미널 출발</span><span class="rule"></span></h2>`
    + `<p class="nstop-guide" style="margin:0 0 10px">${B_NOTE_CITY}</p>`
    + `<div class="grid">${cards}</div>`
    + `<p class="nstop-upd" style="margin-top:14px">출처 · ${B_SRC_CITY}</p>`;
  nstopBind();
}
"""

STOP_JS = r"""/* ══ 📍 예산 정류장 찾기 (정류장 이름 → 지도) ══════════════════════
   · 예산 농어촌버스는 TAGO(도시코드 34370)에 정류장·도착정보가 올라와 있다.
     이 패널은 확인된 정류장 위치를 보여주고, 모달에서 실시간 도착을 붙인다(bus_tago.js). */
function nstopStop(){}
function nstopStart(){}
function nsPad(n){ return (n < 10 ? '0' : '') + n; }
function nsClock(){ const d = new Date(Date.now() + 9 * 3600 * 1000); return nsPad(d.getUTCHours()) + ':' + nsPad(d.getUTCMinutes()); }
const BSTOP = { q: '' };
const BSTOP_HUB = ['예산종합터미널', '쌍송정류장', '예산역'];
const bstopEsc = s => String(s == null ? '' : s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
function bstopList(){
  const q = String(BSTOP.q || '').replace(/\s+/g, '');
  return (BUS.stops || []).filter(s => !q || String(s.name).replace(/\s+/g, '').indexOf(q) > -1);
}
function nsShell(){
  return '<section class="nstop" id="nstop" aria-labelledby="nstopT">'
    + '<p class="nstop-live" id="nstopLive"><i class="live-dot" aria-hidden="true"></i><b>정류장</b> '
    + '<span id="nstopLiveTxt">이름으로 찾으면 위치와 실시간 도착을 함께 보여드립니다</span></p>'
    + '<div class="nstop-h"><h2 id="nstopT"><span aria-hidden="true">📍</span>예산 정류장 찾기'
    + '<span class="nstop-top">위치 · 도착</span></h2></div>'
    + '<div class="nstop-find">'
    + '<div class="nstop-search" id="nstopSearch">'
    + '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="10.8" cy="10.8" r="6.6"/><path d="m15.7 15.7 4.6 4.6"/></svg>'
    + '<input id="nstopQ" type="search" inputmode="search" autocomplete="off" placeholder="정류장 이름 (예: 터미널, 삽교역)" aria-label="정류장 이름 검색">'
    + '<button class="nstop-qc" type="button" id="nstopQc" aria-label="검색어 지우기">×</button>'
    + '</div>'
    + '<div class="nstop-hubs" role="group" aria-label="주요 거점">'
    + BSTOP_HUB.map((t, i) => '<button type="button" class="nstop-hub" data-ns-hub="' + i + '" aria-pressed="false">' + bstopEsc(t) + '</button>').join('')
    + '</div></div>'
    + '<div id="nstopBody"></div>'
    + '<p class="nstop-upd">정류장을 열면 예산 농어촌버스 실시간 도착이 나옵니다(국토부 TAGO 예산군, 30초 갱신). '
    + '운행 시간(첫차~막차)이 아니면 비어 있을 수 있고, 노선 전체 차량 위치는 카카오맵에서 ‘예산 544번버스’처럼 검색하면 볼 수 있습니다.</p>'
    + '</section>';
}
function bstopPaint(){
  const box = document.getElementById('nstopBody');
  if (!box) return;
  const list = bstopList();
  if (!list.length){
    box.innerHTML = '<p class="nstop-empty">‘' + bstopEsc(BSTOP.q) + '’ 이름의 정류장이 없습니다. 다른 낱말로 찾아보세요.</p>';
    return;
  }
  box.innerHTML = '<ul class="bstops">' + list.map(s => {
    const hub = BSTOP_HUB.indexOf(s.name) > -1;
    return '<li><span class="bsn">' + bstopEsc(s.name) + (hub ? '<i>거점</i>' : '') + '</span>'
      + '<span class="bsa">' + bstopEsc(String(s.addr || '').replace(/^충청남도 예산군 /, '')) + '</span>'
      + '<button type="button" class="bsgo" data-stop-map data-nm="' + bstopEsc(s.naver_name || s.name) + '" data-no="' + bstopEsc(s.no || '') + '"'
      + ' data-lat="' + (s.lat == null ? '' : s.lat) + '" data-lng="' + (s.lng == null ? '' : s.lng) + '"'
      + ' aria-label="' + bstopEsc(s.name) + ' 위치 지도 보기">지도</button></li>';
  }).join('') + '</ul>';
}
function bstopBind(){
  const q = document.getElementById('nstopQ');
  const qw = document.getElementById('nstopSearch');
  const qc = document.getElementById('nstopQc');
  if (q && !q.dataset.bsBound){
    q.dataset.bsBound = '1';
    q.addEventListener('input', () => {
      BSTOP.q = q.value;
      if (qw) qw.classList.toggle('has-q', !!q.value);
      bstopPaint();
    });
  }
  if (qc && !qc.dataset.bsBound){
    qc.dataset.bsBound = '1';
    qc.addEventListener('click', () => {
      if (q){ q.value = ''; q.focus(); }
      BSTOP.q = '';
      if (qw) qw.classList.remove('has-q');
      bstopPaint();
    });
  }
  document.querySelectorAll('.nstop-hub').forEach((b, i) => {
    if (b.dataset.bsBound) return;
    b.dataset.bsBound = '1';
    b.addEventListener('click', () => {
      const name = BSTOP_HUB[i];
      const st = (BUS.stops || []).filter(s => s.name === name)[0];
      document.querySelectorAll('.nstop-hub').forEach(x => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      if (st) smOpen(st.naver_name || st.name, st.no || '', st.lat, st.lng);
      const txt = document.getElementById('nstopLiveTxt');
      if (txt) txt.textContent = '‘' + name + '’ 위치를 지도로 열었습니다';
    });
  });
}
function nstopBind(){ bstopBind(); bstopPaint(); }
"""

CITY_ROUTE_JS = r"""let _cityRoutes = null;
function cityRouteList(){
  if (_cityRoutes) return _cityRoutes;
  _cityRoutes = (BUS.city || []).map(r => ({ no: r.no, via: String(r.dest || '').split('.').filter(Boolean).join(' · '), times: r.times || [] }));
  return _cityRoutes;
}
function cityRouteCard(r){
  return `<article class="card" data-cat="busroute" data-g="city" style="--c:#2f6b8f;--tint:#e8f1f6">
    <div class="card-top">
      <span class="ico">${svg('bus')}</span>
      <div class="card-id"><h3>${r.no}번 농어촌버스</h3><span class="chip">예산교통</span></div>
      ${favBtn('cbus:' + r.no)}
    </div>
    ${r.via ? `<p class="desc">${r.via} 방면</p>` : ''}
    <div class="acts"><button class="btn solid" type="button" data-route="${r.no}">${svg('pin')}노선도</button>${liveBtn(r.no, 'btn')}</div>
  </article>`;
}
"""

# ── 노선도 모달의 실시간 위치: 예산군(34370) 노선은 Worker action=loc 이 찾지 못한다.
#    노선번호 → routeId(getRouteNoList) → 차량 위치(BusLcInfoInqireService) 로 직접 받는다.
RL_LOAD_JS = r"""function rlLoad(no){
  if (!RM.on || RM.no !== no) return;
  const seq = ++RLOC.seq;
  bmTago('BusRouteInfoInqireService/getRouteNoList&routeNo=' + encodeURIComponent(no) + '&numOfRows=20')
    .then(j => {
      if (seq !== RLOC.seq || !RM.on || RM.no !== no) return;
      const ids = bmItems(j).filter(x => String(x.routeno).trim() === String(no))
        .map(x => String(x.routeid || '')).filter(Boolean).slice(0, 6);
      if (!ids.length){ rlRender([], null); return; }
      return Promise.all(ids.map(id =>
        bmTago('BusLcInfoInqireService/getRouteAcctoBusLcList&routeId=' + encodeURIComponent(id) + '&numOfRows=40')
          .then(j2 => bmItems(j2).map(b => { b._rid = id; return b; }))
          .catch(() => [])
      )).then(lists => {
        if (seq !== RLOC.seq || !RM.on || RM.no !== no) return;
        const items = [].concat.apply([], lists).filter(b => b && isFinite(Number(b.gpslati)));
        if (!items.length){ rlRender(items, null); return; }
        const idsIn = [];
        items.forEach(it => { const id = String(it._rid || it.routeid || ''); if (id && idsIn.indexOf(id) < 0) idsIn.push(id); });
        return Promise.all(idsIn.map(id => rlStops(id))).then(list => {
          if (seq !== RLOC.seq || !RM.on || RM.no !== no) return;
          const byId = {};
          idsIn.forEach((id, k) => { byId[id] = list[k]; });
          rlRender(items, byId);
          rlLiveRoute(list.filter(Boolean));
        });
      });
    })
    .catch(() => {
      if (seq !== RLOC.seq || !RM.on || RM.no !== no) return;
      if (RLOC.layer) RLOC.layer.clearLayers();
      rlStatus('err', '실시간 버스 위치를 불러오지 못했습니다 <span style="color:#9c7226">· 잠시 후 다시 시도합니다</span>', '');
    });
}
"""


def rep(s, old, new, label):
    assert old in s, '치환 실패: ' + label
    return s.replace(old, new, 1)


def rep_re(s, pat, new, label, flags=0):
    s2, n = re.subn(pat, new, s, count=1, flags=flags)
    assert n == 1, '정규식 치환 실패: ' + label
    return s2


def build():
    s = open(TPL, encoding='utf-8').read()

    # ── head ────────────────────────────────────────────────
    s = rep(s, '<title>서산 시내권 생활정보 | 병의원·약국·마트·놀이터 657곳 · 축제·공연 33건</title>',
            f'<title>{TITLE}</title>', 'title')
    s = rep_re(s, r'<meta name="description" content="[^"]*">',
               f'<meta name="description" content="{DESC}">', 'desc')
    s = rep(s, '<meta property="og:title" content="서산 생활정보 한 장 — 병의원·마트·놀이터부터 축제·공연까지">',
            '<meta property="og:title" content="예산 생활정보 한 장 — 병의원·마트·운동부터 축제·공연까지">', 'og:title')
    s = rep(s, '<meta property="og:description" content="서산 시내권 657곳 + 축제·공연 33건 + 버스노선표. 2026년 12월 4일 기준 공식 자료로 확인해 정리했습니다.">',
            f'<meta property="og:description" content="예산 삽교읍·예산읍 {N_ALL}곳 + 운동·체육 {N_FIT}곳 + 축제·공연 {N_EV}건 + 버스노선표. 2026년 12월 5일 기준 공식 자료로 확인해 정리했습니다.">', 'og:desc')
    s = s.replace('https://seosan-info.github.io/seosancity/', 'https://seosan-info.github.io/yesan/')
    s = rep(s, '<meta property="og:site_name" content="서산 시내권 생활정보">',
            '<meta property="og:site_name" content="예산 생활정보">', 'og:site_name')
    s = rep(s, '<img src="./banner.jpg" alt="햇살 좋은 동네 산책로를 가족이 걷는 모습을 그린 일러스트" width="1400" height="933" fetchpriority="high" decoding="async">',
            '<img src="./banner.jpg" alt="예당호 출렁다리와 사과밭, 황새가 있는 예산 시골마을을 그린 일러스트" width="1400" height="933" fetchpriority="high" decoding="async">', 'hero banner alt')
    s = rep(s, '<meta property="og:image:alt" content="호수공원을 걷는 가족 일러스트 — 서산 시내권 생활정보">',
            '<meta property="og:image:alt" content="동네 산책로를 걷는 가족 일러스트 — 예산 생활정보">', 'og:alt')
    s = rep(s, '<meta name="twitter:title" content="서산 생활정보 한 장 — 병의원·마트·놀이터부터 축제·공연까지">',
            '<meta name="twitter:title" content="예산 생활정보 한 장 — 병의원·마트·운동부터 축제·공연까지">', 'tw:title')
    s = rep(s, '<meta name="twitter:description" content="서산 시내권 657곳 + 축제·공연 33건 + 버스노선표. 2026년 12월 4일 기준 공식 자료로 확인해 정리했습니다.">',
            f'<meta name="twitter:description" content="예산 삽교읍·예산읍 {N_ALL}곳 + 운동·체육 {N_FIT}곳 + 축제·공연 {N_EV}건 + 버스노선표. 2026년 12월 5일 기준 공식 자료로 확인해 정리했습니다.">', 'tw:desc')

    # ── 상단 띠 문구(서산과 같은 문구 유지) · 히어로 ─────────────
    s = rep(s, '<h1><span class="mark">서산 시내권 생활정보</span></h1>',
            '<h1><span class="mark">예산 생활정보</span></h1>', 'hero h1')
    s = rep_re(s, r'      <div class="hero-cta">.*?\n      </div>\n', HERO_HTML, 'hero cta', re.S)

    # ── 동네 필터 ────────────────────────────────────────────
    s = rep(s, '</style>\n</head>', '.count{word-break:keep-all}\n.upd{font-size:11.2px}\n'
            + '.bstops{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}'
            + '.bstops li{display:flex;align-items:center;gap:8px;padding:8px 2px;border-bottom:1px solid var(--line2)}'
            + '.bstops li:last-child{border-bottom:0}'
            + '.bstops .bsn{font-size:13.6px;font-weight:750;letter-spacing:-.02em;white-space:nowrap}'
            + '.bstops .bsn i{font-style:normal;margin-left:5px;font-size:10.5px;font-weight:700;color:var(--green);background:var(--green-s);border-radius:999px;padding:2px 6px}'
            + '.bstops .bsa{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11.6px;color:var(--muted)}'
            + '.bstops .bsgo{flex:0 0 auto;appearance:none;border:1px solid var(--green-l);background:#fff;color:var(--green);font:inherit;font-size:11.8px;font-weight:750;padding:5px 10px;border-radius:8px;cursor:pointer}'
            + '.bstops .bsgo:hover{background:var(--green-s)}'
            + TOWN_CSS + '</head>', 'town css')
    s = rep(s, '    <div class="tabs" id="tabs" role="tablist" aria-label="큰 분류"></div>\n',
            '    <div class="tabs" id="tabs" role="tablist" aria-label="큰 분류"></div>\n' + TOWN_HTML, 'town html')

    # ── footer ──────────────────────────────────────────────
    s = rep(s, '<span class="upd">최종 업데이트 2026. 12. 04.</span>',
            '<span class="upd">최종 업데이트 2026. 12. 05.</span>', 'upd date')
    s = rep(s, '<span class="fl"><span class="fdot"></span>서산 시내권 생활정보 · 최종 업데이트 2026. 12. 04. · 네이버지도·카카오맵 교차확인</span>',
            '<span class="fl"><span class="fdot"></span>예산 생활정보 · 최종 업데이트 2026. 12. 05. · 네이버지도·카카오맵 교차확인</span>', 'footer')
    s = rep_re(s, r'href="https://docs\.google\.com/forms/d/e/[^"]*"', 'href="' + FORM + '"', 'footer form')
    s = rep(s, 'aria-label="정보 수정 제보 (새 탭, 구글 폼)"', 'aria-label="정보 수정 제보 (새 탭, 구글 폼)"', 'form label')

    # ── 데이터·버스 상수 ─────────────────────────────────────
    s = rep_re(s, r'const ROUTE_NOS = \[[^\]]*\];', ROUTES_JS, 'ROUTE_NOS')
    s = rep_re(s, r'const TERM_INFO = \{.*?\};', TERM_INFO_JS, 'TERM_INFO', re.S)
    s = rep_re(s, r'const TERM_ROUTES = \[.*?\];\n', TERM_ROUTES_JS + '\n', 'TERM_ROUTES', re.S)
    s = rep_re(s, r'const BUS = \{.*?\};\n', BUS_JS + '\n', 'BUS', re.S)
    s = rep_re(s, r'const DATA = \{.*?\};\n', DATA_JS + '\n', 'DATA', re.S)

    # ── 화면 문구·설정 ───────────────────────────────────────
    s = rep(s, "const STAT_URL = 'https://pickle-office-hwan-default-rtdb.asia-southeast1.firebasedatabase.app/site_stats/seosancity.json';",
            "const STAT_URL = 'https://pickle-office-hwan-default-rtdb.asia-southeast1.firebasedatabase.app/site_stats/yesan.json';", 'STAT_URL')
    # 조회수 제외 키 — 같은 origin(seosan-info.github.io)의 성연·서산·당진·내포는 'site_notrack'을 쓴다.
    # 예산 초기 버전이 쓰던 'stat_notrack'도 함께 읽고 함께 남겨, 어느 사이트에서 ?notrack=1 을 눌러도 모두 빠지게 한다.
    s = rep(s, "const STAT_ME_KEY = 'stat_ignore_me';\nconst STAT_NT_KEY = 'stat_notrack';",
            "const STAT_ME_KEY = 'stat_ignore_me';\n"
            "const STAT_NT_KEY = 'site_notrack';      /* 공통 키 — 성연·서산·당진·내포와 같음 */\n"
            "const STAT_NT_OLD = 'stat_notrack';      /* 예산 초기 키 — 함께 읽고 함께 지운다 */", 'STAT keys')
    s = s.replace('Firebase RTDB(site_stats/seosancity)', 'Firebase RTDB(site_stats/yesan)')
    s = rep(s, "const FAV_KEY = 'seosancity_favs';", "const FAV_KEY = 'yesan_favs';", 'FAV_KEY')
    stat_js = open(os.path.join(HERE, 'js', 'stat.js'), encoding='utf-8').read()
    s = rep_re(s, r"function statMeSetup\(\)\{.*?\nfunction statOff\(\)\{.*?\nfunction ", stat_js + "function ", 'stat block', re.S)
    s = rep(s, "const EV_SUBS = ['축제·행사', '공연', '전시'];",
            "const EV_SUBS = ['축제·행사', '공연', '체험·프로그램'];", 'EV_SUBS')
    # 나들이 밴드(군내 · 1시간 · 2시간)
    s = rep(s, "subs:[['1h','1시간 내'],['2h','1~2시간 내'],['indoor','복합몰·실내']]",
            "subs:[['예산','군내'],['1h','1시간 내'],['2h','1~2시간 내'],['indoor','복합몰·실내']]", 'kids subs')
    s = rep(s, "subs:[['대형마트·슈퍼','대형마트·슈퍼'],['동네마트·식자재','동네마트·식자재'],['편의점','편의점'],['생활·편의','생활·편의']]",
            "subs:[['대형마트·슈퍼','대형마트·슈퍼'],['동네마트·식자재','동네마트·식자재'],['전통시장','전통시장'],['편의점','편의점'],['생활·편의','생활·편의']]", 'mart subs')
    s = rep(s, "park_play:{ c:'#3f7f4f', tint:'#eaf3ec', icon:'park' },",
            "park_play:{ c:'#3f7f4f', tint:'#eaf3ec', icon:'park' },\n  mart_market:{ c:'#7a5a2f', tint:'#f4efe5', icon:'mart' },", 'META mart_market')
    s = rep(s, "park_play:'근린공원 · 놀이터', park_kids:'키즈카페 · 실내놀이터',",
            "park_play:'근린공원 · 놀이터', park_kids:'키즈카페 · 실내놀이터', mart_market:'전통시장',\n  '예산':'예산군 안 시골 마을·계곡·체험',", 'GROUP_TITLE')
    s = rep(s, "  mart:['mart_big','mart_small','mart_cvs','mart_life'],",
            "  mart:['mart_big','mart_small','mart_market','mart_cvs','mart_life'],", 'BLOCKS mart')
    s = rep(s, "  kids:['1h','2h'],", "  kids:['예산','1h','2h'],", 'BLOCKS kids')
    s = rep(s, "  all:['clinic','pharm','mart_big','mart_small','mart_cvs','mart_life',",
            "  all:['clinic','pharm','mart_big','mart_small','mart_market','mart_cvs','mart_life',", 'BLOCKS all mart')
    s = rep(s, "'park_play','park_kids','1h','2h'],", "'park_play','park_kids','예산','1h','2h'],", 'BLOCKS all kids')
    s = rep(s, "'1h':'서산 시내권에서 차로 1시간 이내', '2h':'서산 시내권에서 차로 1시간 ~ 2시간'",
            "'예산':'예산군 안 시골 마을·계곡·체험', '1h':'예산읍에서 차로 1시간 이내', '2h':'예산읍에서 차로 1시간 ~ 2시간'", 'GROUP_TITLE kids')
    s = rep(s, "  if (key === '1h' || key === '2h'){", "  if (key === '1h' || key === '2h' || key === '예산'){", 'blockItems band')
    s = rep(s, "  const matchQ = o => {\n    if (!q) return true;",
            "  const matchQ = o => {\n    if (state.town !== 'all' && !isKid(o) && String(o.town || '') !== state.town) return false;\n    if (!q) return true;", 'town filter blockItems')
    s = rep(s, "    const fn = (key === '1h' || key === '2h') ? kidCard : placeCard;",
            "    const fn = (key === '1h' || key === '2h' || key === '예산') ? kidCard : placeCard;", 'renderPlaces fn')
    s = rep(s, "  const band = k.band === '1h'\n    ? `<span class=\"badge time\">${svg('car')}차 ${k.min}분</span>`\n    : `<span class=\"badge h2b\">${svg('car')}차 ${k.min}분</span>`;",
            "  const band = k.band === '1h'\n    ? `<span class=\"badge time\">${svg('car')}차 ${k.min}분</span>`\n    : (k.band === '예산'\n      ? `<span class=\"badge time\">${svg('car')}군내 · 차 ${k.min}분</span>`\n      : `<span class=\"badge h2b\">${svg('car')}차 ${k.min}분</span>`);", 'kidCard band')
    s = s.replace("p.jibun.replace(/^충남 서산시 /, '')", "p.jibun.replace(/^충\\w* ?예산군 /, '')")

    # ── 할인 카드: 지역명 + 다지점 네이버지도 버튼 ────────────────
    s = rep(s, "const kakaoBusUrl = no => 'https://map.kakao.com/?map_type=TYPE_MAP&mode=bus&urlLevel=10&urlX=366857&urlY=939705&q=' + encodeURIComponent('서산 ' + no + '번버스');",
            "const kakaoBusUrl = no => 'https://map.kakao.com/?map_type=TYPE_MAP&mode=bus&urlLevel=10&q=' + encodeURIComponent('예산 ' + no + '번버스');", 'kakaoBusUrl')
    s = rep(s, '<span class="chip">${b.catLabel} · 서산 시내권 ${b.stores.length}곳</span>',
            '<span class="chip">${b.catLabel} · 예산 ${b.stores.length}곳</span>', 'deal chip')
    s = rep(s, '<b>서산 시내권 ${b.stores.length}곳</b>', '<b>예산 ${b.stores.length}곳</b>', 'deal brhead')
    # 다지점 브랜드: 지점마다 네이버·카카오 링크, 하단은 '지역 전체 지점' 검색(2026-12-05 공통 규격)
    s = rep(s, "const multi = b.stores.length > 3;",
            "const multi = b.stores.length > 3;\n"
            "  const many = b.stores.length > 1;\n"
            "  const areaQ = '예산군 ' + b.name;\n"
            "  const bmap = many ? ('https://map.naver.com/p/search/' + encodeURIComponent(areaQ)) : null;\n"
            "  const kmap = many ? ('https://map.kakao.com/?q=' + encodeURIComponent(areaQ)) : null;", 'deal bmap')
    s = rep(s, """  const rows = b.stores.map((s, i) =>
    `<li data-more="${i >= 3 ? '1' : '0'}"${i >= 3 ? ' hidden' : ''}><span class="bn">${s.n}</span><span class="bh">${s.hours}</span></li>`).join('');""",
            """  const rows = b.stores.map((s, i) => {
    const kk = /kakao\\.com/.test(s.kakao || '') ? s.kakao
      : 'https://map.kakao.com/?q=' + encodeURIComponent(s.n + ' 예산');
    const links = many
      ? `<span class="blm"><a class="nv" href="${s.naver || ('https://map.naver.com/p/search/' + encodeURIComponent(s.n + ' 예산'))}" target="_blank" rel="noopener" aria-label="${s.n} 네이버지도">네이버</a><a class="kk" href="${kk}" target="_blank" rel="noopener" aria-label="${s.n} 카카오맵">카카오</a></span>`
      : '';
    return `<li data-more="${i >= 3 ? '1' : '0'}"${i >= 3 ? ' hidden' : ''}><span class="bn">${s.n}</span><span class="bh">${s.hours}</span>${links}</li>`;
  }).join('');""", 'deal rows map')
    s = rep(s, """      <a class="btn" href="${st.kakao}" target="_blank" rel="noopener"><span class="brand k" aria-hidden="true"></span>카카오맵</a>
      <a class="btn" href="${st.naver}" target="_blank" rel="noopener"><span class="brand n" aria-hidden="true"></span>네이버지도</a>
    </div>
  </article>`;
}
function renderDeals(){""",
            """      <a class="btn" href="${kmap || st.kakao}" target="_blank" rel="noopener"><span class="brand k" aria-hidden="true"></span>카카오맵${kmap ? ' (지점 전체)' : ''}</a>
      <a class="btn" href="${bmap || st.naver}" target="_blank" rel="noopener"><span class="brand n" aria-hidden="true"></span>네이버지도${bmap ? ' (지점 전체)' : ''}</a>
    </div>
  </article>`;
}
function renderDeals(){""", 'deal map buttons')

    s = rep(s, "    : `<span class=\"badge perf\">${svg('ev')}${e.tlabel === '전시' ? '전시' : '공연'}</span>`;",
            "    : `<span class=\"badge perf\">${svg('ev')}${e.tlabel === '전시' ? '전시' : (e.tlabel === '체험·프로그램' ? '체험·프로그램' : '공연')}</span>`;", 'event badge label')

    # ── 버스 화면 교체 ────────────────────────────────────────
    s = rep_re(s, r"function busCount\(sub\)\{.*?\n  nstopBind\(\);\n\}\n", BUS_CITY_JS, 'renderCity', re.S)
    s = rep_re(s, r"/\* ══ 📍 내 위치 가까운 버스정류장.*?\nfunction nstopBind\(\)\{.*?\n\}\n",
               lambda m: STOP_JS, 'nstop block', re.S)
    s = rep_re(s, r"let _cityRoutes = null;\nfunction cityRouteList\(\)\{.*?\n\}\nfunction cityRouteCard\(r\)\{.*?\n\}\n",
               lambda m: CITY_ROUTE_JS, 'cityRoute', re.S)

    # TERM_KINDS 에 기차 추가 + 기차 색
    s = rep(s, "subs:[['city','시내버스'],['inter','시외·고속·공항']]",
            "subs:[['city','시내버스'],['inter','시외·고속·기차']]", 'bus subs label')
    s = rep(s, "const TERM_KINDS = [['고속','고속'],['시외','시외'],['공항','공항']];",
            "const TERM_KINDS = [['고속','고속'],['시외','시외'],['공항','공항'],['기차','기차']];", 'TERM_KINDS')
    s = rep(s, "'서산터미널 시외·고속·공항'", "'예산종합터미널 시외·고속·공항·기차'", 'fav bus label')

    # ── 동네 필터 동작 ───────────────────────────────────────
    s = rep(s, "const state = { tier:'clinic', sub:'all', evm:'all', evt:'all', q:'', pos:null };",
            "const state = { tier:'clinic', sub:'all', evm:'all', evt:'all', q:'', pos:null, town:'all' };", 'state town')
    s = rep(s, "const _inSub0 = inSub;\ninSub = function(o, tier, sub){",
            """const _inTier0 = inTier;
inTier = function(o, tier){
  if (!_inTier0(o, tier)) return false;
  if (state.town === 'all') return true;
  if (isKid(o)) return true;                       /* 나들이는 지역 필터를 쓰지 않는다 */
  return String(o.town || '') === state.town;
};
const _inSub0 = inSub;
inSub = function(o, tier, sub){""", 'town filter inTier')
    s = rep(s, "document.getElementById('totop').addEventListener('click', e => {",
            """(function(){
  const row = document.getElementById('townrow');
  if (!row) return;
  row.addEventListener('click', e => {
    const b = e.target.closest('button[data-town]');
    if (!b) return;
    state.town = b.dataset.town;
    row.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    renderAll();
  });
})();
document.getElementById('totop').addEventListener('click', e => {""", 'town bind')

    # ── 예산 실시간 버스(TAGO 34370): 정류장 도착정보·노선 위치 ───────
    bus_js = open(os.path.join(HERE, 'js', 'bus_tago.js'), encoding='utf-8').read()
    s = rep(s, 'renderAll();\ntry{ statMeSetup(); }catch(e){}',
            bus_js + '\nrenderAll();\ntry{ statMeSetup(); }catch(e){}', 'bus tago js')
    s = rep(s, "const TERM_BOOK = {\n  kobus: 'https://www.kobus.co.kr/mrs/rotinf.do',\n  bustago: 'https://www.bustago.or.kr/newweb/kr/ticket/ticket.do'\n};",
            "const TERM_BOOK = {\n  kobus: 'https://www.kobus.co.kr/mrs/rotinf.do',\n  bustago: 'https://www.bustago.or.kr/newweb/kr/ticket/ticket.do',\n  korail: 'https://www.letskorail.com/'      /* 기차: 코레일 예매 */\n};", 'TERM_BOOK korail')
    s = rep(s, "      <a class=\"tbook\" href=\"${TERM_BOOK[r.book]}\" target=\"_blank\" rel=\"noopener\">예매하기</a>",
            "      <a class=\"tbook\" href=\"${TERM_BOOK[r.book] || TERM_BOOK.bustago}\" target=\"_blank\" rel=\"noopener\">${r.kind === '기차' ? '코레일 예매' : '예매하기'}</a>", 'tbook label')
    # 대전 노선처럼 확인한 시각이 하루 편수보다 적으면 '하루 1회'라고 단정하지 않는다
    s = rep(s, "    || (TERM_ST.band === 'all' ? '하루 ' + total + '회' : termBandLabel(TERM_ST.band) + ' ' + shown + '회');",
            "    || (r.kind === '기차' ? ''\n      : (r.partial ? '일부 시각만 표시'\n        : (TERM_ST.band === 'all' ? '하루 ' + total + '회' : termBandLabel(TERM_ST.band) + ' ' + shown + '회')));", 'partial counts')
    s = rep(s, "bmKakao.href = (r.k || ('https://map.kakao.com/?q=' + encodeURIComponent(no + '번버스 서산')));",
            "bmKakao.href = (r.k || ('https://map.kakao.com/?q=' + encodeURIComponent(no + '번버스 예산')));", 'kakao fallback 1')
    s = rep(s, "bmKakao.href = 'https://map.kakao.com/?q=' + encodeURIComponent(num + '번버스 서산');",
            "bmKakao.href = 'https://map.kakao.com/?q=' + encodeURIComponent(num + '번버스 예산');", 'kakao fallback 2')
    # 노선 번호의 -2 같은 가지번호를 버리지 않는다(544와 544-2는 다른 노선)
    s = rep(s, "const routeKey = no => String(no || '').replace(/[^0-9]/g, '');",
            "const routeKey = no => String(no || '').replace(/[^0-9-]/g, '');", 'routeKey hyphen')
    s = rep(s, "  const num = String(no).replace(/[^0-9]/g, '');",
            "  const num = String(no).replace(/[^0-9-]/g, '');", 'bmDynRoute hyphen')
    s = rep(s, "  const key = String(no).replace(/[^0-9]/g, '');",
            "  const key = String(no).replace(/[^0-9-]/g, '');", 'rlStart hyphen')
    # bmOpen 이 rlStart·카카오맵 링크로 넘길 때도 가지번호(-2)를 버리지 않게
    s = rep(s, "  rlStart(String(no).replace(/[^0-9]/g, ''));",
            "  rlStart(String(no).replace(/[^0-9-]/g, ''));", 'bmOpen rlStart hyphen')
    s = rep(s, "  bmLive.href = kakaoBusUrl(String(no).replace(/[^0-9]/g, ''));",
            "  bmLive.href = kakaoBusUrl(String(no).replace(/[^0-9-]/g, ''));", 'bmOpen kakao hyphen')
    # ── 예산 TAGO 라이브: Worker 기본 도시코드가 서산(34050)이라
    #    path= 호출에는 예산군(34370)을 붙이고, 실시간 위치는 노선번호 → routeId → 차량 위치로 직접 받는다.
    s = rep(s, """function bmTago(p){
  return fetch(BM_API + '?path=' + p + '&_=' + Date.now(), { cache: 'no-store' })""",
            """const BM_CITY = '34370';      /* 국토부 TAGO · 예산군 */
function bmTago(p){
  const q = /[?&]cityCode=/.test(p) ? p : (p + '&cityCode=' + BM_CITY);
  return fetch(BM_API + '?path=' + q + '&_=' + Date.now(), { cache: 'no-store' })""", 'bmTago cityCode')
    s = rep(s, "fetch(RLOC.path + 'BusRouteInfoInqireService/getRouteAcctoThrghSttnList&routeId='",
            "fetch(RLOC.path + 'BusRouteInfoInqireService/getRouteAcctoThrghSttnList&cityCode=' + BM_CITY + '&routeId='", 'rlStops cityCode')
    s = rep(s, "byId[String(it.routeid || '')]", "byId[String(it._rid || it.routeid || '')]", 'rlDraw _rid')
    s = rep(s, "_map.setView([36.784, 126.452], 11);", "_map.setView([36.678, 126.845], 11);", 'map center yesan')
    s = rep_re(s, r"function rlLoad\(no\)\{.*?\n\}\nfunction rlStart\(no\)\{", RL_LOAD_JS + "\nfunction rlStart(no){", 'rlLoad tago', re.S)

    # ── 할인 카드 지점별 지도 링크 스타일 (384px에서도 줄바꿈만 되고 넘치지 않게)
    s = rep(s, '</style>\n</head>',
            '.brlist li{flex-wrap:wrap;gap:3px 8px}\n'
            '.brlist .bn{flex:1 1 auto;min-width:0}\n'
            '.brlist .blm{flex:0 0 auto;display:inline-flex;align-items:baseline;gap:4px;margin-left:auto}\n'
            '.brlist .blm a{font-size:10.3px;font-weight:750;letter-spacing:-.01em;line-height:1.45;padding:0 5px;border-radius:5px;'
            'border:1px solid var(--line2);background:#fff;text-decoration:none;white-space:nowrap;color:var(--muted)}\n'
            '.brlist .blm a.nv{color:#0a8a45}\n'
            '.brlist .blm a.kk{color:#7a5c12}\n'
            '@media(hover:hover){.brlist .blm a:hover{border-color:#ccd5cd;background:#fafaf6}}\n'
            '@media(max-width:420px){.brlist .blm a{font-size:9.8px;padding:0 4px}}\n'
            '.sm-arr{margin-top:2px;border:1px solid var(--line);border-radius:12px;background:#fbfdf9;padding:10px 12px}\n'
            '.sm-arr-h{display:flex;align-items:baseline;gap:8px}\n'
            '.sm-arr-h b{font-size:13px;font-weight:800;color:var(--ink)}\n'
            '.sm-arr-at{margin-left:auto;font-size:11px;color:var(--muted2);font-variant-numeric:tabular-nums}\n'
            '.sm-arr-list{list-style:none;margin:6px 0 0;padding:0;display:flex;flex-direction:column;gap:5px}\n'
            '.sm-arr-list li{display:flex;align-items:baseline;gap:8px;font-size:13px;line-height:1.35}\n'
            '.sm-arr-no{flex:0 0 auto;font-weight:800;color:var(--green)}\n'
            '.sm-arr-m{flex:0 0 auto;font-weight:750;color:var(--ink)}\n'
            '.sm-arr-s{font-size:11.5px;color:var(--muted2)}\n'
            '.sm-arr-e,.smarr-e,.smarr-l{font-size:12.5px;color:var(--muted);word-break:keep-all}\n'
            '.sm-arr-n{margin:7px 0 0;padding-top:6px;border-top:1px dashed var(--line);font-size:11.5px;color:var(--muted2)}\n'
            '</style>\n</head>', 'blm css')

    # 버스 출처 문구 (BUS 상수 뒤에 삽입)
    note = (B.get('note_city') or '').replace("'", "\\'")
    s = rep(s, BUS_JS + '\n',
            BUS_JS + "\nconst B_NOTE_CITY = '" + note + "';\nconst B_SRC_CITY = '" +
            (B.get('src_city') or '') + "';\n", 'bus note')

    open(OUT, 'w', encoding='utf-8').write(s)

    # manifest · sw (예산 이름으로)
    man = jload(os.path.join(WS, 'seosancity', 'manifest.json'))
    man['name'] = '예산 생활정보'
    man['short_name'] = '예산 생활정보'
    man['description'] = '병의원·약국·마트·운동부터 아이 나들이·축제·공연·버스노선표까지 한 장에.'
    json.dump(man, open(os.path.join(WY, 'manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    open(os.path.join(WY, 'sw.js'), 'w', encoding='utf-8').write(
        '/* 예산 생활정보 — 최소 서비스워커 (홈 화면에 추가 설치 조건)\n'
        ' *\n * 설치 조건(HTTPS + 서비스워커)만 채우기 위한 파일입니다.\n'
        ' * 캐시에 아무것도 담지 않고, fetch 도 가로채지 않아요(fetch 이벤트 핸들러는 빈 껍데기).\n'
        ' * → 매일 갱신되는 병의원·할인·버스 정보가 캐시에 굳는 일이 없습니다.\n */\n'
        "self.addEventListener('install', () => self.skipWaiting());\n"
        "self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));\n"
        "self.addEventListener('fetch', () => {});\n")

    # 정적 자산: 아이콘만 템플릿(seosancity)에서 복제하고,
    # 배너·og 이미지는 예산 전용 그림을 덮어쓰지 않는다.
    for f in ['icon-180.png', 'icon-192.png', 'icon-512.png']:
        src = os.path.join(WS, 'seosancity', f)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(WY, f))
    for f in ['banner.jpg', 'og.jpg']:
        self_file = os.path.join(WY, f)
        assert os.path.exists(self_file), '예산 전용 ' + f + ' 가 없습니다 (덮어쓰지 않도록 직접 준비)'
    print('wrote', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    build()

/* 2026-12-28 공공데이터포털 버스 서버 지연 방어 — 6초 타임아웃·0바이트/PARSE 감지 */
function __btTxt(url, ms){
  ms = ms || 6000;
  var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
  var tm = ctrl ? setTimeout(function(){ try { ctrl.abort(); } catch(e){} }, ms) : null;
  var opt = { cache:'no-store' };
  if (ctrl) opt.signal = ctrl.signal;
  return fetch(url, opt).then(function(r){
    if (!r.ok){ if (tm) clearTimeout(tm); throw new Error('HTTP ' + r.status); }
    return r.text().then(function(t){
      if (tm) clearTimeout(tm);
      if (!t || !t.trim()) throw new Error('TAGO EMPTY');
      try { return JSON.parse(t); } catch(e){ throw new Error('TAGO PARSE'); }
    });
  }, function(e){
    if (tm) clearTimeout(tm);
    throw new Error((e && (e.name === 'AbortError' || e.abort)) ? 'TAGO TIMEOUT' : 'TAGO NET');
  });
}
/* ══ 예산 실시간 버스 (국토교통부 TAGO · cityCode 34370) ══════════════
   2026-12-05 재점검에서 확인: 예산 농어촌버스는 TAGO에 cityCode 34140 이 아니라
   34370(예산종합버스터미널 기준 396개 노선, 정류장 1,807곳)으로 올라와 있다.
   → 정류장 모달에 실제 도착정보를 붙이고, 노선도 모달의 실시간 위치도 예산 기준으로 받는다. */
const TAGO = {
  base: 'https://seosan-bus.aitalk-private.workers.dev/?path=',
  city: '34370',
  timer: null, seq: 0
};
function tagoGet(path){
  return __btTxt(TAGO.base + path + '&_=' + Date.now(), 6000);
}
function tagoItems(j){
  const it = j && j.response && j.response.body && j.response.body.items && j.response.body.items.item;
  return Array.isArray(it) ? it : (it ? [it] : []);
}
function smArrSet(html){
  const b = document.getElementById('smarrList');
  if (b) b.innerHTML = html;
}
function smArrStamp(){
  const e = document.getElementById('smarrAt');
  if (!e) return;
  const d = new Date(Date.now() + 9 * 3600 * 1000);
  e.textContent = nsPad(d.getUTCHours()) + ':' + nsPad(d.getUTCMinutes()) + ' 기준';
}
function smArrivals(nodes){
  const seq = ++TAGO.seq;
  let okN = 0;
  smArrSet('<li class="smarr-l">도착 정보를 불러오는 중…</li>');
  Promise.all(nodes.map(id => tagoGet('ArvlInfoInqireService/getSttnAcctoArvlPrearngeInfoList&cityCode='
      + TAGO.city + '&nodeId=' + encodeURIComponent(id) + '&numOfRows=30').then(j => { okN++; return tagoItems(j); }).catch(() => [])))
    .then(lists => {
      if (seq !== TAGO.seq) return;
      if (!okN){
        smArrSet('<li class="smarr-e">공공데이터포털 버스 서버 지연 중 · 잠시 후 다시 눌러 주세요</li>');
        smArrStamp();
        return;
      }
      const seen = {}, rows = [];
      lists.forEach(list => list.forEach(it => {
        const no = String(it.routeno == null ? '' : it.routeno).trim();
        if (!no) return;
        const key = no + '|' + (it.routeid || '');
        if (seen[key]) return;
        seen[key] = 1;
        const sec = Number(it.arrtime);
        rows.push({ no: no, min: isFinite(sec) ? Math.max(0, Math.round(sec / 60)) : null,
          left: Number(it.arrprevstationcnt) });
      }));
      rows.sort((a, b) => (a.min == null ? 1e9 : a.min) - (b.min == null ? 1e9 : b.min));
      if (!rows.length){
        smArrSet('<li class="smarr-e">지금 도착 예정인 버스가 없습니다. 운행 시간(첫차~막차)이 아니거나 배차 대기 중입니다.</li>');
        smArrStamp();
        return;
      }
      smArrSet(rows.slice(0, 12).map(r =>
        '<li><b class="smarr-no">' + smEsc(r.no) + '번</b>'
        + '<span class="smarr-m">' + (r.min == null ? '도착 정보 없음' : (r.min <= 0 ? '곧 도착' : r.min + '분')) + '</span>'
        + (isFinite(r.left) ? '<span class="smarr-s">' + r.left + '개 정류장 전</span>' : '')
        + '</li>').join(''));
      smArrStamp();
    })
    .catch(() => { if (seq === TAGO.seq) smArrSet('<li class="smarr-e">공공데이터포털 버스 서버 지연 중 · 잠시 후 다시 눌러 주세요</li>'); });
}
function smArrEnsure(nodes){
  const body = document.querySelector('#smodal .sm-body');
  if (!body || !nodes || !nodes.length) return;
  let box = document.getElementById('smarr');
  if (!box){
    box = document.createElement('div');
    box.id = 'smarr';
    box.className = 'sm-arr';
    box.innerHTML = '<div class="sm-arr-h"><b>실시간 도착</b><span class="sm-arr-at" id="smarrAt"></span></div>'
      + '<ul class="sm-arr-list" id="smarrList"></ul>'
      + '<p class="sm-arr-n">국토부 TAGO 예산군 농어촌버스 · 30초마다 갱신</p>';
    const links = document.getElementById('smlinks');
    body.insertBefore(box, links || null);
  }
  smArrivals(nodes);
  if (TAGO.timer){ clearInterval(TAGO.timer); TAGO.timer = null; }
  TAGO.timer = setInterval(() => {
    const m = document.getElementById('smodal');
    if (!m || m.hidden){ clearInterval(TAGO.timer); TAGO.timer = null; return; }
    if (!document.hidden) smArrivals(nodes);
  }, 30000);
}
function tagoStopOf(el){
  const nm = el.getAttribute('data-nm') || el.textContent.trim();
  const list = BUS.stops || [];
  return list.find(s => (s.naver_name || s.name) === nm) || list.find(s => s.name === nm) || null;
}
/* 정류장 '지도' 버튼 / 거점 칩 → 모달이 열린 뒤 도착정보를 채운다.
   실시간 도착이 없는 정류장으로 바꾸면 앞 정류장의 도착 카드를 지운다. */
document.addEventListener('click', e => {
  const t = e.target.closest('[data-stop-map], .nstop-hub');
  if (!t) return;
  const st = t.classList.contains('nstop-hub')
    ? (BUS.stops || []).find(s => s.name === t.textContent.trim())
    : tagoStopOf(t);
  const nodes = (st && st.tago) || [];
  setTimeout(() => {
    const m = document.getElementById('smodal');
    if (!m || m.hidden) return;
    if (nodes.length) smArrEnsure(nodes);
    else { const old = document.getElementById('smarr'); if (old) old.remove(); }
  }, 80);
});

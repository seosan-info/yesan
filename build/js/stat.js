function statMeSetup(){
  try{
    const q = statQuery();
    if (!q) return;
    let acted = false;
    /* ?notrack=1 → 이 브라우저는 영구히 조회수에서 뺀다(localStorage). ?track=1 로 해제 */
    if (q.get('notrack') === '1'){
      try{ localStorage.setItem(STAT_NT_KEY, '1'); }catch(e){}
      statToast('이 브라우저는 조회수에서 제외됩니다 (?track=1 로 해제)');
      acted = true;
    } else if (q.get('track') === '1'){
      try{ localStorage.removeItem(STAT_NT_KEY); localStorage.removeItem(STAT_ME_KEY); }catch(e){}
      statToast('조회수 집계에 다시 포함됩니다');
      acted = true;
    }
    if (q.has('me')){
      const v = q.get('me');
      if (v === '1'){
        try{ localStorage.setItem(STAT_ME_KEY, '1'); }catch(e){}
        statToast('내 기기 조회수 제외 설정됨');
      } else if (v === '0'){
        try{ localStorage.removeItem(STAT_ME_KEY); }catch(e){}
        statToast('내 기기 조회수 제외 해제됨');
      }
      acted = true;
    }
    q.delete('me'); q.delete('notrack'); q.delete('track');
    const qs = q.toString();
    if (acted){
      try{ history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + (location.hash || '')); }catch(e){}
    }
  }catch(e){}
}
function statOff(){
  try{
    if (navigator.webdriver === true) return true;      /* 자동 검증 브라우저 */
    if (location.protocol === 'file:') return true;      /* 로컬 HTML 확인 */
    const q = statQuery();
    if (q && q.get('notrack') === '1'){
      try{ localStorage.setItem(STAT_NT_KEY, '1'); }catch(e){}
      return true;
    }
    try{ if (localStorage.getItem(STAT_NT_KEY) === '1') return true; }catch(e){}
    try{ if (sessionStorage.getItem(STAT_NT_KEY) === '1') return true; }catch(e){}
    try{ if (localStorage.getItem(STAT_ME_KEY) === '1') return true; }catch(e){}
  }catch(e){}
  return false;
}

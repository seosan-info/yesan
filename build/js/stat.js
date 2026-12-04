function statMeSetup(){
  try{
    const q = statQuery();
    if (!q) return;
    let acted = false;
    const ntSet = () => {
      try{ localStorage.setItem(STAT_NT_KEY, '1'); }catch(e){}
      try{ localStorage.setItem(STAT_NT_OLD, '1'); }catch(e){}
      try{ sessionStorage.setItem(STAT_NT_KEY, '1'); }catch(e){}
      try{ sessionStorage.setItem(STAT_NT_OLD, '1'); }catch(e){}
    };
    const ntClear = () => {
      try{ localStorage.removeItem(STAT_NT_KEY); localStorage.removeItem(STAT_NT_OLD); localStorage.removeItem(STAT_ME_KEY); }catch(e){}
      try{ sessionStorage.removeItem(STAT_NT_KEY); sessionStorage.removeItem(STAT_NT_OLD); }catch(e){}
    };
    /* ?notrack=1 → 이 브라우저는 영구히 조회수에서 뺀다. 공통 키(site_notrack)와
       예산 초기 키(stat_notrack)를 함께 남겨 성연·서산·당진·내포와도 같이 빠진다.
       해제는 ?track=1 (예전 ?me=0 도 인정). */
    if (q.get('notrack') === '1' || q.get('me') === '1'){
      ntSet();
      statToast('이 브라우저는 조회수에서 제외됩니다 (?track=1 로 해제)');
      acted = true;
    } else if (q.get('track') === '1' || q.get('me') === '0'){
      ntClear();
      statToast('조회수 집계에 다시 포함됩니다');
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
    if (q && q.get('notrack') === '1'){                  /* 주소로 들어온 관리자·테스트 접속 */
      try{ localStorage.setItem(STAT_NT_KEY, '1'); localStorage.setItem(STAT_NT_OLD, '1'); }catch(e){}
      return true;
    }
    if (q && q.get('track') === '1'){
      try{ localStorage.removeItem(STAT_NT_KEY); localStorage.removeItem(STAT_NT_OLD); localStorage.removeItem(STAT_ME_KEY); }catch(e){}
      try{ sessionStorage.removeItem(STAT_NT_KEY); sessionStorage.removeItem(STAT_NT_OLD); }catch(e){}
      return false;
    }
    try{ if (localStorage.getItem(STAT_NT_KEY) === '1') return true; }catch(e){}
    try{ if (localStorage.getItem(STAT_NT_OLD) === '1') return true; }catch(e){}
    try{ if (sessionStorage.getItem(STAT_NT_KEY) === '1') return true; }catch(e){}
    try{ if (sessionStorage.getItem(STAT_NT_OLD) === '1') return true; }catch(e){}
    try{ if (localStorage.getItem(STAT_ME_KEY) === '1') return true; }catch(e){}
  }catch(e){}
  return false;
}

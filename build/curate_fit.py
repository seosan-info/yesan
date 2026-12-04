# -*- coding: utf-8 -*-
"""fit_raw.json → 검증·정리된 운동·체육 데이터(fit.json)

- 주소가 삽교읍/예산읍인 것만, 시설이 아닌 항목(주차장·충전소·식품·의료기기·학교부속시설·
  2027년 예정 등)은 제외
- 카카오 place panel3 에서 요일별 영업시간을 받아 hx 까지 만든다
- 네이버지도에서 이름이 확인된 곳만 남긴다(두 지도 교차확인 원칙)
"""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'fit_raw.json')
OUT = os.path.join(HERE, 'fit.json')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'seosan_city', 'naver'))
import nv_map as NV

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
WD = {'월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6, '일': 0}

DROP_RE = re.compile(r'주차장|충전소|건강식품|의료기기|등산정보|학교부속시설|예정\)|공중화장실|화장실')


def town_of(addr):
    a = addr or ''
    if '삽교읍' in a:
        return '삽교(내포)'
    if '예산읍' in a:
        return '예산읍'
    return None


def classify(p):
    name = p['n'] + ' ' + p.get('kakao_cate', '') + ' ' + p.get('last_cate', '')
    if '파크골프' in name:
        return 'fit_golf'
    if '수영' in name or '국민체육센터' in name or '주민체육관' in name or '체육공원' in name:
        return 'fit_public'
    if re.search(r'태권도|검도|유도|복싱|권투|주짓수|무예|합기', name):
        return 'fit_martial'
    if '골프' in name:
        return 'fit_golf'
    if re.search(r'요가|필라테스', name):
        return 'fit_yoga'
    if re.search(r'헬스|피트니스|휘트니스|짐|크로스핏|PT|탁구|줄넘기|점핑', name):
        return 'fit_gym'
    if '체육관' in name:
        return 'fit_public'
    return None


def panel(pid):
    r = subprocess.run(['curl', '-s', '-m', '20', '-H', f'User-Agent: {UA}',
                        '-H', 'Referer: https://place.map.kakao.com/',
                        f'https://place-api.map.kakao.com/places/panel3/{pid}'],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def norm_min(t):
    h, m = t.split(':')
    return int(h) * 60 + int(m)


def hx_of(oh):
    """open_hours → '1-5 09:00-18:00; 6 09:00-13:00' / None"""
    if not oh:
        return None
    per = (oh.get('all') or {}).get('periods')
    days_src = []
    if per:
        for pd in per:
            for d in (pd.get('days') or []):
                days_src.append((d.get('day_of_the_week'), d.get('on_days')))
    else:
        wp = (oh.get('week_from_today') or {}).get('week_periods') or []
        for pd in wp:
            for d in (pd.get('days') or []):
                desc = d.get('day_of_the_week_desc') or ''
                days_src.append((desc[:1], d.get('on_days')))
    if not days_src:
        return None
    table = {}
    for day, on in days_src:
        w = WD.get(day)
        if w is None:
            continue
        desc = ((on or {}).get('start_end_time_desc') or '').strip()
        table.setdefault(w, set())
        m = re.match(r'^(\d{1,2}):(\d{2})\s*~\s*(\d{1,2}):(\d{2})$', desc)
        if not m:
            continue
        s = f'{int(m.group(1)):02d}:{m.group(2)}'
        e = f'{int(m.group(3)):02d}:{m.group(4)}'
        table[w].add((s, e))
    if not table:
        return None
    # 요일별 시간 묶음 → 요일 범위 압축
    groups = {}
    for w, spans in table.items():
        key = tuple(sorted(spans))
        groups.setdefault(key, []).append(w)
    if not groups:
        return None
    parts = []
    for key, wds in groups.items():
        if not key:
            continue  # 휴무
        wds = sorted(wds)
        # 연속 요일 압축
        runs, cur = [], [wds[0]]
        for w in wds[1:]:
            if w == cur[-1] + 1:
                cur.append(w)
            else:
                runs.append(cur); cur = [w]
        runs.append(cur)
        lab = ','.join(f'{r[0]}' if len(r) == 1 else (f'{r[0]}-{r[-1]}' if len(r) == 2 else f'{r[0]}-{r[-1]}')
                       for r in runs)
        for s, e in key:
            if s == e:
                continue
            parts.append(f'{lab} {s}-{e}')
    if len(table) == 7 and len(set(tuple(v) for v in table.values())) == 1:
        one = list(table[0])
        if len(one) == 1 and one[0] == ('00:00', '24:00'):
            return 'always'
    return '; '.join(parts) if parts else None


def hours_text(oh):
    if not oh:
        return None, None
    wp = (oh.get('week_from_today') or {}).get('week_periods') or []
    if wp:
        days = (wp[0].get('days') or [])
        table = {}
        for d in days:
            desc = (d.get('day_of_the_week_desc') or '')[:1]
            w = WD.get(desc)
            on = d.get('on_days') or {}
            t = (on.get('start_end_time_desc') or '').strip()
            if w is not None:
                table[w] = t
        if table and len(set(table.values())) == 1 and all(table.values()):
            t = list(table.values())[0]
            return f'매일 {t}', None
    alldesc = (oh.get('all') or {}).get('business_hours_desc') or ''
    return None, (alldesc.strip() or None)


def short_hours(hx):
    """hx 를 사람이 읽는 짧은 문구로."""
    if not hx:
        return None
    if hx == 'always':
        return '24시간'
    names = {0: '일', 1: '월', 2: '화', 3: '수', 4: '목', 5: '금', 6: '토'}
    out = []
    for seg in hx.split(';'):
        m = re.match(r'^([0-6](?:-[0-6](?:-[0-6])?)?(?:,[0-6](?:-[0-6])?)*) (\d{2}:\d{2})-(\d{2}:\d{2})$', seg.strip())
        if not m:
            continue
        dlab = []
        for r in m.group(1).split(','):
            if '-' in r:
                a, b = r.split('-')[:2]
                dlab.append(f'{names[int(a)]}~{names[int(b)]}')
            else:
                dlab.append(names[int(r)])
        out.append('·'.join(dlab) + f' {m.group(2)}~{m.group(3)}')
    return ' · '.join(out) if out else None


def naver_check(name):
    try:
        h = NV.search(f'{name} 예산')
        items = re.findall(NV.ITEM, h)
    except Exception:
        return None
    key = re.sub(r'\s+', '', name).lower()
    for it in items:
        nm = re.sub(r'\s+', '', it[1]).lower()
        if nm == key or key in nm or nm in key:
            addr = it[4] or it[3]
            if '예산' not in addr:
                continue
            if not (('삽교읍' in addr) or ('예산읍' in addr)):
                continue
            return {'id': it[0], 'name': it[1], 'cate': it[2], 'addr': addr, 'tel': it[5]}
    return None


def main():
    raw = json.load(open(RAW, encoding='utf-8'))['places']
    keep = []
    for p in raw.values():
        t = town_of(p['addr']) or town_of(p.get('jibun_addr'))
        if not t:
            continue
        if DROP_RE.search(p['n'] + ' ' + p.get('kakao_cate', '')):
            continue
        g = classify(p)
        if not g:
            continue
        p['town'] = t
        p['g'] = g
        keep.append(p)
    # 같은 이름 중복 제거(주소가 같으면 하나)
    seen, uniq = set(), []
    for p in sorted(keep, key=lambda x: -(x.get('reviews') or 0)):
        k = (re.sub(r'\s+', '', p['n']), p['addr'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(p)
    print('kept', len(uniq))
    out = []
    for i, p in enumerate(uniq):
        pn = panel(p['id'])
        oh = pn.get('open_hours')
        hx = hx_of(oh)
        h, desc = hours_text(oh)
        text = h or short_hours(hx) or (p.get('hours_text') or None)
        nv = naver_check(p['n'])
        p['hx'] = hx
        p['hours'] = text
        p['hours_desc'] = desc
        p['panel_name'] = (pn.get('summary') or {}).get('name')
        p['naver'] = nv
        print(i + 1, p['town'], p['g'], p['n'], '| hx', hx, '| nv', bool(nv), flush=True)
        out.append(p)
        time.sleep(0.15)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('with naver', sum(1 for p in out if p['naver']), '/', len(out))


if __name__ == '__main__':
    main()

// ===== 5단계: 점포 등급 (docs/data/store_grade.json · store_grade_summary.json, scripts/build_grade.py) =====
(() => {
  const $ = id => document.getElementById(id);
  const ORDER = ['A', 'B', 'C', 'D', '보류·유망', '보류', '야간만'];
  let ROWS = [], SUM = null;
  const F = { grade: 'A', sido: '', q: '' };

  function build() {
    const nav = $('tabs'); const ref = nav.querySelector('a[data-panel="p-actions"]');
    const a = document.createElement('a'); a.href = '#grade'; a.dataset.panel = 'p-grade'; a.dataset.title = '점포 등급'; a.title = '점포 등급';
    a.innerHTML = '<svg viewBox="0 0 24 24"><path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z"/></svg><span>점포 등급</span>';
    nav.insertBefore(a, ref);
    const p = document.createElement('div'); p.className = 'panel'; p.id = 'p-grade'; p.hidden = true;
    const kpi = (k, field, fmt, unit, sub, ic, src) => `<div class="kpi"><div class="k">${k}</div><div class="v"><span data-draw="num" data-source="${src || 'x_g_kpi'}" data-field="${field}" data-row="0"${fmt ? ' data-fmt="' + fmt + '"' : ''}>—</span><span class="u">${unit}</span></div><div class="s">${sub}</div><div class="ic ${ic}"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg></div></div>`;
    const dist = (id, label, title) => `<div class="card"><h3>${title}</h3><div class="tw"><table data-source="${id}"><thead><tr><th data-field="${label}">${label}</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="A">A</th><th class="n" data-field="B">B</th><th class="n" data-field="C">C</th><th class="n" data-field="D">D</th><th class="n" data-field="AB비율">A·B %</th><th class="n" data-field="일당">점포·일당</th></tr></thead>
      <tbody data-draw="tbl" data-cols="${label},점포수,A,B,C,D,AB비율,일당" data-fmts=",,,,,,.0f,.2f"></tbody></table></div></div>`;
    p.innerHTML = `
      <h2 id="grade">점포 등급 <small class="muted" id="gr-range"></small></h2>
      <p class="muted" id="gr-rule">보고용 리포트의 진행 완료 점포 자료(판매 0 방문 포함, 2026년 주간)로 점포마다 등급을 매겼습니다. 내년 규모를 줄일 때 "어느 지역의 어느 점포만 갈지"를 정하는 바탕 자료입니다. 등급은 지속성 기준이라 한두 번 터진 점포는 A가 되지 않습니다.</p>
      <div class="kpis">
        ${kpi('등급을 매긴 점포', '점포수', ',', '곳', '주간 방문 <span data-draw="num" data-source="x_g_kpi" data-field="점포일" data-row="0">—</span>점포·일 · 판매 <span data-draw="num" data-source="x_g_kpi" data-field="판매" data-row="0">—</span>대', 'p')}
        ${kpi('A·B 점포', 'AB점포', ',', '곳', '점포의 <span data-draw="num" data-source="x_g_kpi" data-field="AB점포비중" data-row="0" data-fmt=".0f">—</span>%가 판매의 <span data-draw="num" data-source="x_g_kpi" data-field="AB판매비중" data-row="0" data-fmt=".0f">—</span>%', 'g')}
        ${kpi('A 점포 점포·일당', 'A일당', '.2f', '대', '10월 전 등급 기준으로 10월 이후 실제 <span data-draw="num" data-source="x_g_kpi" data-field="A검증일당" data-row="0" data-fmt=".2f">—</span>대', 'o')}
        ${kpi('처음 가는 점포 점포·일당', '신규일당', '.2f', '대', '10월 이후 <span data-draw="num" data-source="x_g_kpi" data-field="신규점포일" data-row="0">—</span>점포·일(<span data-draw="num" data-source="x_g_kpi" data-field="신규점포일비중" data-row="0" data-fmt=".0f">—</span>%)을 처음 가는 점포에 씀 · 판매 0 <span data-draw="num" data-source="x_g_kpi" data-field="신규0비율" data-row="0" data-fmt=".0f">—</span>%', 'r')}
      </div>
      <div class="grid2">
        <div class="card"><h3>등급별 요약 (2026년 전체)</h3>
          <div class="tw"><table data-source="x_g_grades"><thead><tr><th data-field="등급">등급</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="점포비중">점포 %</th><th class="n" data-field="점포일">점포·일</th><th class="n" data-field="점포일비중">점포·일 %</th><th class="n" data-field="판매">판매</th><th class="n" data-field="판매비중">판매 %</th><th class="n" data-field="일당">점포·일당</th><th class="n" data-field="판매0비율">판매 0 %</th><th class="n" data-field="최근일당">10월 이후 일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="등급,점포수,점포비중,점포일,점포일비중,판매,판매비중,일당,판매0비율,최근일당" data-fmts=",,.1f,,.1f,,.1f,.2f,.0f,.2f"></tbody></table></div>
          <p class="muted" id="gr-rule-text"></p></div>
        <div class="card"><h3>등급이 미래를 맞히나 (10월 전 자료로 등급 → 10월 이후 실제)</h3>
          <div class="tw"><table data-source="x_g_valid"><thead><tr><th data-field="등급">10월 전 등급</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="점포일">10월 이후 점포·일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="판매비중">판매 %</th><th class="n" data-field="일당">점포·일당</th><th class="n" data-field="판매0비율">판매 0 %</th></tr></thead>
          <tbody data-draw="tbl" data-cols="등급,점포수,점포일,판매,판매비중,일당,판매0비율" data-fmts=",,,,.1f,.2f,.0f"></tbody></table></div>
          <p class="muted">9월까지의 방문으로 등급을 매긴 뒤 10월 이후 성과를 봤습니다. 등급 순서대로 성과가 나오면 등급이 쓸모 있다는 뜻입니다. "미방문(신규)"은 10월 이후 처음 간 점포입니다.</p></div>
      </div>
      <h2>어디에 A·B 점포가 모여 있나</h2>
      <div class="grid2">
        ${dist('x_g_sido', '시도', '시도별')}
        ${dist('x_g_kind', '구분', '점포 구분별')}
        ${dist('x_g_brand', '브랜드', '브랜드별')}
      </div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>시군구별 등급 분포 <small class="muted">A·B 많은 순 · 머리글을 누르면 정렬</small></h3>
        <div class="toolbar"><label>시도 <select id="gr-sido"><option value="">전체</option></select></label> <span class="muted" id="gr-reg-count"></span></div>
        <div class="tw"><table data-source="x_g_region"><thead><tr><th data-field="시도">시도</th><th data-field="시군구">시군구</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="A">A</th><th class="n" data-field="B">B</th><th class="n" data-field="C">C</th><th class="n" data-field="D">D</th><th class="n" data-field="보류">보류</th><th class="n" data-field="AB비율">A·B %</th><th class="n" data-field="점포일">점포·일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="일당">점포·일당</th></tr></thead>
        <tbody data-draw="tbl" data-cols="시도,시군구,점포수,A,B,C,D,보류,AB비율,점포일,판매,일당" data-fmts=",,,,,,,,.0f,,,.2f"></tbody></table></div>
        <p class="muted">규모를 줄일 때는 A·B 점포 수가 하루 팀 수를 채울 수 있는 시군구부터 고르면 됩니다. 주소가 없는 점포 일부는 지역에 안 잡힙니다.</p></div>
      <h2>점포 목록</h2>
      <div class="card">
        <div class="toolbar"><label>등급 <select id="gr-grade"><option value="">전체</option>${ORDER.map(g => `<option${g === 'A' ? ' selected' : ''}>${g}</option>`).join('')}</select></label> <label>시도 <select id="gr-sido2"><option value="">전체</option></select></label> <input type="search" id="gr-q" placeholder="점포명, 시군구, 브랜드, 코드로 찾기" style="max-width:320px"><span class="muted" id="gr-count"></span></div>
        <div class="tw"><table data-source="x_g_store" data-row-key="점포코드"><thead><tr><th data-field="등급">등급</th><th data-field="점포명">점포</th><th data-field="브랜드">브랜드</th><th data-field="구분">구분</th><th data-field="시군구">시군구</th><th class="n" data-field="방문">방문</th><th class="n" data-field="판매">판매</th><th class="n" data-field="일당">점포·일당</th><th class="n" data-field="판매0비율">판매 0 %</th><th class="n" data-field="최대">하루 최대</th><th data-field="월">좋은 달/활동 달</th><th class="n" data-field="최근일당">10월 이후 일당</th><th data-field="마지막판매">마지막 판매</th><th class="n" data-field="야간일당">야간 일당</th></tr></thead>
        <tbody data-draw="tbl" data-cols="등급,점포명,브랜드,구분,시군구,방문,판매,일당,판매0비율,최대,월,최근일당,마지막판매,야간일당" data-fmts=",,,,,,,.2f,.0f,,,.2f,,.2f"></tbody></table></div>
        <p class="muted">처음에는 200곳까지 보여 주고, 검색하면 전부 나옵니다. "좋은 달"은 그 달 점포·일당이 1.5대 이상이었던 달 수입니다.</p></div>`;
    document.querySelector('.pl').appendChild(p);
  }

  function setRegion() {
    const list = SUM.지역.filter(r => !F.sido || r.시도 === F.sido);
    dash.set('x_g_region', list); const c = $('gr-reg-count'); if (c) c.textContent = list.length + '개 시군구';
  }
  function setStores() {
    const q = F.q.toLowerCase(); const sido = $('gr-sido2').value;
    let list = ROWS.filter(o => (!F.grade || o.등급 === F.grade) && (!sido || o.시도 === sido) && (!q || [o.점포명, o.시군구, o.브랜드, o.점포코드].some(v => v && String(v).toLowerCase().includes(q))));
    const n = list.length; if (!q) list = list.slice(0, 200);
    dash.set('x_g_store', list.map(o => ({ ...o, 월: o.활동월수 ? o.좋은월수 + '/' + o.활동월수 : '', 마지막판매: o.마지막판매 ? o.마지막판매.slice(5).replace('-', '/') : '' })));
    const c = $('gr-count'); if (c) c.textContent = n + '곳' + (n > list.length ? ' 중 ' + list.length + '곳 표시' : '');
  }
  function compute() {
    const g = SUM.등급, v = SUM.검증; const by = k => g.find(x => x.등급 === k) || {}; const vb = k => v.find(x => x.등급 === k) || {};
    const ab = (by('A').점포수 || 0) + (by('B').점포수 || 0); const graded = g.reduce((a, x) => a + x.점포수, 0);
    const vtot = v.reduce((a, x) => a + x.점포일, 0);
    dash.set('x_g_kpi', [{ 점포수: graded, 점포일: SUM.기준.점포일, 판매: SUM.기준.판매, AB점포: ab, AB점포비중: ab / graded * 100, AB판매비중: (by('A').판매비중 || 0) + (by('B').판매비중 || 0),
      A일당: by('A').일당, A검증일당: vb('A').일당, 신규일당: vb('미방문(신규)').일당, 신규점포일: vb('미방문(신규)').점포일, 신규점포일비중: vtot ? vb('미방문(신규)').점포일 / vtot * 100 : null, 신규0비율: vb('미방문(신규)').판매0비율 }]);
    dash.set('x_g_grades', g); dash.set('x_g_valid', v); dash.set('x_g_sido', SUM.시도); dash.set('x_g_kind', SUM.구분); dash.set('x_g_brand', SUM.브랜드);
    const rt = $('gr-rule-text'); if (rt) rt.textContent = '규칙 · ' + SUM.기준.규칙;
    const rg = $('gr-range'); if (rg) rg.textContent = '(' + SUM.기준.연도 + '년 주간 · ' + SUM.기준.점포수.toLocaleString() + '곳)';
    setRegion(); setStores();
  }

  async function init() {
    build();
    try { const v = Date.now(); [ROWS, SUM] = await Promise.all([fetch('data/store_grade.json?v=' + v).then(r => r.json()).then(j => j.rows), fetch('data/store_grade_summary.json?v=' + v).then(r => r.json())]); } catch (e) { console.error('점포 등급 자료', e); return; }
    const sidos = [...new Set(ROWS.map(o => o.시도).filter(Boolean))].sort();
    ['gr-sido', 'gr-sido2'].forEach(id => sidos.forEach(s => { const o = document.createElement('option'); o.textContent = s; $(id).appendChild(o); }));
    $('gr-sido').addEventListener('change', e => { F.sido = e.target.value; setRegion(); dash.render(); });
    $('gr-sido2').addEventListener('change', () => { setStores(); dash.render(); });
    $('gr-grade').addEventListener('change', e => { F.grade = e.target.value; setStores(); dash.render(); });
    $('gr-q').addEventListener('input', e => { F.q = e.target.value.trim(); setStores(); dash.render(); });
    compute(); dash.render();
    if (location.hash === '#grade') showPanel();
  }
  init();
})();

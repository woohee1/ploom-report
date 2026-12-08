// ===== 6단계: 내년 설계 (docs/data/plan_region.json · plan_agent.json, scripts/build_plan.py) =====
(() => {
  const $ = id => document.getElementById(id);
  let REG = null, AG = null;
  const P = { teams: 30, per: 8, basis: 'AB일당', sido: '', agency: '', status: '', q: '' };

  function build() {
    const nav = $('tabs'); const ref = nav.querySelector('a[data-panel="p-actions"]');
    const a = document.createElement('a'); a.href = '#plan'; a.dataset.panel = 'p-plan'; a.dataset.title = '내년 설계'; a.title = '내년 설계';
    a.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 19h16M6 16l4-5 3 3 5-7"/></svg><span>내년 설계</span>';
    nav.insertBefore(a, ref);
    const p = document.createElement('div'); p.className = 'panel'; p.id = 'p-plan'; p.hidden = true;
    const num = (src, f, fmt) => `<span data-draw="num" data-source="${src}" data-field="${f}" data-row="0"${fmt ? ' data-fmt="' + fmt + '"' : ''}>—</span>`;
    const kpi = (k, f, fmt, unit, sub, ic) => `<div class="kpi"><div class="k">${k}</div><div class="v">${num('x_p_kpi', f, fmt)}<span class="u">${unit}</span></div><div class="s">${sub}</div><div class="ic ${ic}"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg></div></div>`;
    p.innerHTML = `
      <h2 id="plan">내년 설계 <small class="muted" id="pl-range"></small></h2>
      <p class="muted">내년에 팀 수를 줄이고 5개월쯤만 돌린다면 <b>어디서</b>(시군구 조합), <b>누구와</b>(에이전트를 얼마나 오래 데리고 가야 제 몫이 나오는지)를 올해 자료로 미리 정해 두는 화면입니다. 점포 등급 탭의 A·B 점포를 바탕으로 합니다.</p>
      <div class="kpis">
        ${kpi('A·B 점포가 있는 시군구', '시군구', ',', '곳', 'A·B 점포 ' + num('x_p_kpi', 'AB', ',') + '곳 · 팀당 8곳이면 최대 ' + num('x_p_kpi', '최대팀', ',') + '팀을 A·B 점포만으로 돌릴 수 있음', 'p')}
        ${kpi('에이전트', '사람', ',', '명', '4월부터 판매 기록이 있는 사람 · 지금 활동 중 ' + num('x_p_kpi', '활동중', ',') + '명', 'g')}
        ${kpi('활동일 중앙값', '중앙활동일', '', '일', '절반은 ' + num('x_p_kpi', '중앙활동일') + '일 안에 그만둠 · 30일 이상 ' + num('x_p_kpi', '30일이상', ',') + '명이 판매의 ' + num('x_p_kpi', '30일이상판매비중', '.0f') + '%', 'o')}
        ${kpi('첫 3일 팀·일당', '첫3일당', '.2f', '대', '21일 넘으면 ' + num('x_p_kpi', '안정일당', '.2f') + '대 · 숙련 효과 ' + num('x_p_kpi', '숙련효과', '.0f') + '%', 'r')}
      </div>

      <h2>어디서 — 시군구 조합</h2>
      <div class="card">
        <div class="toolbar">
          <label>내년 하루 팀 수 <input type="number" id="pl-teams" value="30" min="1" max="120" style="width:70px"></label>
          <label>팀 하나에 필요한 A·B 점포 <input type="number" id="pl-per" value="8" min="2" max="30" style="width:60px"></label>
          <label>고르는 기준 <select id="pl-basis"><option value="AB일당">A·B 점포 점포·일당</option><option value="최근일당">10월 이후 점포·일당</option><option value="일당">전체 점포·일당</option><option value="팀일당">팀·일당</option></select></label>
          <label>시도 <select id="pl-sido"><option value="">전체</option></select></label>
        </div>
        <p id="pl-pick-text" class="muted"></p>
        <div class="tw"><table data-source="x_p_pick"><thead><tr><th class="n" data-field="순위">순위</th><th data-field="시도">시도</th><th data-field="시군구">시군구</th><th class="n" data-field="A">A</th><th class="n" data-field="B">B</th><th class="n" data-field="배정팀">배정 팀</th><th class="n" data-field="AB일당">A·B 점포·일당</th><th class="n" data-field="최근일당">10월 이후 일당</th><th class="n" data-field="일당">전체 일당</th><th class="n" data-field="팀일당">팀·일당</th><th class="n" data-field="하루팀수">올해 하루 팀 수</th><th class="n" data-field="야간일당">야간 일당</th></tr></thead>
        <tbody data-draw="tbl" data-cols="순위,시도,시군구,A,B,배정팀,AB일당,최근일당,일당,팀일당,하루팀수,야간일당" data-fmts=",,,,,,.2f,.2f,.2f,.2f,.1f,.2f"></tbody></table></div>
        <p class="muted">A·B 점포 수를 "팀 하나에 필요한 점포 수"로 나눈 만큼 그 시군구에 팀을 둘 수 있다고 보고(한 팀이 하루 2곳 안팎을 돌고 같은 점포는 일주일에 한 번쯤 가는 셈), 기준 일당이 높은 시군구부터 팀 수가 찰 때까지 고릅니다. A·B 점포 방문이 30점포·일이 안 되는 시군구는 표본이 적어 후보에서 뺍니다. 팀당 점포 수를 올리면 더 보수적으로, 내리면 더 공격적으로 고르는 셈입니다. "올해 하루 팀 수"보다 배정 팀이 많으면 올해보다 그 지역에 더 몰아넣는 계획입니다.</p>
      </div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>시군구 전체 <small class="muted">머리글을 누르면 정렬 · 시도 선택을 따름</small></h3>
        <div class="tw"><table data-source="x_p_region"><thead><tr><th data-field="시도">시도</th><th data-field="시군구">시군구</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="A">A</th><th class="n" data-field="B">B</th><th class="n" data-field="C">C</th><th class="n" data-field="D">D</th><th class="n" data-field="AB비율">A·B %</th><th class="n" data-field="점포일">점포·일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="일당">점포·일당</th><th class="n" data-field="AB일당">A·B 일당</th><th class="n" data-field="최근일당">10월 이후</th><th class="n" data-field="팀일당">팀·일당</th><th class="n" data-field="하루팀수">하루 팀</th><th class="n" data-field="운영일수">운영일</th><th class="n" data-field="야간일당">야간 일당</th></tr></thead>
        <tbody data-draw="tbl" data-cols="시도,시군구,점포수,A,B,C,D,AB비율,점포일,판매,일당,AB일당,최근일당,팀일당,하루팀수,운영일수,야간일당" data-fmts=",,,,,,,.0f,,,.2f,.2f,.2f,.2f,.1f,,.2f"></tbody></table></div>
        <p class="muted" id="pl-region-memo"></p></div>

      <h2>누구와 — 에이전트 생애 곡선</h2>
      <div class="grid2">
        <div class="card"><h3>몇 번째 활동일에 얼마나 파나 <small class="muted">팀·일당(대)</small></h3>
          <div class="chart" data-draw="vbar" data-source="x_p_curve" data-x="구간" data-y="일당" data-fmt=".1f"></div>
          <p class="muted">같은 사람의 1일차, 2일차 … 91일차 이후 팀·일당입니다. 오래 남은 사람만 뒤쪽에 남으니 "오래 버티는 사람이 원래 잘 파는" 효과와 "하다 보니 느는" 효과가 섞여 있습니다. 아래 "첫 10일 → 이후" 비교가 같은 사람 안에서의 변화입니다.</p></div>
        <div class="card"><h3>얼마나 오래 가나 <small class="muted">활동일수별 사람·판매</small></h3>
          <div class="tw"><table data-source="x_p_tenure"><thead><tr><th data-field="구간">활동일수</th><th class="n" data-field="사람">사람</th><th class="n" data-field="사람비중">사람 %</th><th class="n" data-field="판매">판매</th><th class="n" data-field="판매비중">판매 %</th><th class="n" data-field="일당">팀·일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="구간,사람,사람비중,판매,판매비중,일당" data-fmts=",,.0f,,.0f,.2f"></tbody></table></div>
          <p class="muted" id="pl-tenure-text"></p></div>
      </div>
      <div class="grid2">
        <div class="card"><h3>달마다 새 사람이 얼마나 섞였나</h3>
          <div class="tw"><table data-source="x_p_monthly"><thead><tr><th data-field="월">월</th><th class="n" data-field="활동">활동</th><th class="n" data-field="신규">신규</th><th class="n" data-field="신규비중">신규 %</th><th class="n" data-field="이탈">그달 마지막</th><th class="n" data-field="일당">팀·일당</th><th class="n" data-field="신규일당">신규 일당</th><th class="n" data-field="기존일당">기존 일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="월,활동,신규,신규비중,이탈,일당,신규일당,기존일당" data-fmts=",,,.0f,,.2f,.2f,.2f"></tbody></table></div>
          <p class="muted">"신규"는 그 달에 처음 판매 기록이 생긴 사람, "그달 마지막"은 그 달을 끝으로 기록이 없는 사람입니다. 신규 비중이 높은 달은 일당이 낮습니다.</p></div>
        <div class="card"><h3>인력사별 유지와 숙련</h3>
          <div class="tw"><table data-source="x_p_agency"><thead><tr><th data-field="인력사">인력사</th><th class="n" data-field="사람">사람</th><th class="n" data-field="평균활동일">평균 활동일</th><th class="n" data-field="30일이상비율">30일 이상 %</th><th class="n" data-field="이탈률">이탈 %</th><th class="n" data-field="첫10일당">첫 10일 일당</th><th class="n" data-field="이후일당">이후 일당</th><th class="n" data-field="짝비율">둘이 일한 날 %</th></tr></thead>
          <tbody data-draw="tbl" data-cols="인력사,사람,평균활동일,30일이상비율,이탈률,첫10일당,이후일당,짝비율" data-fmts=",,.1f,.0f,.0f,.2f,.2f,.0f"></tbody></table></div>
          <p class="muted" id="pl-churn-text"></p></div>
      </div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>에이전트 목록</h3>
        <div class="toolbar"><label>인력사 <select id="pl-agency"><option value="">전체</option></select></label> <label>상태 <select id="pl-status"><option value="">전체</option><option>활동중</option><option>이탈</option></select></label> <input type="search" id="pl-q" placeholder="이름으로 찾기" style="max-width:240px"><span class="muted" id="pl-count"></span></div>
        <div class="tw"><table data-source="x_p_agents" data-row-key="인력사,에이전트"><thead><tr><th data-field="인력사">인력사</th><th data-field="에이전트">에이전트</th><th data-field="상태">상태</th><th data-field="첫날">첫날</th><th data-field="마지막날">마지막</th><th class="n" data-field="활동일수">활동일</th><th class="n" data-field="활동월수">달</th><th class="n" data-field="판매">판매</th><th class="n" data-field="일당">팀·일당</th><th class="n" data-field="첫10일당">첫 10일</th><th class="n" data-field="이후일당">이후</th><th data-field="최고월">최고 달</th><th class="n" data-field="팀수">팀 수</th><th class="n" data-field="짝비율">둘이 %</th></tr></thead>
        <tbody data-draw="tbl" data-cols="인력사,에이전트,상태,첫날,마지막날,활동일수,활동월수,판매,일당,첫10일당,이후일당,최고월,팀수,짝비율" data-fmts=",,,,,,,,.2f,.2f,.2f,,,.0f"></tbody></table></div>
        <p class="muted" id="pl-agent-memo">판매 많은 순, 처음에는 150명까지 보여 주고 검색하면 전부 나옵니다. 내년에 다시 부를 사람을 고를 때 "이후 일당"과 "최고 달"을 보면 됩니다.</p></div>`;
    document.querySelector('.pl').appendChild(p);
  }

  function pick() {
    const rows = REG.rows.filter(r => !P.sido || r.시도 === P.sido);
    const cand = rows.filter(r => Math.floor(r.AB / P.per) >= 1 && r[P.basis] != null && r.AB점포일 >= 30).sort((a, b) => b[P.basis] - a[P.basis]);
    const out = []; let left = P.teams, wS = 0, wT = 0, wD = 0, w = 0;
    for (const r of cand) {
      if (left <= 0) break;
      const cap = Math.floor(r.AB / P.per); const t = Math.min(cap, left); left -= t;
      out.push({ ...r, 순위: out.length + 1, 배정팀: t });
      w += t; wS += t * (r.AB일당 || 0); wT += t * (r.팀일당 || 0); wD += t * (r.하루팀수 || 0);
    }
    dash.set('x_p_pick', out);
    const el = $('pl-pick-text');
    if (el) el.innerHTML = left > 0 ? `<b>A·B 점포만으로는 ${P.teams}팀을 다 못 채웁니다.</b> ${out.length}개 시군구에 ${w}팀까지 가능하고 ${left}팀이 남습니다. 팀당 점포 수를 줄이거나 C 점포도 섞어야 합니다.`
      : `<b>${out.length}개 시군구</b>에 ${w}팀 배정 · 배정 가중 A·B 점포·일당 <b>${(wS / w).toFixed(2)}</b>대 · 그 시군구의 올해 팀·일당 <b>${(wT / w).toFixed(2)}</b>대 · 올해는 그 시군구에 하루 평균 ${(wD / out.length).toFixed(1)}팀씩 있었음`;
    dash.set('x_p_region', rows);
  }
  function setAgents() {
    const q = P.q.toLowerCase();
    let list = AG.agents.filter(a => (!P.agency || a.인력사 === P.agency) && (!P.status || a.상태 === P.status) && (!q || a.에이전트.toLowerCase().includes(q)));
    const n = list.length; if (!q) list = list.slice(0, 150);
    dash.set('x_p_agents', list.map(a => ({ ...a, 첫날: a.첫날.slice(5).replace('-', '/'), 마지막날: a.마지막날.slice(5).replace('-', '/') })));
    const c = $('pl-count'); if (c) c.textContent = n + '명' + (n > list.length ? ' 중 ' + list.length + '명 표시' : '');
  }
  function compute() {
    const k = AG.kpi, b = REG.기준; const maxTeams = REG.rows.reduce((s, r) => s + Math.floor(r.AB / 8), 0);
    dash.set('x_p_kpi', [{ 시군구: REG.rows.filter(r => r.AB > 0).length, AB: b.AB점포, 최대팀: maxTeams, ...k, 숙련효과: k.첫3일당 ? (k.안정일당 / k.첫3일당 - 1) * 100 : null }]);
    dash.set('x_p_curve', AG.curve); dash.set('x_p_tenure', AG.tenure); dash.set('x_p_monthly', AG.monthly); dash.set('x_p_agency', AG.agency);
    const t3 = AG.tenure.slice(0, 2).reduce((s, r) => s + r.사람비중, 0), t3s = AG.tenure.slice(0, 2).reduce((s, r) => s + r.판매비중, 0);
    const long = AG.tenure.slice(-2);
    $('pl-tenure-text').textContent = `일주일 안에 그만둔 사람이 ${t3.toFixed(0)}%인데 판매 기여는 ${t3s.toFixed(0)}%. 31일 넘게 남은 ${long.reduce((s, r) => s + r.사람, 0)}명(${long.reduce((s, r) => s + r.사람비중, 0).toFixed(0)}%)이 판매의 ${long.reduce((s, r) => s + r.판매비중, 0).toFixed(0)}%를 냈습니다. 내년에 사람 수를 줄인다면 "오래 남을 사람"을 고르는 게 팀 수보다 중요합니다.`;
    $('pl-churn-text').textContent = `이탈 전 신호: 15일 이상 일하고 그만둔 ${k.이탈표본}명의 마지막 5일 팀·일당은 ${k.이탈마지막5}대로 본인 평균 ${k.이탈평균}대보다 낮았고, 평균의 60% 밑으로 떨어진 뒤 그만둔 사람이 ${k.하락이탈비율}%입니다. 마지막 며칠 성과가 꺾이면 이탈 신호로 볼 수 있습니다.`;
    $('pl-region-memo').textContent = b.메모; $('pl-range').textContent = '(' + k.시작 + ' ~ ' + k.끝 + ')';
    pick(); setAgents();
  }

  async function init() {
    build();
    try { const v = Date.now(); [REG, AG] = await Promise.all([fetch('data/plan_region.json?v=' + v).then(r => r.json()), fetch('data/plan_agent.json?v=' + v).then(r => r.json())]); } catch (e) { console.error('내년 설계 자료', e); return; }
    [...new Set(REG.rows.map(r => r.시도))].sort().forEach(s => { const o = document.createElement('option'); o.textContent = s; $('pl-sido').appendChild(o); });
    AG.agency.forEach(a => { const o = document.createElement('option'); o.textContent = a.인력사; $('pl-agency').appendChild(o); });
    $('pl-teams').addEventListener('input', e => { P.teams = Math.max(1, parseInt(e.target.value, 10) || 1); pick(); dash.render(); });
    $('pl-per').addEventListener('input', e => { P.per = Math.max(1, parseInt(e.target.value, 10) || 1); pick(); dash.render(); });
    $('pl-basis').addEventListener('change', e => { P.basis = e.target.value; pick(); dash.render(); });
    $('pl-sido').addEventListener('change', e => { P.sido = e.target.value; pick(); dash.render(); });
    $('pl-agency').addEventListener('change', e => { P.agency = e.target.value; setAgents(); dash.render(); });
    $('pl-status').addEventListener('change', e => { P.status = e.target.value; setAgents(); dash.render(); });
    $('pl-q').addEventListener('input', e => { P.q = e.target.value.trim(); setAgents(); dash.render(); });
    compute(); dash.render();
    if (location.hash === '#plan') showPanel();
  }
  init();
})();

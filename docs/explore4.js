// ===== 4단계: 야간 활동 (docs/data/night_sales.json · night_log.json, 야간 세일즈 전체 관리 파일) =====
(() => {
  const $ = id => document.getElementById(id);
  const r1 = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100;
  const sum = (arr, f) => arr.reduce((a, r) => a + (+f(r) || 0), 0);
  const uniq = (arr, f) => new Set(arr.map(f)).size;
  const group = (arr, keyf) => { const m = new Map(); arr.forEach(r => { const k = keyf(r); if (k == null) return; let g = m.get(k); if (!g) m.set(k, g = []); g.push(r); }); return m; };
  const pct = (a, b) => b ? r1(a / b * 100) : null;
  const rate = (g, f) => { const h = g.filter(r => f(r) != null); return h.length ? r1(h.filter(r => f(r) === 1).length / h.length * 100) : null; };
  const AG = ['토마스', '비욘드'];
  let S = [], L = [], CMP = null, PL = [];
  const F = { month: '', agency: '' };

  function build() {
    const nav = $('tabs'); const ref = nav.querySelector('a[data-panel="p-actions"]');
    const a = document.createElement('a'); a.href = '#night'; a.dataset.panel = 'p-night'; a.dataset.title = '야간 활동'; a.title = '야간 활동';
    a.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg><span>야간 활동</span>';
    nav.insertBefore(a, ref);
    const p = document.createElement('div'); p.className = 'panel'; p.id = 'p-night'; p.hidden = true;
    const kpi = (k, src, field, fmt, unit, sub, ic) => `<div class="kpi"><div class="k">${k}</div><div class="v"><span data-draw="num" data-source="${src}" data-field="${field}" data-row="0"${fmt ? ' data-fmt="' + fmt + '"' : ''}>—</span><span class="u">${unit}</span></div><div class="s">${sub}</div><div class="ic ${ic}"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg></div></div>`;
    p.innerHTML = `
      <h2 id="night">야간 활동 <small class="muted" id="nt-range"></small></h2>
      <p class="muted">야간 세일즈 전체 관리 파일(야간_전체판매·야간_활동이동로그 탭)을 그대로 집계한 것입니다. 11월 야간은 11/16~27(20팀), 12월 야간은 12/3~23(30팀)이고, 18:00~21:30 활동입니다. 보고용 리포트와는 건수가 조금 다를 수 있습니다(앱 제출 기준).</p>
      <div class="toolbar"><label>달 <select id="nt-month"><option value="">전체</option></select></label> <label>인력사 <select id="nt-agency"><option value="">전체</option>${AG.map(a => `<option>${a}</option>`).join('')}</select></label> <span class="muted" id="nt-note"></span></div>
      <div class="kpis">
        ${kpi('판매', 'x_n_kpi', '판매', ',', '대', '<span data-draw="num" data-source="x_n_kpi" data-field="건수" data-row="0">—</span>건 · 운영 <span data-draw="num" data-source="x_n_kpi" data-field="일수" data-row="0">—</span>일', 'o')}
        ${kpi('하루 평균 판매', 'x_n_kpi', '일평균', '.1f', '대', '활동 팀 하루 <span data-draw="num" data-source="x_n_kpi" data-field="하루팀" data-row="0" data-fmt=".1f">—</span>팀', 'p')}
        ${kpi('활동 팀·일당 판매', 'x_n_kpi', '팀일당', '.2f', '대', '활동 시작 기록 <span data-draw="num" data-source="x_n_kpi" data-field="활동팀일" data-row="0">—</span>팀·일 중 판매 0은 <span data-draw="num" data-source="x_n_kpi" data-field="미판매비율" data-row="0" data-fmt=".0f">—</span>%', 'g')}
        ${kpi('회원가입 완료율', 'x_n_kpi', '가입율', '.0f', '%', '카카오 <span data-draw="num" data-source="x_n_kpi" data-field="카카오율" data-row="0" data-fmt=".0f">—</span>% · 리필 동반 <span data-draw="num" data-source="x_n_kpi" data-field="리필율" data-row="0" data-fmt=".0f">—</span>%', 'r')}
        ${kpi('복수 구매 건', 'x_n_kpi', '복수구매율', '.1f', '%', '한 건에 2대 이상 · 기프트카드 <span data-draw="num" data-source="x_n_kpi" data-field="기프트" data-row="0">—</span>장', 'o')}
        ${kpi('점포 이동', 'x_n_kpi', '이동', ',', '회', '활동 팀·일당 <span data-draw="num" data-source="x_n_kpi" data-field="팀일당이동" data-row="0" data-fmt=".2f">—</span>회 · 활동 시작 평균 <span id="nt-start">—</span>', 'p')}
      </div>
      <div class="grid2">
        <div class="card"><h3>일별 판매 (대)</h3><div class="legend" data-source="x_n_daily_line"><span><i data-c="0"></i>토마스</span><span><i data-c="1"></i>비욘드</span></div>
          <div class="chart" data-draw="line" data-source="x_n_daily_line" data-x="일자" data-y="판매" data-series="인력사" data-order="토마스,비욘드" data-xfmt="date"></div></div>
        <div class="card"><h3>시간대별 판매 (대)</h3><div class="chart" data-draw="vbar" data-source="x_n_hour" data-x="시" data-y="판매" data-xsuffix="시"></div><p class="muted">판매 시각 기준. 18시 전은 활동 시작 전에 제출한 건입니다.</p></div>
      </div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>일별 현황</h3>
        <div class="tw"><table data-source="x_n_daily"><thead><tr><th data-field="일자">일자</th><th data-field="요일">요일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="토마스">토마스</th><th class="n" data-field="비욘드">비욘드</th><th class="n" data-field="활동팀">활동 팀</th><th class="n" data-field="판매팀">판매 팀</th><th class="n" data-field="팀당">활동 팀당</th><th class="n" data-field="가입율">가입 %</th><th class="n" data-field="이동">이동</th><th data-field="첫판매">첫 판매</th><th data-field="마지막판매">마지막 판매</th></tr></thead>
        <tbody data-draw="tbl" data-cols="일자,요일,판매,토마스,비욘드,활동팀,판매팀,팀당,가입율,이동,첫판매,마지막판매" data-fmts=",,,,,,,.2f,.0f,,,"></tbody></table></div>
        <p class="muted">활동 팀은 그날 활동 시작을 기록한 팀 수, 판매 팀은 판매가 1대 이상인 팀 수입니다.</p></div>
      <h2>인력사·팀</h2>
      <div class="card"><h3>인력사별</h3>
        <div class="tw"><table data-source="x_n_agency"><thead><tr><th data-field="인력사">인력사</th><th class="n" data-field="팀수">팀</th><th class="n" data-field="판매">판매</th><th class="n" data-field="비중">비중 %</th><th class="n" data-field="활동팀일">활동 팀·일</th><th class="n" data-field="판매팀일">판매 팀·일</th><th class="n" data-field="미판매비율">판매 0 %</th><th class="n" data-field="팀일당">활동 팀·일당</th><th class="n" data-field="가입율">가입 %</th><th class="n" data-field="카카오율">카카오 %</th><th class="n" data-field="리필율">리필 %</th><th class="n" data-field="이동">이동</th><th data-field="시작시각">활동 시작 평균</th><th data-field="종료시각">활동 종료 평균</th></tr></thead>
        <tbody data-draw="tbl" data-cols="인력사,팀수,판매,비중,활동팀일,판매팀일,미판매비율,팀일당,가입율,카카오율,리필율,이동,시작시각,종료시각" data-fmts=",,,.1f,,,.0f,.2f,.0f,.0f,.0f,,,"></tbody></table></div></div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>팀별 <small class="muted">판매 순 · 머리글을 누르면 정렬</small></h3>
        <div class="tw"><table data-source="x_n_team"><thead><tr><th data-field="인력사">인력사</th><th class="n" data-field="팀">팀</th><th data-field="에이전트">에이전트</th><th class="n" data-field="활동일">활동일</th><th class="n" data-field="판매일">판매일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="팀일당">활동일당</th><th class="n" data-field="최대">하루 최대</th><th class="n" data-field="가입율">가입 %</th><th class="n" data-field="이동">이동</th><th data-field="마지막판매">마지막 판매</th><th data-field="상태">상태</th></tr></thead>
        <tbody data-draw="tbl" data-cols="인력사,팀,에이전트,활동일,판매일,판매,팀일당,최대,가입율,이동,마지막판매,상태" data-fmts=",d,,,,,.2f,,.0f,,,"></tbody></table></div>
        <p class="muted">에이전트는 활동 기록·판매 제출에 적힌 이름을 많이 나온 순으로 4명까지 보여 줍니다. 상태는 선택한 기간에 판매가 한 대도 없으면 미판매입니다.</p></div>
      <div class="grid2" style="margin-top:var(--cds-gap-md)">
        <div class="card"><h3>에이전트별 판매 상위 15</h3>
          <div class="tw"><table data-source="x_n_agent"><thead><tr><th data-field="에이전트">에이전트</th><th data-field="인력사">인력사</th><th data-field="팀">팀</th><th class="n" data-field="판매일">판매일</th><th class="n" data-field="판매">판매</th><th class="n" data-field="일당">판매일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="에이전트,인력사,팀,판매일,판매,일당" data-fmts=",,,,,.2f"></tbody></table></div><p class="muted">판매 제출에 적힌 에이전트 기준(한 팀의 두 사람이 따로 제출합니다).</p></div>
        <div class="card"><h3>활동했지만 판매 0인 팀·일</h3>
          <div class="tw"><table data-source="x_n_zero"><thead><tr><th data-field="일자">일자</th><th data-field="인력사">인력사</th><th class="n" data-field="팀">팀</th><th data-field="에이전트">에이전트</th><th data-field="시작점포">시작 점포</th><th class="n" data-field="이동">이동</th><th data-field="시작">시작</th><th data-field="종료">종료</th></tr></thead>
          <tbody data-draw="tbl" data-cols="일자,인력사,팀,에이전트,시작점포,이동,시작,종료" data-fmts=",,d,,,,,"></tbody></table></div><p class="muted">최근 순 60건까지.</p></div>
      </div>
      <h2>계획표 대비 실제 <small class="muted">야간 방문 계획표(Visit Plan)의 팀·날짜별 계획 점포와 활동 기록·판매를 맞춘 것 · 인력사 선택 적용</small></h2>
      <div class="kpis">
        <div class="kpi"><div class="k">계획 점포에서 시작한 팀·일</div><div class="v"><span data-draw="num" data-source="x_n_plan_kpi" data-field="준수율" data-row="0" data-fmt=".0f">—</span><span class="u">%</span></div><div class="s">활동 기록 있는 <span data-draw="num" data-source="x_n_plan_kpi" data-field="활동" data-row="0">—</span>팀·일 중 <span data-draw="num" data-source="x_n_plan_kpi" data-field="준수" data-row="0">—</span> · 계획표 안 다른 점포 <span data-draw="num" data-source="x_n_plan_kpi" data-field="리스트내" data-row="0">—</span> · 계획표 밖 <span data-draw="num" data-source="x_n_plan_kpi" data-field="밖" data-row="0">—</span></div><div class="ic p"><svg viewBox="0 0 24 24"><path d="M9 12l2 2 4-5"/><circle cx="12" cy="12" r="9"/></svg></div></div>
        <div class="kpi"><div class="k">계획 점포에서 난 판매</div><div class="v"><span data-draw="num" data-source="x_n_plan_kpi" data-field="계획판매비중" data-row="0" data-fmt=".0f">—</span><span class="u">%</span></div><div class="s">계획 점포 <span data-draw="num" data-source="x_n_plan_kpi" data-field="계획판매" data-row="0">—</span>대 / 전체 <span data-draw="num" data-source="x_n_plan_kpi" data-field="팀판매" data-row="0">—</span>대</div><div class="ic o"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg></div></div>
        <div class="kpi"><div class="k">계획대로 시작한 팀·일당 판매</div><div class="v"><span data-draw="num" data-source="x_n_plan_kpi" data-field="준수팀일당" data-row="0" data-fmt=".2f">—</span><span class="u">대</span></div><div class="s">계획과 다른 점포에서 시작 <span data-draw="num" data-source="x_n_plan_kpi" data-field="미준수팀일당" data-row="0" data-fmt=".2f">—</span>대</div><div class="ic g"><svg viewBox="0 0 24 24"><path d="M4 17l5-6 4 4 7-8"/></svg></div></div>
        <div class="kpi"><div class="k">계획 점포 중 판매 0인 곳</div><div class="v"><span data-draw="num" data-source="x_n_plan_kpi" data-field="계획점포0" data-row="0">—</span><span class="u">곳</span></div><div class="s">계획 점포 <span data-draw="num" data-source="x_n_plan_kpi" data-field="계획점포" data-row="0">—</span>곳 중 · 실제로 간 점포 <span data-draw="num" data-source="x_n_plan_kpi" data-field="계획점포방문" data-row="0">—</span>곳</div><div class="ic r"><svg viewBox="0 0 24 24"><path d="M3 21h18M5 21V9l7-5 7 5v12"/></svg></div></div>
      </div>
      <div class="grid2">
        <div class="card"><h3>지점(영업 지점)별 계획 준수와 성과</h3>
          <div class="tw"><table data-source="x_n_plan_branch"><thead><tr><th data-field="지점">지점</th><th class="n" data-field="계획">계획 팀·일</th><th class="n" data-field="활동">활동</th><th class="n" data-field="준수">계획대로 시작</th><th class="n" data-field="준수율">준수 %</th><th class="n" data-field="계획판매">계획 점포 판매</th><th class="n" data-field="팀판매">전체 판매</th><th class="n" data-field="팀일당">활동 팀·일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="지점,계획,활동,준수,준수율,계획판매,팀판매,팀일당" data-fmts=",,,,.0f,,,.2f"></tbody></table></div>
          <p class="muted">지점은 계획표의 영업 지점(인천·동서울·남서울·수원)입니다. 준수율이 낮은데 판매가 높으면 현장이 계획표보다 점포를 더 잘 안다는 뜻입니다.</p></div>
        <div class="card"><h3>영업사원별 계획 점포 성과</h3>
          <div class="tw"><table data-source="x_n_plan_rep"><thead><tr><th data-field="영업사원">영업사원</th><th data-field="지점">지점</th><th class="n" data-field="계획">계획 팀·일</th><th class="n" data-field="점포수">계획 점포</th><th class="n" data-field="준수">계획대로 시작</th><th class="n" data-field="계획판매">계획 점포 판매</th><th class="n" data-field="계획점포당">계획 팀·일당</th><th class="n" data-field="판매0점포">판매 0 점포</th></tr></thead>
          <tbody data-draw="tbl" data-cols="영업사원,지점,계획,점포수,준수,계획판매,계획점포당,판매0점포" data-fmts=",,,,,,.2f,"></tbody></table></div>
          <p class="muted">영업사원이 고른 계획 점포에서 실제로 얼마나 팔렸는지. 계획 팀·일당은 계획 점포 판매를 계획 팀·일 수로 나눈 값입니다.</p></div>
      </div>
      <div class="grid2" style="margin-top:var(--cds-gap-md)">
        <div class="card"><h3>신규·기존 점포별</h3>
          <div class="tw"><table data-source="x_n_plan_newold"><thead><tr><th data-field="구분">구분</th><th class="n" data-field="계획">계획 팀·일</th><th class="n" data-field="준수">계획대로 시작</th><th class="n" data-field="준수율">준수 %</th><th class="n" data-field="계획판매">계획 점포 판매</th><th class="n" data-field="계획점포당">계획 팀·일당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="구분,계획,준수,준수율,계획판매,계획점포당" data-fmts=",,,.0f,,.2f"></tbody></table></div></div>
        <div class="card"><h3>계획 점포별 결과 <small class="muted">계획 횟수 많은 순</small></h3>
          <div class="toolbar"><input type="search" id="nt-plan-q" placeholder="점포명, 시군구, 영업사원으로 찾기" style="max-width:320px"><span class="muted" id="nt-plan-count"></span></div>
          <div class="tw"><table data-source="x_n_plan_store"><thead><tr><th data-field="점포명">점포</th><th data-field="브랜드">브랜드</th><th data-field="구분">구분</th><th data-field="시군구">시군구</th><th data-field="영업사원">영업사원</th><th class="n" data-field="계획">계획</th><th class="n" data-field="방문">실제 방문</th><th class="n" data-field="계획판매">판매</th><th class="n" data-field="방문당">방문당</th></tr></thead>
          <tbody data-draw="tbl" data-cols="점포명,브랜드,구분,시군구,영업사원,계획,방문,계획판매,방문당" data-fmts=",,,,,,,,.2f"></tbody></table></div>
          <p class="muted">처음에는 60곳, 검색하면 전부. 판매는 계획된 팀이 그 점포에서 판 수량입니다.</p></div>
      </div>
      <h2>점포·이동</h2>
      <div class="grid2">
        <div class="card"><h3>판매 상위 점포 20</h3>
          <div class="tw"><table data-source="x_n_store"><thead><tr><th data-field="점포명">점포</th><th data-field="브랜드">브랜드</th><th data-field="구분">구분</th><th class="n" data-field="판매">판매</th><th class="n" data-field="판매일">판매일</th><th class="n" data-field="팀수">팀</th><th data-field="인력사">인력사</th></tr></thead>
          <tbody data-draw="tbl" data-cols="점포명,브랜드,구분,판매,판매일,팀수,인력사" data-fmts=",,,,,,"></tbody></table></div></div>
        <div class="card"><h3>어디서 팔렸나</h3>
          <div class="tw"><table data-source="x_n_where"><thead><tr><th data-field="항목">항목</th><th class="n" data-field="판매">판매</th><th class="n" data-field="비중">비중 %</th></tr></thead>
          <tbody data-draw="tbl" data-cols="항목,판매,비중" data-fmts=",,.1f"></tbody></table></div>
          <h3 style="margin-top:var(--cds-gap-md)">점포 이동 사유</h3><div class="chart sm" data-draw="hbar" data-source="x_n_reason" data-label="사유" data-value="건수" data-empty="이동 기록 없음"></div></div>
      </div>
      <h2>주간과 같은 점포 비교 <small class="muted">보고용 리포트의 진행 완료 점포 자료(판매 0 방문 포함) 기준 · 인력사 선택은 적용되지 않습니다</small></h2>
      <div class="kpis">
        <div class="kpi"><div class="k">야간 점포 중 주간에도 간 곳</div><div class="v"><span data-draw="num" data-source="x_n_cmp_kpi" data-field="겹침" data-row="0">—</span><span class="u">곳</span></div><div class="s">야간 점포 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="야간점포" data-row="0">—</span>곳 중 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="겹침비율" data-row="0" data-fmt=".0f">—</span>%</div><div class="ic p"><svg viewBox="0 0 24 24"><path d="M3 21h18M5 21V9l7-5 7 5v12"/></svg></div></div>
        <div class="kpi"><div class="k">같은 점포 · 주간 점포·일당</div><div class="v"><span data-draw="num" data-source="x_n_cmp_kpi" data-field="주간평균" data-row="0" data-fmt=".2f">—</span><span class="u">대</span></div><div class="s">11월부터 주간 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="주간점포일" data-row="0">—</span>점포·일 · 판매 0 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="주간0비율" data-row="0" data-fmt=".0f">—</span>%</div><div class="ic o"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg></div></div>
        <div class="kpi"><div class="k">같은 점포 · 야간 점포·일당</div><div class="v"><span data-draw="num" data-source="x_n_cmp_kpi" data-field="야간평균" data-row="0" data-fmt=".2f">—</span><span class="u">대</span></div><div class="s">야간 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="야간점포일" data-row="0">—</span>점포·일 · 판매 0 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="야간0비율" data-row="0" data-fmt=".0f">—</span>% · 주간의 <span data-draw="num" data-source="x_n_cmp_kpi" data-field="비율" data-row="0" data-fmt=".0f">—</span>%</div><div class="ic g"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></div></div>
      </div>
      <div class="grid2">
        <div class="card"><h3>그 점포의 주간 실적별 야간 성과</h3>
          <div class="tw"><table data-source="x_n_cmp_band"><thead><tr><th data-field="구간">주간 점포·일당 구간</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="주간평균">주간 평균</th><th class="n" data-field="야간점포일">야간 점포·일</th><th class="n" data-field="야간평균">야간 점포·일당</th><th class="n" data-field="야간0비율">야간 판매 0 %</th></tr></thead>
          <tbody data-draw="tbl" data-cols="구간,점포수,주간평균,야간점포일,야간평균,야간0비율" data-fmts=",,.2f,,.2f,.0f"></tbody></table></div>
          <p class="muted">주간 실적은 9월 이후 주간 방문 3일 이상인 점포만 구간을 매겼습니다. 주간에 못 파는 점포에서 야간이 더 팔리면, 야간 점포는 주간 실적으로 고르면 안 된다는 뜻입니다.</p></div>
        <div class="card"><h3>야간이 주간을 잠식하나 <small class="muted">달 선택과 무관</small></h3>
          <div class="tw"><table data-source="x_n_cmp_canni"><thead><tr><th data-field="구분">구분</th><th class="n" data-field="점포수">점포</th><th class="n" data-field="전">야간 시작 전 주간 점포·일당</th><th class="n" data-field="후">시작 후</th><th class="n" data-field="변화">변화 %</th></tr></thead>
          <tbody data-draw="tbl" data-cols="구분,점포수,전,후,변화" data-fmts=",,.2f,.2f,+.1f"></tbody></table></div>
          <p class="muted" id="nt-canni-note">야간을 돌린 점포는 그 점포의 첫 야간 방문일 전(10/1부터)과 후의 주간 점포·일당을 비교하고, 야간을 안 간 점포는 11/16 전후로 나눠 같은 기간의 흐름(대조군)을 봅니다. 두 변화의 차이만큼이 잠식 신호입니다.</p></div>
      </div>
      <div class="card" style="margin-top:var(--cds-gap-md)"><h3>점포별 야간·주간 <small class="muted">야간 판매 순 · 머리글을 누르면 정렬</small></h3>
        <div class="toolbar"><input type="search" id="nt-cmp-q" placeholder="점포명, 브랜드, 코드로 찾기" style="max-width:360px"><span class="muted" id="nt-cmp-count"></span></div>
        <div class="tw"><table data-source="x_n_cmp_store"><thead><tr><th data-field="점포명">점포</th><th data-field="브랜드">브랜드</th><th data-field="구분">구분</th><th class="n" data-field="야간판매">야간 판매</th><th class="n" data-field="야간일수">야간 일수</th><th class="n" data-field="야간일당">야간 일당</th><th class="n" data-field="주간판매">주간 판매</th><th class="n" data-field="주간일수">주간 일수</th><th class="n" data-field="주간일당">주간 일당</th><th class="n" data-field="차이">야간−주간</th></tr></thead>
        <tbody data-draw="tbl" data-cols="점포명,브랜드,구분,야간판매,야간일수,야간일당,주간판매,주간일수,주간일당,차이" data-fmts=",,,,,.2f,,,.2f,+.2f"></tbody></table></div>
        <p class="muted">주간은 9월 이후 전체 주간 방문 기준. 처음에는 60곳, 검색하면 전부 나옵니다.</p></div>
      <h2>고객</h2>
      <div class="grid2">
        <div class="card"><h3>성별</h3><div class="donut" data-draw="donut" data-source="x_n_gender" data-label="항목" data-value="판매"></div></div>
        <div class="card"><h3>연령대</h3><div class="donut" data-draw="donut" data-source="x_n_age" data-label="항목" data-value="판매"></div></div>
        <div class="card"><h3>기존 사용 제품</h3><div class="donut" data-draw="donut" data-source="x_n_product" data-label="항목" data-value="판매"></div></div>
        <div class="card"><h3>색상</h3><div class="chart sm" data-draw="hbar" data-source="x_n_color" data-label="항목" data-value="판매"></div></div>
      </div>`;
    document.querySelector('.pl').appendChild(p);
  }

  function compute() {
    const inM = r => (!F.month || r.일자.slice(0, 7) === F.month) && (!F.agency || r.인력사 === F.agency);
    const R = S.filter(inM), G = L.filter(inM);
    const days = [...new Set([...R.map(r => r.일자), ...G.map(r => r.일자)])].sort();
    const rng = $('nt-range'); if (rng) rng.textContent = days.length ? '(' + days[0].slice(5).replace('-', '/') + ' ~ ' + days[days.length - 1].slice(5).replace('-', '/') + ')' : '';
    const td = r => r.일자 + '_' + r.팀;
    const starts = G.filter(r => r.기록구분 === '활동시작'), ends = G.filter(r => r.기록구분 === '활동종료'), moves = G.filter(r => r.기록구분 === '점포이동');
    const actTD = new Set(starts.map(td)); G.forEach(r => actTD.add(td(r)));   // 활동 기록이 하나라도 있으면 활동 팀·일
    const saleByTD = group(R, td);
    const avgTime = arr => { const v = arr.map(r => r.시각).filter(Boolean).map(t => +t.slice(0, 2) * 60 + +t.slice(3)); if (!v.length) return null; const m = Math.round(v.reduce((a, b) => a + b, 0) / v.length); return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
    const tot = sum(R, r => r.수량), multi = R.filter(r => r.수량 > 1).length;
    dash.set('x_n_kpi', [{ 판매: tot, 건수: R.length, 일수: days.length, 일평균: days.length ? r1(tot / days.length) : null, 하루팀: days.length ? r1(actTD.size / days.length) : null,
      활동팀일: actTD.size, 팀일당: actTD.size ? r2(tot / actTD.size) : null, 미판매비율: pct([...actTD].filter(k => !saleByTD.has(k)).length, actTD.size),
      가입율: rate(R, r => r.회원가입), 카카오율: rate(R, r => r.카카오), 리필율: rate(R, r => r.리필), 복수구매율: pct(multi, R.length), 기프트: sum(R, r => r.기프트),
      이동: moves.length, 팀일당이동: actTD.size ? r2(moves.length / actTD.size) : null }]);
    const st0 = $('nt-start'); if (st0) st0.textContent = avgTime(starts) || '—';
    const WD = ['일', '월', '화', '수', '목', '금', '토'];
    const byDay = group(R, r => r.일자), gDay = group(G, r => r.일자);
    const daily = days.map(d => { const g = byDay.get(d) || [], h = gDay.get(d) || []; const act = new Set(h.map(r => r.팀)); const sold = new Set(g.map(r => r.팀)); const times = g.map(r => r.시각).filter(Boolean).sort();
      return { 일자: d, 요일: WD[new Date(d + 'T00:00:00').getDay()], 판매: sum(g, r => r.수량), 토마스: sum(g.filter(r => r.인력사 === '토마스'), r => r.수량), 비욘드: sum(g.filter(r => r.인력사 === '비욘드'), r => r.수량),
        활동팀: act.size, 판매팀: sold.size, 팀당: act.size ? r2(sum(g, r => r.수량) / act.size) : null, 가입율: rate(g, r => r.회원가입), 이동: h.filter(r => r.기록구분 === '점포이동').length, 첫판매: times[0] || '', 마지막판매: times[times.length - 1] || '' }; });
    dash.set('x_n_daily', daily.slice().reverse());
    const line = []; daily.forEach(d => { AG.forEach(a => line.push({ 일자: d.일자, 인력사: a, 판매: d[a] })); }); dash.set('x_n_daily_line', line);
    dash.set('x_n_hour', [17, 18, 19, 20, 21].map(h => ({ 시: h, 판매: sum(R.filter(r => r.시 === h), r => r.수량) })));
    const ag = AG.map(a => { const g = R.filter(r => r.인력사 === a), h = G.filter(r => r.인력사 === a); const act = new Set(h.map(td)); const sold = new Set(g.map(td)); const v = sum(g, r => r.수량);
      return { 인력사: a, 팀수: uniq(h, r => r.팀), 판매: v, 비중: pct(v, tot), 활동팀일: act.size, 판매팀일: sold.size, 미판매비율: pct([...act].filter(k => !sold.has(k)).length, act.size), 팀일당: act.size ? r2(v / act.size) : null,
        가입율: rate(g, r => r.회원가입), 카카오율: rate(g, r => r.카카오), 리필율: rate(g, r => r.리필), 이동: h.filter(r => r.기록구분 === '점포이동').length, 시작시각: avgTime(h.filter(r => r.기록구분 === '활동시작')) || '', 종료시각: avgTime(h.filter(r => r.기록구분 === '활동종료')) || '' }; }).filter(o => o.판매 || o.활동팀일);
    dash.set('x_n_agency', ag);
    const teamKey = r => r.인력사 + '_' + r.팀;
    const tG = group(G, teamKey), tR = group(R, teamKey);
    const teams = [...new Set([...tG.keys(), ...tR.keys()])].map(k => { const h = tG.get(k) || [], g = tR.get(k) || []; const f = h[0] || g[0]; const perDay = group(g, r => r.일자); const nc = new Map(); h.flatMap(r => [r.에이전트, r.파트너]).concat(g.map(r => r.에이전트)).filter(Boolean).flatMap(x => x.split(/[,·]/)).map(x => x.trim()).filter(Boolean).forEach(x => nc.set(x, (nc.get(x) || 0) + 1));
      const nl = [...nc.entries()].sort((x, y) => y[1] - x[1]).map(x => x[0]); const names = nl.length > 4 ? nl.slice(0, 4).concat(['외 ' + (nl.length - 4) + '명']) : nl;
      const v = sum(g, r => r.수량); const act = uniq(h, r => r.일자) || uniq(g, r => r.일자); const lastSale = g.length ? g.map(r => r.일자).sort().pop() : null;
      return { 인력사: f.인력사, 팀: f.팀, 에이전트: names.join(' · '), 활동일: act, 판매일: perDay.size, 판매: v, 팀일당: act ? r2(v / act) : null, 최대: Math.max(0, ...[...perDay.values()].map(d => sum(d, r => r.수량))), 가입율: rate(g, r => r.회원가입), 이동: h.filter(r => r.기록구분 === '점포이동').length, 마지막판매: lastSale ? lastSale.slice(5).replace('-', '/') : '', 상태: v ? '정상' : '미판매' }; })
      .sort((a, b) => b.판매 - a.판매 || a.팀 - b.팀);
    dash.set('x_n_team', teams);
    const aG = group(R.filter(r => r.에이전트), r => r.에이전트 + '_' + r.인력사);
    dash.set('x_n_agent', [...aG.values()].map(g => ({ 에이전트: g[0].에이전트, 인력사: g[0].인력사, 팀: [...new Set(g.map(r => r.팀))].sort((a, b) => a - b).join(', '), 판매일: uniq(g, r => r.일자), 판매: sum(g, r => r.수량), 일당: r2(sum(g, r => r.수량) / uniq(g, r => r.일자)) })).sort((a, b) => b.판매 - a.판매).slice(0, 15));
    const zero = [...group(G, td).entries()].filter(([k]) => !saleByTD.has(k)).map(([k, h]) => { const st = h.find(r => r.기록구분 === '활동시작') || h[0], en = h.filter(r => r.기록구분 === '활동종료').pop();
      return { 일자: h[0].일자, 인력사: h[0].인력사, 팀: h[0].팀, 에이전트: [...new Set(h.flatMap(r => [r.에이전트, r.파트너]).filter(Boolean))].join(' · '), 시작점포: st.점포명 || '', 이동: h.filter(r => r.기록구분 === '점포이동').length, 시작: (st && st.시각) || '', 종료: (en && en.시각) || '' }; })
      .sort((a, b) => b.일자.localeCompare(a.일자) || a.팀 - b.팀).slice(0, 60);
    dash.set('x_n_zero', zero);
    const sG = group(R.filter(r => r.점포명), r => (r.점포코드 || '') + '_' + r.점포명);
    dash.set('x_n_store', [...sG.values()].map(g => ({ 점포명: g[0].점포명, 브랜드: g[0].브랜드, 구분: g[0].구분, 판매: sum(g, r => r.수량), 판매일: uniq(g, r => r.일자), 팀수: uniq(g, r => r.인력사 + '_' + r.팀), 인력사: [...new Set(g.map(r => r.인력사))].join(' · ') })).sort((a, b) => b.판매 - a.판매).slice(0, 20));
    const share = (keyf, label) => [...group(R, keyf).entries()].map(([k, g]) => ({ 항목: (label ? label + ' · ' : '') + k, 판매: sum(g, r => r.수량), 비중: pct(sum(g, r => r.수량), tot) })).sort((a, b) => b.판매 - a.판매);
    dash.set('x_n_where', [...share(r => r.구분, '구분'), ...share(r => r.브랜드, '브랜드'), ...share(r => r.경로, '경로')]);
    const reason = new Map(); moves.forEach(r => (r.이동사유 || '사유 없음').split('·').map(x => x.trim()).forEach(x => reason.set(x, (reason.get(x) || 0) + 1)));
    dash.set('x_n_reason', [...reason.entries()].map(([k, v]) => ({ 사유: k, 건수: v })).sort((a, b) => b.건수 - a.건수));
    dash.set('x_n_gender', share(r => r.성별)); dash.set('x_n_age', share(r => r.연령대).sort((a, b) => a.항목.localeCompare(b.항목))); dash.set('x_n_product', share(r => r.사용제품).slice(0, 8)); dash.set('x_n_color', share(r => r.색상));
    const note = $('nt-note'); if (note) note.textContent = R.length + '건 · 활동 기록 ' + G.length + '건';
    planCompute(R, G);
    if (CMP) { const c = CMP.months[F.month || 'all'] || CMP.months.all; dash.set('x_n_cmp_kpi', c.kpi); dash.set('x_n_cmp_band', c.band); dash.set('x_n_cmp_canni', CMP.canni); CMPS = c.stores; cmpSearch(); }
  }

  let PLS = [];
  function planCompute(R, G) {
    const last = S.length ? S.map(r => r.일자).sort().pop() : null;
    const P = PL.filter(r => (!F.month || r.일자.slice(0, 7) === F.month) && (!F.agency || r.인력사 === F.agency) && (!last || r.일자 <= last));
    const act = P.filter(r => r.활동기록), on = act.filter(r => r.계획시작), off = act.filter(r => !r.계획시작);
    const stores = group(P, r => r.점포코드);
    const visited = [...stores.values()].filter(g => g.some(r => r.계획방문)).length, zero = [...stores.values()].filter(g => !sum(g, r => r.계획판매)).length;
    dash.set('x_n_plan_kpi', [{ 활동: act.length, 준수: on.length, 준수율: pct(on.length, act.length), 리스트내: off.filter(r => r.리스트내시작).length, 밖: off.filter(r => !r.리스트내시작).length,
      계획판매: sum(P, r => r.계획판매), 팀판매: sum(P, r => r.팀판매), 계획판매비중: pct(sum(P, r => r.계획판매), sum(P, r => r.팀판매)),
      준수팀일당: on.length ? r2(sum(on, r => r.팀판매) / on.length) : null, 미준수팀일당: off.length ? r2(sum(off, r => r.팀판매) / off.length) : null, 계획점포: stores.size, 계획점포방문: visited, 계획점포0: zero }]);
    const agg = (keyf, label) => [...group(P, keyf).entries()].map(([k, g]) => { const a = g.filter(r => r.활동기록), o = a.filter(r => r.계획시작); const st = group(g, r => r.점포코드);
      return { [label]: k, 지점: g[0].지점, 계획: g.length, 활동: a.length, 준수: o.length, 준수율: pct(o.length, a.length), 계획판매: sum(g, r => r.계획판매), 팀판매: sum(g, r => r.팀판매), 팀일당: a.length ? r2(sum(a, r => r.팀판매) / a.length) : null,
        점포수: st.size, 계획점포당: r2(sum(g, r => r.계획판매) / g.length), 판매0점포: [...st.values()].filter(x => !sum(x, r => r.계획판매)).length }; });
    dash.set('x_n_plan_branch', agg(r => r.지점, '지점').sort((a, b) => b.팀판매 - a.팀판매));
    dash.set('x_n_plan_rep', agg(r => r.영업사원, '영업사원').sort((a, b) => b.계획판매 - a.계획판매));
    dash.set('x_n_plan_newold', agg(r => r.신규기존 || '미기재', '구분'));
    PLS = [...stores.values()].map(g => ({ 점포명: g[0].점포명, 브랜드: g[0].브랜드, 구분: g[0].구분, 시군구: g[0].시군구, 영업사원: [...new Set(g.map(r => r.영업사원))].join(' · '), 계획: g.length, 방문: g.filter(r => r.계획방문).length, 계획판매: sum(g, r => r.계획판매), 방문당: g.filter(r => r.계획방문).length ? r2(sum(g, r => r.계획판매) / g.filter(r => r.계획방문).length) : null }))
      .sort((a, b) => b.계획 - a.계획 || b.계획판매 - a.계획판매);
    planSearch();
  }
  function planSearch() {
    const q = ($('nt-plan-q') ? $('nt-plan-q').value : '').trim().toLowerCase();
    const list = q ? PLS.filter(o => [o.점포명, o.시군구, o.영업사원, o.브랜드].some(v => v && String(v).toLowerCase().includes(q))) : PLS.slice(0, 60);
    dash.set('x_n_plan_store', list); const c = $('nt-plan-count'); if (c) c.textContent = (q ? list.length + '곳' : '계획 점포 ' + PLS.length + '곳 중 60곳');
  }
  let CMPS = [];
  function cmpSearch() {
    const q = ($('nt-cmp-q') ? $('nt-cmp-q').value : '').trim().toLowerCase();
    const list = q ? CMPS.filter(o => [o.점포명, o.브랜드, o.점포코드].some(v => v && String(v).toLowerCase().includes(q))) : CMPS.slice(0, 60);
    dash.set('x_n_cmp_store', list);
    const cnt = $('nt-cmp-count'); if (cnt) cnt.textContent = (q ? list.length + '곳' : '야간 점포 ' + CMPS.length + '곳 중 60곳');
  }
  async function init() {
    build();
    const decode = j => j.rows || j;
    try { [S, L] = await Promise.all(['night_sales', 'night_log'].map(async n => decode(await (await fetch('data/' + n + '.json?v=' + Date.now())).json()))); } catch (e) { console.error('야간 자료', e); }
    try { CMP = await (await fetch('data/night_cmp.json?v=' + Date.now())).json(); } catch (e) { console.warn('야간 비교 자료 없음', e); }
    try { PL = (await (await fetch('data/night_plan.json?v=' + Date.now())).json()).rows; } catch (e) { console.warn('야간 계획표 없음', e); }
    $('nt-plan-q').addEventListener('input', () => { planSearch(); dash.render(); });
    $('nt-cmp-q').addEventListener('input', () => { cmpSearch(); dash.render(); });
    const months = [...new Set(S.map(r => r.일자.slice(0, 7)))].sort(); const sel = $('nt-month');
    months.forEach(m => { const o = document.createElement('option'); o.value = m; o.textContent = parseInt(m.slice(5, 7)) + '월'; sel.appendChild(o); });
    if (months.length) { F.month = months[months.length - 1]; sel.value = F.month; }
    sel.addEventListener('change', () => { F.month = sel.value; compute(); dash.render(); });
    $('nt-agency').addEventListener('change', e => { F.agency = e.target.value; compute(); dash.render(); });
    compute(); dash.render();
    if (location.hash === '#night') showPanel();
  }
  init();
})();

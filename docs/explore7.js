// ===== 7단계: 2026 결산 (내부 논의용) — docs/data/review.json(scripts/build_review.py) + plan_agent·agency·monthly_agency·store_grade_summary =====
// 올해 활동을 "무슨 일이 있었나 → 부족했던 점 → 내년 논의 안 → 논의 질문" 순으로 주제별로 정리한다. 글은 아래 SECTIONS 에서 고친다.
(() => {
  const $ = id => document.getElementById(id);
  const n0 = v => v == null ? '—' : Math.round(v).toLocaleString();
  const n1 = v => v == null ? '—' : (+v).toFixed(1);
  const n2 = v => v == null ? '—' : (+v).toFixed(2);
  let R = null, P = null, G = null, AG = [], H = null;

  const css = `
.pl .rv-lead{background:var(--color-panel);border-radius:14px;box-shadow:var(--card-shadow);padding:18px 20px;margin-bottom:var(--cds-gap-lg);max-width:none}
.pl .rv-lead b{font-weight:700}
.pl .rv-sec{margin-top:var(--cds-gap-xl)}
.pl .rv-sec h2{display:flex;align-items:center;gap:10px;margin-top:0}
.pl .rv-sec h2 .no{display:inline-flex;width:28px;height:28px;border-radius:8px;background:var(--color-accent-soft);color:var(--color-accent);align-items:center;justify-content:center;font-size:14px;font-weight:700}
.pl .rv-one{font-size:var(--cds-font-size-body);margin:0 0 var(--cds-gap-md);max-width:80ch}
.pl .rv-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:var(--cds-gap-md);margin-top:var(--cds-gap-md)}
.pl .rv-cols .card h3{display:flex;align-items:center;gap:8px}
.pl .rv-cols .card h3 i{width:8px;height:8px;border-radius:50%;display:inline-block}
.pl .rv-cols ul{margin:0;padding-left:18px;font-size:var(--cds-font-size-caption);line-height:1.55;color:var(--color-fg)}
.pl .rv-cols li{margin-bottom:6px}
.pl .rv-cols li b{font-weight:600}
.pl .rv-tbl td.n{font-variant-numeric:tabular-nums}
.pl .rv-decide{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:var(--cds-gap-sm)}
.pl .rv-decide .card p{margin:0;font-size:var(--cds-font-size-caption);line-height:1.5}
.pl .rv-decide .card .q{font-weight:600;font-size:var(--cds-font-size-body);margin-bottom:6px}
.pl .rv-foot{margin-top:var(--cds-gap-xl)}
.pl .rv-tabs{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 var(--cds-gap-lg)}
.pl .rv-tabs button{border:0;border-radius:999px;padding:7px 14px;font:inherit;font-size:13px;cursor:pointer;background:var(--color-panel);color:var(--color-fg);box-shadow:var(--card-shadow)}
.pl .rv-tabs button.on{background:var(--color-accent);color:#fff}
.pl .rv-tab[hidden]{display:none}
.pl .rv-tab .rv-sec{margin-top:0}
`;

  function build() {
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    const nav = $('tabs'); const ref = nav.querySelector('a[data-panel="p-long-volume"]');
    const a = document.createElement('a'); a.href = '#review'; a.dataset.panel = 'p-review'; a.dataset.title = '2026 결산'; a.title = '2026 결산';
    a.innerHTML = '<svg viewBox="0 0 24 24"><path d="M5 4h14v16H5z"/><path d="M9 9h6M9 13h6M9 17h3"/></svg><span>2026 결산</span>';
    nav.insertBefore(a, ref);
    const p = document.createElement('div'); p.className = 'panel'; p.id = 'p-review'; p.hidden = true;
    p.innerHTML = '<h2 id="review">2026 결산 <small class="muted">내부 논의용 · 수치는 자료가 갱신되면 같이 바뀝니다</small></h2><div id="rv-body" class="muted">불러오는 중…</div>';
    document.querySelector('.pl').appendChild(p);
  }

  const tbl = (src, cols, fmts, heads) => `<div class="tw"><table class="rv-tbl" data-source="${src}"><thead><tr>${cols.map((c, i) => `<th${i ? ' class="n"' : ''} data-field="${c}">${(heads || cols)[i]}</th>`).join('')}</tr></thead><tbody data-draw="tbl" data-cols="${cols.join(',')}" data-fmts="${fmts}"></tbody></table></div>`;
  const cols3 = (lack, next, ask) => `<div class="rv-cols">
    <div class="card"><h3><i style="background:var(--color-bad)"></i>부족했던 점</h3><ul>${lack.map(x => `<li>${x}</li>`).join('')}</ul></div>
    <div class="card"><h3><i style="background:var(--color-ok)"></i>내년 논의 안</h3><ul>${next.map(x => `<li>${x}</li>`).join('')}</ul></div>
    <div class="card"><h3><i style="background:var(--color-accent)"></i>같이 정할 것</h3><ul>${ask.map(x => `<li>${x}</li>`).join('')}</ul></div></div>`;
  const sec = (no, title, one, body, lack, next, ask) => `<section class="rv-sec"><h2><span class="no">${no}</span>${title}</h2><p class="rv-one">${one}</p>${body}${cols3(lack, next, ask)}</section>`;

  function render() {
    const T = R.target_total, E = R.eff_summary, S = R.store_summary, PS = R.people_summary, AC = R.agency_counter;
    const convNow = R.target_month.filter(r => r.전환율).map(r => r.전환율); const convAvg = convNow.reduce((a, b) => a + b, 0) / convNow.length;
    const convLY = R.conv_last_year.map(r => r.전환율); const convLYAvg = convLY.reduce((a, b) => a + b, 0) / convLY.length;
    const agBest = AG.reduce((a, b) => a.팀일평균 > b.팀일평균 ? a : b), agWorst = AG.reduce((a, b) => a.팀일평균 < b.팀일평균 ? a : b);
    const V = G.검증; const vb = k => V.find(x => x.등급 === k) || {}; const vtot = V.reduce((a, x) => a + x.점포일, 0);
    const lowDays = ['C', 'D', '보류', '미방문(신규)'].reduce((a, k) => a + (vb(k).점포일 || 0), 0);
    const nsm = R.new_store_month; const spring = nsm.slice(0, 4), fall = nsm.filter(r => ['9월', '10월', '11월', '12월'].includes(r.월));
    const avg = (arr, k) => arr.reduce((a, r) => a + r[k], 0) / arr.length;
    const rb = k => R.revisit_by_first.find(x => x.첫방문결과 === k) || {};
    const gap = k => R.revisit_gap.find(x => x.간격 === k) || {};
    const pa = P.agency;

    // 데이터 소스
    dash.set('x_rv_target', R.target_month.filter(r => r.목표).map(r => ({ ...r, 월: r.월명 })));
    dash.set('x_rv_eff', R.eff_month);
    dash.set('x_rv_tenure', P.tenure);
    dash.set('x_rv_curve', P.curve.map(r => ({ 구간: r.구간, 사람: r.사람, 일당: r.일당 })));
    dash.set('x_rv_pagency', pa);
    dash.set('x_rv_agency', AG.map(r => ({ 인력사: r.인력사, 활동팀일: r.활동팀일, 판매: r.판매, 팀일평균: r.팀일평균, 미판매율: r.미판매율 })));
    dash.set('x_rv_agency_year', R.agency_year);
    const mAg = (dash.data('monthly_agency').data || []).map(r => ({ ...r, 인력사: r.인력사.replace('토마스컴퍼니', '토마스') }));
    dash.set('x_rv_magency', mAg);
    dash.set('x_rv_valid', V);
    dash.set('x_rv_newstore', nsm);
    dash.set('x_rv_revisit', R.revisit_by_first);
    dash.set('x_rv_gap', R.revisit_gap);

    const tiles = [
      ['본사 목표 달성', n1(T.달성률), '%', `${T.범위} · 목표를 채운 달 ${T.달성한달}/${T.달수}`],
      ['팀·일당 판매', `<span style="font-size:22px">${n2(E.첫달팀일당)} → ${n2(E.정점팀일당)}</span>`, '대', `${E.첫달} → ${E.정점달}(팀·일 최다)`],
      ['방문자 대비 판매', n1(convAvg), '%', `작년 평균 ${n1(convLYAvg)}% · 2년째 제자리`],
      ['에이전트 이탈', n1(PS.이탈률), '%', `${n0(PS.사람)}명 중 ${n0(PS.이탈)}명 · 활동일 중앙값 ${PS.중앙활동일}일`],
      [`${PS.긴구간} 남은 ${n0(PS.긴사람)}명`, n1(PS.긴판매비중), '%', `전체 판매에서 차지한 비중 (사람의 ${n1(PS.긴사람비중)}%)`],
      ['미판매 점포·일', n1(S.미판매율), '%', `${n0(S.점포일)} 점포·일 중 · 점포·일당 ${n2(S.일당)}대`],
    ];
    const kpis = `<div class="tiles">${tiles.map(([k, v, u, s]) => `<div class="tile"><div class="k">${k}</div><div class="v">${v}<span class="u">${u}</span></div><div class="muted">${s}</div></div>`).join('')}</div>`;

    const lead = `<div class="rv-lead"><p style="max-width:none"><b>한 줄로:</b> 올해는 "사람을 더 넣어서 판 해"였지 "더 잘 팔게 된 해"가 아니었습니다. 본사 목표의 ${n1(T.달성률)}%를 냈고, 그 판매는 상위 ${n1(PS.긴사람비중)}%의 사람과 상위 10%의 점포에서 나왔으며, 나머지는 팀·일을 사서 메웠습니다. 방문자 대비 판매율은 2년째 ${n1(convAvg)}% 언저리라 "파는 방법"은 나아지지 않았고, "파는 사람"은 사흘마다 바뀌었습니다. 팀 수 배분과 증원 시점은 성과 자료 없이 정해졌고, 팀·일당 고정 정산에서 가장 비싼 숫자인 "빈 날"은 10월 이전엔 세지도 못했습니다.</p>
      <p class="muted" style="margin:0;max-width:none">이 화면은 내년 설계를 위한 내부 논의 자료입니다. 디바이스 가격·종류·본사 정책처럼 우리가 바꿀 수 없는 것은 빼고, 우리가 결정한 것(팀 수 배분, 인력사, 점포, 하루 운영, 자료)만 돌아봅니다. 주제는 계속 더해집니다.</p></div>`;

    const s1 = sec(1, '목표와 투입', `목표를 사실상 채운 달은 4월 하나이고, 팀·일을 ${n1(E.팀일증가율)}% 늘려 판매를 ${n1(E.판매증가율)}% 올렸습니다.`,
      `<div class="grid2">
        <div class="card"><h3>월별 본사 목표 대비 (보고용 리포트)</h3>${tbl('x_rv_target', ['월', '목표', '판매', '달성률', '방문자', '전환율'], ',,,.1f,,.2f', ['월', '목표', '판매', '달성 %', '방문자', '방문자 대비 %'])}<p class="muted">11월 목표는 주간 4,500 + 야간 500. 전환율 = 판매 ÷ 방문자. 7~8월은 방문자가 반으로 줄었고 목표도 낮았지만 달성률이 가장 낮았습니다.</p></div>
        <div class="card"><h3>팀·일을 늘릴수록 팀·일당은 떨어졌다 (판매 시트 기준)</h3><div class="legend"><span><i style="background:${dash.colors[0]}"></i>팀·일</span><span><i style="background:${dash.colors[1]}"></i>팀·일당 판매 (×100)</span></div><div class="chart" data-draw="line" data-source="x_rv_eff" data-x="월" data-y="팀일,팀일당" data-scale="1,100" data-fmt=",,.2f"></div><p class="muted">${E.첫달} ${n0(E.첫달팀일)} 팀·일에 ${n2(E.첫달팀일당)}대 → ${E.정점달} ${n0(E.정점팀일)} 팀·일에 ${n2(E.정점팀일당)}대. 팀·일은 판매가 있었던 팀·일만 센 값이라 실제 투입은 이보다 많습니다.</p></div>
      </div>`,
      ['9월부터 목표를 쫓느라 팀을 늘렸지만 달성률은 87→89%로 거의 움직이지 않았습니다. 늘린 만큼 효율이 빠져 제자리였습니다.',
       '7~8월은 방문자가 5만에서 2만으로 줄었는데 운영 방식을 바꾸지 않았습니다. 회원가입 완료율도 이 두 달에 70%·40%로 무너졌습니다.',
       '만난 사람 대비 판매율이 변하지 않아, 목표를 채우는 길이 "방문자를 더 모으기 = 팀 수 늘리기"뿐이었습니다. 그 비용이 회전율로 돌아왔습니다.'],
      ['목표를 받을 때 "몇 팀으로 낼지"를 먼저 정하고, 팀을 늘리는 결정은 팀·일당이 유지되는 범위 안에서만 합니다.',
       '여름(7~8월)은 운영 시간·지역을 바꾸는 별도 계획을 미리 세웁니다. 방문자가 반으로 줄 걸 알고 들어가는 달입니다.',
       '전환율(방문자 대비 판매)을 월 목표와 함께 관리 지표로 올립니다. 10%에서 11%로만 가도 같은 팀 수로 10% 더 팝니다.'],
      ['본사가 내년 목표를 올해 수준으로 주면, 같은 팀 수로 받을지 팀 수를 줄이고 사람을 붙잡는 쪽으로 협상할지.',
       '여름 두 달을 축소 운영할지, 다른 방식(야간·실내·행사)으로 바꿀지.']);

    const s2 = sec(2, '사람: 붙잡지 못했다', `판매 기록이 있는 ${n0(PS.사람)}명 중 ${n1(PS.이탈률)}%가 떠났고 절반은 사흘 안에 끝났습니다. 그런데 떠난 사람도 잘 팔고 있었습니다.`,
      `<div class="grid2">
        <div class="card"><h3>얼마나 오래 일했고 얼마나 팔았나</h3>${tbl('x_rv_tenure', ['구간', '사람', '사람비중', '판매', '판매비중', '일당'], ',,.1f,,.1f,.2f', ['활동일', '사람', '사람 %', '판매', '판매 %', '일당'])}<p class="muted">1~3일만 일한 ${n0(PS.짧은사람)}명(${n1(PS.짧은사람비중)}%)이 판매의 ${n1(PS.짧은판매비중)}%, ${PS.긴구간} 남은 ${n0(PS.긴사람)}명(${n1(PS.긴사람비중)}%)이 ${n1(PS.긴판매비중)}%를 냈습니다.</p></div>
        <div class="card"><h3>며칠째 일하는 사람의 하루 판매 (대)</h3><div class="chart" data-draw="hbar" data-source="x_rv_curve" data-label="구간" data-value="일당" data-fmt=".2f" data-sub="사람" data-subunit="명"></div><p class="muted">첫날 ${n2(PS.첫날일당)}대, 안정권 ${n2(PS.안정일당)}대. 신입도 첫날부터 거의 똑같이 팝니다. 숙련으로 올라간 게 아니라 잘 파는 사람이 남은 것입니다.</p></div>
        <div class="card"><h3>인력사별 유지</h3>${tbl('x_rv_pagency', ['인력사', '사람', '평균활동일', '이탈률', '30일이상비율', '일당'], ',,.1f,.1f,.1f,.2f', ['인력사', '사람', '평균 활동일', '이탈 %', '30일 이상 %', '일당'])}<p class="muted">떠난 사람의 떠나기 전 평균 일당 ${n2(PS.이탈평균일당)}대, 성과가 떨어지다 나간 비율 ${n1(PS.하락이탈비율)}%. 못 팔아서 나간 게 아닙니다.</p></div>
      </div>`,
      ['회사가 산 건 "판매 인력"이 아니라 "판매 인력의 첫 사흘"이었습니다. 3일 하고 나갈 사람에게는 점포 목록도 체크리스트도 평가도 붙지 않습니다.',
       '왜 나갔는지 적힌 자료가 한 줄도 없습니다. 급여·일정·이동 거리·관리 중 무엇이 문제였는지 지금은 알 수 없습니다.',
       '10월 증원 때 신규 149명이 들어오고 같은 달 161명이 나갔습니다. 팀을 늘린 달에 사람이 통째로 갈렸고, 그 달 일당이 연중 최저였습니다.',
       '섭외·관리·급여는 인력사 몫이라 회사가 직접 붙잡을 수단은 없지만, 유지 기간을 요구하거나 측정한 적도 없었습니다.'],
      ['인력사 계약에 "신규 비율 상한"과 "최소 유지 기간"을 넣고, 월별 신규·이탈·30일 이상 비율을 회사가 봅니다.',
       '이탈 사유를 인력사가 한 줄이라도 적어 내게 합니다(급여·일정·거리·관리·개인 사정). 내년 결산에서 이 표가 있어야 합니다.',
       '30일 넘게 남은 사람을 따로 관리합니다. 올해 기준 70명이 판매의 60%입니다. 이들이 내년에도 남는지가 내년 실적의 절반입니다.'],
      ['인력사 정산(팀·일당 고정)에 유지 기간이나 성과를 연동할 여지가 있는지.',
       '인력사가 사람을 붙잡게 만들려면 무엇을 바꿔야 하는지(단가, 장기 계약, 교통비, 배정 안정성).']);

    const s3 = sec(3, '인력사와 팀 수 배분', `파는 날엔 세 인력사가 비슷한데(연간 팀·일당 차이 9%), 빈 날까지 넣으면 ${agBest.인력사.replace('토마스컴퍼니', '토마스')} ${n2(agBest.팀일평균)} 대 ${agWorst.인력사.replace('토마스컴퍼니', '토마스')} ${n2(agWorst.팀일평균)}으로 2배가 납니다.`,
      `<div class="grid2">
        <div class="card"><h3>10~11월 활동 기록 기준 (빈 날 포함)</h3>${tbl('x_rv_agency', ['인력사', '활동팀일', '판매', '팀일평균', '미판매율'], ',,,.2f,.1f', ['인력사', '활동 팀·일', '판매', '팀·일당', '미판매 팀·일 %'])}<p class="muted">10월 이전엔 활동 기록이 없어 빈 날을 셀 수 없습니다. 4~9월에 지불한 팀·일 중 빈 날 비율은 지금도 모릅니다.</p></div>
        <div class="card"><h3>연간 (판매가 있었던 팀·일만)</h3>${tbl('x_rv_agency_year', ['인력사', '팀일', '판매', '팀일당'], ',,,.2f', ['인력사', '팀·일', '판매', '팀·일당'])}<p class="muted">파는 날의 실력은 비슷합니다. 차이는 "빈 날이 얼마나 많으냐"이고, 그건 신입 비율과 이어집니다.</p></div>
        <div class="card"><h3>월별 인력사 팀·일당 (대)</h3><div class="legend" data-source="x_rv_magency"><span><i style="background:${dash.colors[0]}"></i>토마스</span><span><i style="background:${dash.colors[1]}"></i>비욘드</span><span><i style="background:${dash.colors[3]}"></i>후킷</span></div><div class="chart" data-draw="line" data-source="x_rv_magency" data-x="월" data-y="팀일당" data-series="인력사" data-order="토마스,비욘드,후킷" data-fmt=".2f"></div></div>
        <div class="card"><h3>배분이 성과를 따랐다면 (10~11월 어림)</h3><p>세 곳 합계 ${n0(AC.활동팀일)} 팀·일에 ${n0(AC.판매)}대. 전부 ${agBest.인력사.replace('토마스컴퍼니', '토마스')} 수준(${n2(AC.최고팀일당)})이었다면 <b>${n0(AC.최고수준판매)}대(+${n1(AC.증가율)}%)</b>, 또는 같은 판매를 <b>${n0(AC.필요팀일)} 팀·일</b>로 내고 ${n0(AC.절감팀일)} 팀·일(${n1(AC.절감율)}%)을 안 사도 됐습니다.</p><p class="muted">한 인력사가 그만큼 팀을 더 댈 수 있었느냐는 별개입니다. 방향을 보는 숫자입니다.</p></div>
      </div>`,
      ['팀 수 배분이 성과와 무관했습니다. 가장 약한 인력사에 가장 강한 인력사와 거의 같은 팀을 줬습니다.',
       '증원 때 "누구로 채우느냐"를 묻지 않았습니다. 성과 좋은 인력사에 팀을 더 줘도 신입으로 채우면 같은 결과가 났습니다(10월 토마스 4.66→3.36).',
       '인력사에 요구한 운영 기준(출근 시각, 하루 점포 수, 활동 기록, 신입 비율, 이탈 사유)이 없었습니다. 머릿수를 채우는 게 곧 일이었습니다.',
       'SV(인력사 소속)별 팀·일당이 6.15에서 1.25까지 5배 차이인데 SV를 평가하거나 교체를 요구한 기록이 없습니다.'],
      ['팀 수 배분을 분기마다 "빈 날 포함 팀·일당"으로 다시 정합니다. 기준 미달이면 다음 분기 팀 수를 줄입니다.',
       '증원은 "기존 인력 유지율"이 기준 이상인 인력사에만 줍니다. 신입으로만 채우는 증원은 받지 않습니다.',
       '인력사 월간 보고에 신규·이탈·활동 기록 제출률·SV별 성과를 넣고, 회사가 매달 같은 표로 봅니다.'],
      ['세 인력사 체제를 유지할지, 성과 기준으로 둘로 줄일지.',
       '인력사 단가를 성과·유지와 연동하는 협상이 가능한지, 가능하다면 어느 수준부터인지.']);

    // ---- 후킷 뜯어보기 (review_hookit.json · scripts/build_hookit.py)
    let sH = '';
    if (H) {
      const hop = k => H.ops.find(x => x.인력사 === k) || {}; const ho = hop('후킷'), ht = hop('토마스'), hb = hop('비욘드');
      const hsv = H.sv_oct.find(x => x.인력사 === '후킷') || {}; const hlog = (H.lograte || []).find(x => x.인력사 === '후킷') || {};
      const hss = H.same_store.find(x => x.인력사 === '후킷') || {}; const hz = H.zero_revisit.find(x => x.인력사 === '후킷') || {};
      const hp = H.people.find(x => x.인력사 === '후킷') || {}, tp = H.people.find(x => x.인력사 === '토마스') || {};
      const ydp = k => (H.region || []).find(x => x.시군구 === k) || {};
      const rm = H.region_month || []; const rmL = rm[rm.length - 1] || {}, rm0 = rm[0] || {};
      const inc = rm.filter(r => r.인천일당 != null).map(r => r.인천일당);
      ['x_hk_month', 'x_hk_week', 'x_hk_sep', 'x_hk_cohort', 'x_hk_team', 'x_hk_people', 'x_hk_flow', 'x_hk_ops', 'x_hk_opsm', 'x_hk_sv', 'x_hk_region', 'x_hk_rmonth', 'x_hk_ly', 'x_hk_same', 'x_hk_zero', 'x_hk_rec', 'x_hk_svoct', 'x_hk_log', 'x_hk_wd', 'x_hk_late']
        .forEach((k, i) => dash.set(k, [H.month, H.week, H.sep_mix, H.cohort, H.team123, H.people, H.hk_flow, H.ops, H.ops_month, H.sv, H.region, H.region_month, H.ly_month, H.same_store, H.zero_revisit, H.rec_month, H.sv_oct, H.lograte || [], H.weekday, H.late_share][i] || []));
      const hk_tiles = [
        ['10~12월 팀·일당', n2(ho.팀일당), '대', `토마스 ${n2(ht.팀일당)} · 비욘드 ${n2(hb.팀일당)}`],
        ['0대 팀·일', n1(ho['0대']), '%', `토마스 ${n1(ht['0대'])}% · 비욘드 ${n1(hb['0대'])}%`],
        ['활동종료 기록 없는 날', n1(ho.종료없음), '%', `그 날 일당 ${n2(ho.종료없음일당)} · 기록 있는 날 ${n2(ho.종료있음일당)}`],
        ['추천 점포에서 시작', n1(ho.추천사용), '%', `토마스 ${n1(ht.추천사용)}% · 비욘드 ${n1(hb.추천사용)}%`],
        ['연간 에이전트', n0(hp.사람), '명', `10일 미만 ${n1(hp['10일미만'])}% · 60일 이상 ${n0(hp['60일이상'])}명 (토마스 ${n0(tp['60일이상'])}명)`],
        ['같은 점포, 상반기 → 10~12월', `<span style="font-size:22px">${n2(hss.상반기일당)} → ${n2(hss.하반기일당)}</span>`, '대', `${n0(hss.점포)}곳 · ${n1(hss.변화)}% (토마스 +${n1((H.same_store[0] || {}).변화)}%)`],
      ];
      const hk_kpis = `<div class="tiles">${hk_tiles.map(([k, v, u, s]) => `<div class="tile"><div class="k">${k}</div><div class="v">${v}<span class="u">${u}</span></div><div class="muted">${s}</div></div>`).join('')}</div>`;
      sH = `<section class="rv-sec"><h2><span class="no">후</span>후킷 뜯어보기</h2>
      <p class="rv-one">후킷의 저조는 자리가 아니라 <b>9월 재확대 때 넣은 사람</b>과 <b>채우지 못한 하루</b>에서 나왔습니다. 4~8월은 세 인력사가 같은 수준이었고(4월·7월은 후킷 1위), 8월 31일 주부터 후킷만 떨어졌습니다. 같은 구역에서 후킷 스스로 4월에 5.4대, 작년 운영이 2.0~3.0대를 냈습니다. 인천 남동·연수만은 자리와 사람이 함께 약해 자료로 가를 수 없습니다.</p>
      ${hk_kpis}
      <h3 style="margin-top:var(--cds-gap-lg)">① 언제 꺾였나</h3>
      <div class="grid2">
        <div class="card"><h3>월별 팀·일당, 판 날 기준 (대)</h3><div class="legend"><span><i style="background:${dash.colors[0]}"></i>토마스</span><span><i style="background:${dash.colors[1]}"></i>비욘드</span><span><i style="background:${dash.colors[3]}"></i>후킷</span></div><div class="chart" data-draw="line" data-source="x_hk_month" data-x="월" data-y="토마스,비욘드,후킷" data-fmt=".2f,.2f,.2f"></div><p class="muted">7~8월은 전사 12~13팀으로 줄인 축소기였고 후킷은 토마스와 같거나 높았습니다. 9월 재확대(12→18팀)와 함께 떨어졌습니다. 판매가 있었던 팀·일만 센 값이라 빈 날은 들어 있지 않습니다.</p></div>
        <div class="card"><h3>주별 팀·일당 (대)</h3><div class="legend"><span><i style="background:${dash.colors[0]}"></i>토마스</span><span><i style="background:${dash.colors[1]}"></i>비욘드</span><span><i style="background:${dash.colors[3]}"></i>후킷</span></div><div class="chart" data-draw="line" data-source="x_hk_week" data-x="주" data-y="토마스,비욘드,후킷" data-fmt=".2f,.2f,.2f"></div><p class="muted">7/27주 후킷 5.8 → 8월 4.0~4.6 → 8/31주 2.7. 그 뒤로 토마스 아래에서 벗어나지 못했습니다. 11월 둘째·셋째 주는 3.7~3.9로 비욘드보다 높았지만 팀·일 수가 토마스의 60%였습니다.</p></div>
        <div class="card"><h3>9월 재확대 때 누가 들어왔나 (9월 활동자, 개인 일당)</h3>${tbl('x_hk_sep', ['인력사', '구분', '사람', '활동일', '개인일당'], ',,,,.2f', ['인력사', '구분', '사람', '활동일', '개인 일당'])}<p class="muted">후킷은 신규를 가장 많이(20명) 넣었고 그 신규가 가장 약했습니다(1.74). 7~8월에도 있던 경험자도 2.40으로 타사 경험자(3.0~3.5)보다 낮았습니다.</p></div>
        <div class="card"><h3>입사 월별 첫 10일 개인 일당 (대)</h3>${tbl('x_hk_cohort', ['입사월', '토마스', '토마스사람', '비욘드', '비욘드사람', '후킷', '후킷사람'], ',.2f,,.2f,,.2f,', ['입사 월', '토마스', '명', '비욘드', '명', '후킷', '명'])}<p class="muted">후킷은 4월 2.03 → 9월 1.44로 갈수록 약한 사람이 들어왔습니다. 토마스는 2.0~2.7을 유지했습니다. 섭외는 인력사 몫이지만 그 결과는 이렇게 숫자로 남습니다.</p></div>
      </div>
      <h3 style="margin-top:var(--cds-gap-lg)">② 영등포 1·2·3팀: 주력 판매자를 빼고 신입을 돌렸다</h3>
      <div class="grid2">
        <div class="card">${tbl('x_hk_team', ['팀', '월', '팀일', '팀일당', '주요인원'], ',,,.1f,', ['팀', '월', '팀·일', '팀·일당', '주요 인원'])}<p class="muted">7~8월 영등포 1·2팀은 월 100~120대씩 팔던 팀입니다(2팀은 고명수 혼자). 9월에 고명수가 3팀(구로)으로, 10월에 5·6팀(금천)으로 옮겨 갔고 1·2팀은 매달 3~4명이 며칠씩 돌아가며 맡았습니다. 영등포구 점포·일당이 8월 2.6에서 12월 1.6으로 내려간 이유입니다. 고명수 본인도 4월 12.0 → 8월 6.5 → 10월 4.6으로 팀·구역을 옮길 때마다 떨어졌습니다.</p></div>
        <div class="card"><h3>후킷 사람의 들고남 (월별)</h3>${tbl('x_hk_flow', ['월', '신규', '마지막활동'], ',,', ['월', '처음 활동', '마지막 활동'])}<p class="muted">10월에 67명이 마지막 활동을 했고 11월 신규는 9명뿐이라 11월은 35명이 운영했습니다. 4월 54명 중 12월 11일까지 남은 사람은 7명입니다.</p>${tbl('x_hk_people', ['인력사', '사람', '10일미만', '60일이상', '평균활동일', '60일이상일당', '활동중'], ',,.0f,,.1f,.2f,.0f', ['인력사', '사람', '10일 미만 %', '60일 이상', '평균 활동일', '60일 이상 일당', '활동중 %'])}</div>
      </div>
      <h3 style="margin-top:var(--cds-gap-lg)">③ 자리인가 사람인가</h3>
      <div class="grid2">
        <div class="card"><h3>후킷 구역의 과거와 지금 (점포·일당, 대)</h3>${tbl('x_hk_region', ['시군구', '후킷팀일', '후킷일당', '종료있음일당', '연간일당', '작년일당'], ',,.2f,.2f,.2f,.2f', ['시군구', '10~12월 후킷 팀·일', '후킷 일당', '종료 기록 있는 날', '2026 연간(후킷만 활동)', '2025'])}<p class="muted">영등포구는 올해 연간 ${n2(ydp('서울 영등포구').연간일당)}, 작년 ${n2(ydp('서울 영등포구').작년일당)}인데 10~12월 후킷은 ${n2(ydp('서울 영등포구').후킷일당)}. 4월엔 5.4대로 전사 최고였습니다. 금천구는 반대로 ${n2(ydp('서울 금천구').후킷일당)}로 올라갔습니다(박철우 팀). 인천 남동·연수는 연간 내내 1.1~1.5이고 작년 기록이 없어 자리 탓인지 사람 탓인지 가를 수 없습니다. 타 인력사와 겹치는 시작점포는 554곳 중 3곳뿐이라 "같은 점포를 다른 인력사가 했다면"은 직접 비교가 안 됩니다.</p></div>
        <div class="card"><h3>후킷 구역 월별: 점포·일을 어디에 썼나</h3>${tbl('x_hk_rmonth', ['월', '점포일', '서울 서남비중', '서울 서남일당', '경기비중', '경기일당', '인천비중', '인천일당', '전체일당'], ',,.0f,.2f,.0f,.2f,.0f,.2f,.2f', ['월', '점포·일', '서남 %', '서남 일당', '경기 %', '경기 일당', '인천 %', '인천 일당', '전체'])}<p class="muted">4월엔 92%가 서울 서남이었고 12월엔 38%입니다. 인천은 6월 이후 내내 ${n2(Math.min(...inc))}~${n2(Math.max(...inc))}인데 점포·일의 4분의 1을 썼습니다. 서울 서남 자체도 4월 ${n2(rm0['서울 서남일당'])}에서 5월 2.07로 떨어졌고, 그 달 4월 입사자 48명이 마지막 활동을 했습니다.</p></div>
        <div class="card"><h3>작년 같은 구역(서울 서남 4구) 월별</h3>${tbl('x_hk_ly', ['월', '전체점포일', '전체일당', '서남점포일', '서남일당'], ',,.2f,,.2f', ['2025', '전체 점포·일', '전체 일당', '서남 점포·일', '서남 일당'])}<p class="muted">작년도 9월에 1.29로 꺾였다가 11월 3.31·12월 2.83으로 올랐습니다. 올해 후킷 서남은 11월 2.15·12월 2.39. 기기·가격·운영이 달라 수준을 맞대진 못하지만 "가을에 죽는 자리"는 아닙니다.</p></div>
        <div class="card"><h3>같은 점포에서 상반기와 10~12월 비교</h3>${tbl('x_hk_same', ['인력사', '점포', '상반기일당', '하반기일당', '변화', '신규점포', '신규일당', '신규팀일비중'], ',,.2f,.2f,.1f,,.2f,.0f', ['인력사', '점포', '4~9월 점포·일당', '10~12월 팀·일당', '변화 %', '처음 간 점포', '그 일당', '팀·일 비중 %'])}<p class="muted">10~12월 시작점포 가운데 상반기 기록이 있는 곳만 비교. 같은 자리에서 토마스는 올랐고 후킷은 30% 떨어졌습니다.</p></div>
      </div>
      <h3 style="margin-top:var(--cds-gap-lg)">④ 하루를 채우지 못했다 (${H.ops_range} 활동 기록)</h3>
      <div class="grid2">
        <div class="card"><h3>인력사별 운영 지표</h3>${tbl('x_hk_ops', ['인력사', '팀일', '팀일당', '0대', '종료없음', '종료없음일당', '종료있음일당', '종료있음0대', '11시이후', '1점포만', '추천사용'], ',,.2f,.0f,.0f,.2f,.2f,.0f,.0f,.0f,.0f', ['인력사', '팀·일', '팀·일당', '0대 %', '종료 기록 없음 %', '그 날 일당', '기록 있는 날 일당', '그 0대 %', '11시 이후 시작 %', '한 점포만 %', '추천 시작 %'])}<p class="muted">후킷은 활동종료 기록이 없는 날이 ${n1(ho.종료없음)}%이고 그 날은 3분의 2가 0대, 일당 ${n2(ho.종료없음일당)}입니다. 토마스는 종료 기록 유무에 차이가 없습니다. 후킷의 "기록 없는 날"은 사실상 활동이 끊긴 날입니다. 종료 기록이 있는 날만 보면 후킷 ${n2(ho.종료있음일당)} 대 비욘드 ${n2(hb.종료있음일당)}로 같은 수준이라, 격차의 절반은 하루를 안 채운 날에서 나왔습니다.</p></div>
        <div class="card"><h3>월별</h3>${tbl('x_hk_opsm', ['월', '인력사', '팀일', '팀일당', '0대', '종료없음', '종료있음일당', '11시이후'], ',,,.2f,.0f,.0f,.2f,.0f', ['월', '인력사', '팀·일', '팀·일당', '0대 %', '종료 없음 %', '기록 있는 날 일당', '11시 이후 %'])}<p class="muted">후킷 11월은 종료 없음 45%, 11시 이후 시작 26%, 0대 60%로 최악이었습니다. 11시 이후 시작한 183 팀·일은 74%가 0대이고 대부분 종료 기록도 없습니다.</p></div>
        <div class="card"><h3>후킷 수퍼바이저별 (10~12월)</h3>${tbl('x_hk_sv', ['SV', '팀일', '팀일당', '0대', '종료없음', '종료있음일당', '11시이후', '개입', '개입후2시간', '권역'], ',,.2f,.0f,.0f,.2f,.0f,,.2f,', ['SV', '팀·일', '팀·일당', '0대 %', '종료 없음 %', '기록 있는 날 일당', '11시 이후 %', '10월 개입', '개입 후 2시간', '권역'])}<p class="muted">위 두 명(박철우·배정희)은 토마스 평균(${n2(ht.팀일당)})보다 높습니다. 아래 네 명(정영일·김건하·조민건·허준) 288 팀·일이 합계 218대. 후킷 안의 격차가 인력사 간 격차보다 큽니다.</p></div>
        <div class="card"><h3>16시 이후 판매 비중, 월별 (%)</h3>${tbl('x_hk_late', ['월', '토마스', '비욘드', '후킷'], ',.0f,.0f,.0f')}<p class="muted">후킷은 4월 14%에서 8월 5%, 9~11월 4~5%로 늦은 오후 판매가 사라졌습니다. 그런데 종료 기록이 있는 날은 후킷도 96%가 17시 이후 종료로 찍혀 있습니다. 늦은 오후에 자리에 없었거나 판매 입력을 몰아서 했거나인데 기록만으론 확정 못 합니다. 11월 오후 활동 시작 기록률 ${n1(hlog.오후시작)}%(토마스 ${n1(((H.lograte || [])[0] || {}).오후시작)}%)가 같은 방향입니다.</p></div>
        <div class="card"><h3>11월 활동 기록 제출률 (활동시작 팀·일 대비 %)</h3>${tbl('x_hk_log', ['인력사', '활동시작팀일', '점심', '오후시작', '종료', '이동'], ',,.0f,.0f,.0f,.0f', ['인력사', '활동시작 팀·일', '점심', '오후 시작', '종료', '이동'])}<p class="muted">11월에 점심·오후 시작 기록이 추가됐습니다. 후킷 팀·일의 60%에 오후 재개 흔적이 없습니다.</p></div>
        <div class="card"><h3>요일별 팀·일당 (대 · 0대 %)</h3>${tbl('x_hk_wd', ['요일', '토마스', '토마스0대', '비욘드', '비욘드0대', '후킷', '후킷0대'], ',.2f,.0f,.2f,.0f,.2f,.0f', ['요일', '토마스', '0대 %', '비욘드', '0대 %', '후킷', '0대 %'])}<p class="muted">후킷은 월요일이 가장 나쁩니다. 토마스는 주 후반으로 갈수록 올라갑니다.</p></div>
      </div>
      <h3 style="margin-top:var(--cds-gap-lg)">⑤ 점포 반복 · 추천 사용 · 수퍼바이저 개입</h3>
      <div class="grid2">
        <div class="card"><h3>0대 점포를 다시 갔나 (같은 인력사, 시작점포 기준)</h3>${tbl('x_hk_zero', ['인력사', '0대팀일', '0대재방문', '재방문일당', '또0대', '3대이상팀일', '3대재방문', '3대재방문일당'], ',,.0f,.2f,.0f,,.0f,.2f', ['인력사', '0대 팀·일', '다시 간 %', '그 날 일당', '또 0대 %', '3대+ 팀·일', '다시 간 %', '그 날 일당'])}<p class="muted">후킷은 0대 점포 재방문의 ${n1(hz.또0대)}%가 또 0대. 잘 팔린 점포 재방문율은 토마스보다 낮습니다. 안 된 곳은 다시 가고 된 곳은 덜 갔습니다.</p></div>
        <div class="card"><h3>추천 점포에서 시작한 비율, 월별 (% · 추천 일당 / 그 외 일당)</h3>${tbl('x_hk_rec', ['월', '토마스', '토마스추천', '토마스그외', '비욘드', '비욘드추천', '비욘드그외', '후킷', '후킷추천', '후킷그외'], ',.0f,.2f,.2f,.0f,.2f,.2f,.0f,.2f,.2f', ['월', '토마스 %', '추천', '그 외', '비욘드 %', '추천', '그 외', '후킷 %', '추천', '그 외'])}<p class="muted">후킷도 추천 점포에서는 2.1~3.6, 그 외는 1.0~1.9로 효과가 같습니다. 사용률만 토마스 수준이었으면 11월 팀·일당 1.35 → 약 1.6.</p></div>
        <div class="card"><h3>10월 수퍼바이저 개입 기록 (${n0(H.sv_after['2026-10'])}건)</h3>${tbl('x_hk_svoct', ['인력사', '개입기록', '개입팀일비율', '효과판정', '오후개입', '개입후2시간', '개입있는날', '개입없는날'], ',,.0f,.0f,,.2f,.2f,.2f', ['인력사', '기록', '개입한 팀·일 %', '효과 판정 %', '오후 개입', '개입 후 2시간', '개입 있는 날', '없는 날'])}<p class="muted">후킷 SV는 팀·일의 ${n1(hsv.개입팀일비율)}%에 개입했고 오후 개입도 가장 많았지만 개입 후 2시간 ${n2(hsv.개입후2시간)}대로 가장 낮습니다. 그래도 SV가 간 날이 안 간 날보다 0.5대 낫습니다. 11월 개입 기록 전사 ${n0(H.sv_after['2026-11'])}건, 12월 ${n0(H.sv_after['2026-12'])}건으로 사실상 끊겼습니다.</p></div>
      </div>
      ${cols3(
        ['9월 재확대 때 후킷이 넣은 신규 20명의 일당이 1.74로 타사 신규(2.7)의 3분의 2였고, 입사 월이 늦을수록 더 약했습니다. 머릿수를 채웠지 사람을 고르지 않았습니다.',
         '월 100대 넘게 팔던 영등포 1·2팀에서 주력 판매자를 빼고 매달 3~4명을 돌렸습니다. 팀·구역 이동 사유는 기록에 없습니다.',
         '10~12월 팀·일의 36%가 활동종료 기록 없이 끝났고 그 날은 3분의 2가 0대였습니다. 11시 넘어 시작한 183 팀·일은 74%가 0대. 하루를 채우지 않은 날을 아무도 세지 않았습니다.',
         '추천 점포 사용 23~31%로 최저, 0대 점포 재방문의 62%가 또 0대. 점포 선택이 팀 습관에 맡겨졌습니다.',
         '점포·일의 4분의 1을 연간 1.1~1.5인 인천에 썼습니다. 인천이 자리 탓인지 사람 탓인지 가를 자료가 없습니다.',
         '10월에 67명이 나간 뒤 채우지 않아 11월은 배정 30팀 중 활동 기록이 없는 날이 17%였습니다.'],
        ['내년 후킷 구역(서울 서남·부천·안양·인천)을 맡는 인력사에는 "종료 기록 없는 팀·일은 정산 제외", "11시 이후 시작 사유 필수", "추천 점포 시작 비율 50% 이상"을 첫 달부터 적용합니다.',
         '서울 서남 4구는 작년과 올해 연간 2.1~2.9가 나온 자리입니다. 토마스·비욘드 수준의 팀이 들어가면 10~12월 후킷(0.9~1.8)의 1.5~2배를 기대할 근거가 있습니다. 인천 남동·연수는 두 달 시범 뒤 유지 여부를 정합니다.',
         '팀·구역 이동은 SV가 사유와 함께 기록하고, 월 50대 넘게 파는 사람의 팀·구역은 분기 안에 바꾸지 않습니다.',
         '신규 투입은 "첫 10일 개인 일당"을 인력사별로 매달 보고, 1.5 아래가 두 달이면 그 인력사의 증원을 멈춥니다.'],
        ['후킷 구역을 토마스·비욘드에 어떻게 나눌지(서남은 어느 쪽, 인천은 누가, 부천·안양은 묶을지).',
         '후킷 상위 SV 두 명(박철우·배정희)과 60일 이상 활동자 7명을 새 인력사가 이어받게 할 수 있는지.',
         '인천 남동·연수·미추홀을 내년에도 운영할지, 운영한다면 몇 팀으로 시작할지.'])}
      <p class="muted">수치 산출: scripts/build_hookit.py (review_hookit.json ${H.updated}). 전체 서술은 work/2027설계/02_후킷.md.</p>
      </section>`;
    }

    const regOf = k => (R.region_power || []).find(x => x.시군구 === k);
    const s4 = sec(4, '점포 선정', `검증 점포를 반복 방문하는 전략은 통했지만, 10월 이후 점포·일의 ${n1(lowDays / vtot * 100)}%를 성과 낮은 곳에 썼고, 반복은 "좋은 곳"이 아니라 "아는 곳" 반복이었습니다.`,
      `<div class="grid2">
        <div class="card"><h3>등급이 다음 분기를 맞혔다 (10월 전 등급 → 10월 이후 실제)</h3>${tbl('x_rv_valid', ['등급', '점포수', '점포일', '일당', '판매0비율'], ',,,.2f,.0f', ['10월 전 등급', '점포', '10월 이후 점포·일', '점포·일당', '0대 %'])}<p class="muted">A ${n2(vb('A').일당)} 대 신규 ${n2(vb('미방문(신규)').일당)}. 신규·보류·C·D에 ${n0(lowDays)} 점포·일(${n1(lowDays / vtot * 100)}%)을 썼습니다.</p></div>
        <div class="card"><h3>첫 방문 결과에 따라 다시 갔나</h3>${tbl('x_rv_revisit', ['첫방문결과', '점포수', '재방문비율', '재방문점포일', '재방문일당', '재방문0대비율'], ',,.0f,,.2f,.0f', ['첫 방문', '점포', '다시 간 %', '재방문 점포·일', '재방문 일당', '또 0대 %'])}<p class="muted">첫날 0대였던 점포 ${n0(rb('0대').재방문점포)}곳을 다시 가서 ${n0(rb('0대').재방문점포일)} 점포·일을 썼고 ${n1(rb('0대').재방문0대비율)}%가 또 0대였습니다. 반대로 첫날 3대 이상이었는데 한 번도 다시 안 간 점포가 ${n0(S.놓친유망)}곳입니다.</p></div>
        <div class="card"><h3>신규 점포의 첫날 성과: 봄과 가을이 다르다</h3>${tbl('x_rv_newstore', ['월', '신규점포', '첫날일당', '첫날3대이상비율'], ',,.2f,.0f', ['첫 방문 달', '신규 점포', '첫날 점포·일당', '첫날 3대 이상 %'])}<p class="muted">4~7월 신규는 첫날 평균 ${n2(avg(spring, '첫날일당'))}대, 9월 이후는 ${n2(avg(fall, '첫날일당'))}대. 발굴이 멈춘 게 아니라(10월 이후 방문의 20%가 처음 가는 점포) 질이 무너졌습니다. 가을 신규의 98%가 이미 수백 곳을 돌아본 시군구 안이었습니다.</p></div>
        <div class="card"><h3>직전 방문 뒤 며칠 만에 갔을 때 (점포·일당, 대)</h3><div class="chart" data-draw="hbar" data-source="x_rv_gap" data-label="간격" data-value="일당" data-fmt=".2f" data-sub="점포일" data-subunit=" 점포·일"></div><p class="muted">A 등급만 봐도 1~3일 안 재방문 4.3대, 15~30일 뒤 3.5대. 잘 팔린 뒤 바로 다시 가는 게 맞고, 자주 가도 손님이 마르지 않습니다.</p></div>
        <div class="card"><h3>동네 자체의 힘과 한 점포 의존도 (올해 판매 200대 이상 시군구)</h3>${tbl('x_rv_region', ['시군구', '판매', '비중', '점포수', '점포일당', '상위3비중'], ',,.1f,,.2f,.0f', ['시군구', '판매', '비중 %', '점포', '점포·일당', '상위 3점포 비중 %'])}<p class="muted">점포·일당은 동네 자체의 힘, 상위 3점포 비중은 몇 곳에 기대고 있는지입니다. 용산은 ${n2((regOf('용산구') || {}).점포일당)}대로 가장 높지만 점포 세 곳이 ${n0((regOf('용산구') || {}).상위3비중)}%를 차지해 그 점포가 막히면 동네가 꺼집니다. 영등포는 ${n2((regOf('영등포구') || {}).점포일당)}대에 상위 3점포 ${n0((regOf('영등포구') || {}).상위3비중)}%로 동네 전체가 고르게 좋습니다. 마포·성동·수원·중랑은 2.3~2.7로 어느 인력사가 가도 낮았습니다.</p></div>
      </div>`,
      ['점포 선택이 팀 습관에 맡겨져 있었습니다. 10~12월 팀별 "자기가 갔던 점포 재방문 비중"이 3%에서 52%까지 제각각입니다.',
       '추천 목록은 효과가 검증됐는데(추천 점포 시작한 날 2.57 대 1.52) 사용률이 40%였습니다. 현장에 내려가지 않았습니다.',
       '봄에 좋은 점포를 먼저 건진 뒤 같은 동네에서 남은 점포를 계속 열었습니다. 새 시군구 진입은 거의 없었습니다.',
       '0대 점포·일 6,800여 건의 사유(점포 거절, 자리 없음, 유동 없음, 날씨)가 기록에 없어 점포 탓인지 운영 탓인지 가를 수 없습니다.'],
      ['검증 점포 60~70%, 신규 발굴 최소 20%를 "의무"로 두되, 발굴은 답사·목록을 거친 것만 인정합니다.',
       '첫날 0대 점포는 사유 없이 재방문하지 않고, 첫날 3대 이상이면 3일 안에 다시 갑니다. 놓친 ${n0(S.놓친유망)}곳이 1분기 첫 목록입니다.',
       '발굴 지표(신규 수, 첫날 3대 이상 비율, 두 달 안 A·B 전환)를 팀·SV 지표에 넣고, 발굴 지역은 바닥난 동네가 아니라 새 시군구로 넓힙니다.',
       '점포일 제출에 "0대 사유" 선택 항목을 필수로 넣습니다.'],
      ['발굴을 전 팀 의무로 할지 전담 팀을 둘지(이건 1~3번이 정해진 뒤 정할 문제).',
       '하루 시작 점포를 SV가 전날 확정하는 구조로 바꿀지(추천 사용률과 아는 곳 반복을 함께 푸는 대신 SV 일이 늘어남).']);

    const O = R.ops, OS = O.summary; const cut = k => O.cutoff.find(x => x.구간 === k) || {}; const solo = k => O.solo.find(x => x.구분 === k) || {};
    const zeroHi = O.team_zero.slice(2).reduce((a, x) => a + x.팀수, 0), zeroAll = O.team_zero.reduce((a, x) => a + x.팀수, 0);
    dash.set('x_rv_start', O.start); dash.set('x_rv_move', O.move); dash.set('x_rv_stores', O.stores); dash.set('x_rv_hours', O.hours);
    dash.set('x_rv_hourmonth', R.hourly_month || []); dash.set('x_rv_region', R.region_power || []); dash.set('x_rv_first', O.first_sale); dash.set('x_rv_cut', O.cutoff); dash.set('x_rv_hourly', O.hourly.map(r => ({ 시: r.시 + '시', 판매: r.판매 }))); dash.set('x_rv_zero', O.team_zero); dash.set('x_rv_solo', O.solo); dash.set('x_rv_opsmonth', O.month);
    const s5 = sec(5, '하루 운영', `${OS.범위} 활동 기록 ${n0(OS.팀일)} 팀·일 기준. 보통의 하루는 10시 반쯤 한 점포에 자리 잡고 그 자리에서 끝났습니다(한 점포만 ${n1(OS.한점포비율)}%, 이동 ${n1(OS.이동비율)}%). 14시까지 0대였던 팀·일의 ${n1(cut('14시까지 0대').끝까지0대)}%는 그대로 0대로 끝났습니다.`,
      `<div class="tiles">
        <div class="tile"><div class="k">10시 30분 전 시작</div><div class="v">${n1(OS['1030전비율'])}<span class="u">%</span></div><div class="muted">활동 시작 기록이 있는 팀·일 중</div></div>
        <div class="tile"><div class="k">하루 한 점포만</div><div class="v">${n1(OS.한점포비율)}<span class="u">%</span></div><div class="muted">이동한 팀·일 ${n1(OS.이동비율)}%</div></div>
        <div class="tile"><div class="k">14시까지 0대인 팀·일</div><div class="v">${n1(cut('14시까지 0대').팀일비중)}<span class="u">%</span></div><div class="muted">그중 끝까지 0대 ${n1(cut('14시까지 0대').끝까지0대)}% · 하루 평균 ${n2(cut('14시까지 0대').하루결과)}대</div></div>
        <div class="tile"><div class="k">1인 근무 팀·일</div><div class="v">${n1(OS['1인비율'])}<span class="u">%</span></div><div class="muted">1인 ${n2(solo('1인').팀일당)}대 · 2인 ${n2(solo('2인').팀일당)}대 (사람당 ${n2(solo('1인').사람당)} 대 ${n2(solo('2인').사람당)})</div></div>
      </div>
      <div class="grid2">
        <div class="card"><h3>오전에 0대면 하루가 어떻게 끝났나</h3>${tbl('x_rv_cut', ['구간', '팀일', '팀일비중', '하루결과', '끝까지0대', '3대이상'], ',,.0f,.2f,.0f,.0f', ['기준', '팀·일', '비중 %', '하루 결과(대)', '끝까지 0대 %', '3대 이상 %'])}<p class="muted">12시까지 0대였던 팀·일이 ${n1(cut('12시까지 0대').팀일비중)}%인데 이 중 ${n1(cut('12시까지 0대')['3대이상'])}%는 오후에 3대 이상을 팔았으니 12시는 이릅니다. 14시까지 0대면 ${n1(cut('14시까지 0대').끝까지0대)}%가 그대로 끝나고 3대 이상은 ${n1(cut('14시까지 0대')['3대이상'])}%뿐입니다. "14시까지 0대면 이동"이 자료에 맞는 선입니다.</p></div>
        <div class="card"><h3>첫 판매가 나온 시각 (팀·일 비중 %)</h3><div class="chart" data-draw="hbar" data-source="x_rv_first" data-label="구간" data-value="비중" data-fmt=".1f" data-sub="팀일" data-subunit=" 팀·일"></div><p class="muted">판매가 있는 날은 대부분 11~12시대에 첫 판매가 납니다. 15시 이후에야 첫 판매가 난 날도 ${n0((O.first_sale.find(x => x.구간 === '15시 이후') || {}).팀일)} 팀·일 있습니다.</p></div>
        <div class="card"><h3>시간대별 판매 (대, ${OS.범위})</h3><div class="chart" data-draw="vbar" data-source="x_rv_hourly" data-x="시" data-y="판매"></div><p class="muted">11~12시와 15시에 몰리고 13~14시는 점심으로 꺼지며 17시 이후는 거의 없습니다. 실제 파는 시간은 하루 5시간 안팎입니다.</p></div>
        <div class="card"><h3>판매 시각 비중, 월별 (%)</h3>${tbl('x_rv_hourmonth', ['월', '10시', '11시', '12시', '13시', '14시', '15시', '16시', '17시', '12시전', '15시후'], ',.0f,.0f,.0f,.0f,.0f,.0f,.0f,.0f,.0f,.0f', ['월', '10시', '11시', '12시', '13시', '14시', '15시', '16시', '17시', '12시 전', '15시 후'])}<p class="muted">아홉 달 내내 모양이 같습니다. 12시가 정점, 11~12시 40%, 15~16시 30%, 13~14시 20%. 계절·팀 수가 바뀌어도 안 바뀌니 손님 쪽 리듬입니다. 10시대만 ${n1(((R.hourly_month || [])[0] || {})['10시'])}%에서 ${n1(((R.hourly_month || []).slice(-2)[0] || {})['10시'])}%로 줄었는데, 손님이 사라진 게 아니라 팀이 그 시간에 자리에 없었던 것입니다. 8월만 15시 이후가 24%로 예외입니다.</p></div>
        <div class="card"><h3>시작 시각별 팀·일당 (대)</h3><div class="chart" data-draw="hbar" data-source="x_rv_start" data-label="구간" data-value="팀일당" data-fmt=".2f" data-sub="미판매율" data-subfmt=".0f" data-subunit="% 미판매"></div><p class="muted">일찍 시작할수록 좋습니다. 10시 전 시작 ${n2((O.start[0] || {}).팀일당)}대, 11시 넘어 시작 ${n2((O.start[3] || {}).팀일당)}대. 11시 뒤 시작이 ${n0((O.start[3] || {}).팀일 + (O.start[4] || {}).팀일)} 팀·일입니다.</p></div>
        <div class="card"><h3>이동 횟수 · 방문 점포 수별 (대)</h3>${tbl('x_rv_move', ['구간', '팀일', '팀일당', '미판매율'], ',,.2f,.0f', ['이동', '팀·일', '팀·일당', '미판매 %'])}<div style="height:8px"></div>${tbl('x_rv_stores', ['구간', '팀일', '팀일당', '미판매율'], ',,.2f,.0f', ['방문 점포', '팀·일', '팀·일당', '미판매 %'])}<p class="muted">한 번이라도 움직인 날이 ${n2((O.move[1] || {}).팀일당)}대, 안 움직인 날이 ${n2((O.move[0] || {}).팀일당)}대. 안 되는 자리에서 버틴 날이 기본값이었습니다. 다만 "되는 날이라 움직였다"는 반대 방향도 섞여 있습니다.</p></div>
        <div class="card"><h3>팀별 빈 날 비율 분포 (10일 이상 활동한 팀)</h3>${tbl('x_rv_zero', ['구간', '팀수', '팀일', '팀일당'], ',,,.2f', ['빈 날 비율', '팀', '팀·일', '팀·일당'])}<p class="muted">${zeroAll}팀 중 ${zeroHi}팀은 나간 날의 40% 넘게 0대였습니다. 빈 날이 20% 미만인 팀은 ${n2((O.team_zero[0] || {}).팀일당)}대, 60% 넘는 팀은 ${n2((O.team_zero[3] || {}).팀일당)}대입니다. 평균이 아니라 이 분포가 하루 운영의 실제 모습입니다.</p></div>
        <div class="card"><h3>1인 · 2인 근무</h3>${tbl('x_rv_solo', ['구분', '팀일', '팀일당', '미판매율', '사람당'], ',,.2f,.0f,.2f', ['구분', '팀·일', '팀·일당', '미판매 %', '사람당'])}<p class="muted">10월 이후 팀·일의 ${n1(OS['1인비율'])}%가 1인이었습니다. 둘이 서면 ${n2(solo('2인').팀일당)}대, 혼자면 ${n2(solo('1인').팀일당)}대라 사람당으로는 혼자가 훨씬 높습니다. 다만 빈 날은 1인이 더 많습니다.</p></div>
        <div class="card"><h3>활동 시간별 · 월별</h3>${tbl('x_rv_hours', ['구간', '팀일', '팀일당', '미판매율'], ',,.2f,.0f', ['활동 시간', '팀·일', '팀·일당', '미판매 %'])}<div style="height:8px"></div>${tbl('x_rv_opsmonth', ['월', '팀일', '팀일당', '미판매율'], ',,.2f,.0f', ['월', '팀·일', '팀·일당', '미판매 %'])}<p class="muted">활동 종료 기록이 없는 팀·일이 ${n0(OS.활동종료없음)}개라 활동 시간은 기록이 있는 날만 본 값입니다. 10월은 활동 기록이 일부 팀만 있어 미판매율이 낮게 보입니다.</p></div>
      </div>`,
      ['10시 반쯤 한 점포에 서서 6~7시간을 보내는 게 기본 하루였습니다. 한 점포만 간 날이 84%, 움직인 날이 19%입니다.',
       '14시까지 0대인 날이 절반인데 그중 3분의 2는 그대로 0대로 끝났습니다. "안 되는 자리에서 버티는 하루"를 멈추게 하는 규칙이 없었습니다.',
       '11시 넘어 시작한 날이 440 팀·일이고 성과가 뚜렷이 낮습니다. 출근 시각을 보는 사람이 없었습니다.',
       '팀별 빈 날 비율이 0%대부터 60% 넘는 팀까지 벌어져 있습니다. 하루 운영이 팀 습관에 맡겨졌다는 뜻입니다.',
       '팀·일의 45%가 1인 근무였는데, 1인이 "되는 사람"인지 "짝이 안 와서"인지 구분할 자료가 없습니다.'],
      ['하루 규칙 세 가지를 인력사 운영 기준에 넣습니다: 10시 30분 전 활동 시작, 14시까지 0대면 이동, 하루 최소 2점포(이동 점포는 전날 정한 예비 점포).',
       '활동 기록(시작·이동·종료) 제출률을 인력사 월간 지표로 두고, 종료 기록이 없는 팀·일은 활동 시간 인정에서 뺍니다.',
       '빈 날 비율 40% 넘는 팀은 SV가 그 주에 점포·시작 시각부터 바로 잡고, 두 주 연속이면 팀 구성을 바꿉니다.',
       '1인 근무는 "혼자서도 되는 사람" 목록을 만들어 그 사람에게만 배정하고, 나머지는 짝을 유지합니다.',
       '17시 이후 판매가 거의 없으니 활동 시간을 늘리기보다 11~16시 안에서 점포를 바꾸는 쪽이 맞습니다.'],
      ['하루 규칙을 계약 기준으로 둘지 권고로 둘지, 어겼을 때 무엇이 따르는지.',
       '"14시까지 0대면 이동"의 이동 점포를 누가 정하는지(팀 재량 vs SV 전날 확정).',
       '1인 근무를 늘릴지 줄일지. 사람당 효율은 높지만 빈 날이 많습니다.']);

    const s6 = `<section class="rv-sec"><h2><span class="no">6</span>자료의 한계</h2>
      <div class="card"><ul style="margin:0;padding-left:18px;font-size:var(--cds-font-size-caption);line-height:1.6">
        <li>활동 기록(시작·이동·종료)은 10월부터만 있어 하루 운영과 빈 날 분석은 10~12월에 기댑니다. 1~9월은 "몇 대 팔았는지"만 있고 "어떻게 하루를 썼는지"가 없습니다.</li>
        <li>에이전트 활동일은 판매가 있던 날만 센 값이라 실제 근무일은 이보다 조금 깁니다. 방향은 바뀌지 않습니다.</li>
        <li>SV 개입 기록은 비어 있고, 시트 구조는 달마다 바뀌었습니다. 이탈 사유·0대 사유·점포 거절 기록은 어디에도 없습니다.</li>
        <li>팀·일당 고정 정산의 실제 비용(빈 날 포함)은 10월 이전 자료가 없어 올해 전체로는 계산할 수 없습니다.</li>
        <li>12월 자료는 월말에 더해 이 화면을 다시 돌립니다. 수치는 자료가 갱신되면 같이 바뀝니다.</li>
      </ul></div></section>`;

    const decide = `<section class="rv-sec"><h2><span class="no">7</span>내부 논의에서 정할 것</h2>
      <div class="rv-decide">
        <div class="card"><div class="q">1. 내년 목표를 몇 팀으로 받을 것인가</div><p>팀을 늘려 목표를 쫓는 방식은 올해 효율 하락과 이탈로 돌아왔습니다. 팀 수 상한을 먼저 정하고 목표를 협상할지.</p></div>
        <div class="card"><div class="q">2. 인력사 배분·계약 기준</div><p>빈 날 포함 팀·일당, 유지율, 신입 비율을 배분 기준으로 삼을지. 세 곳 체제를 유지할지.</p></div>
        <div class="card"><div class="q">3. 사람을 붙잡는 장치</div><p>섭외·급여는 인력사 몫이지만 유지 기간·이탈 사유를 요구할 수는 있습니다. 어디까지 요구할지.</p></div>
        <div class="card"><div class="q">4. 점포 운영 규칙</div><p>검증 점포 비중, 발굴 의무, 0대 재방문 금지, 시작 점포 확정 주체를 규칙으로 둘지.</p></div>
        <div class="card"><div class="q">5. 내년에 반드시 쌓을 자료</div><p>활동 기록 연초부터, 0대 사유, 이탈 사유, SV 개입 기록. 이게 없으면 내년 결산도 같은 한계를 갖습니다.</p></div>
        <div class="card"><div class="q">6. 여름 운영</div><p>7~8월을 축소할지, 야간·실내·행사로 바꿀지.</p></div>
      </div></section>`;

    const TABS = [['총평', lead + kpis], ['1 목표와 투입', s1], ['2 사람', s2], ['3 인력사·배분', s3], ['후킷 뜯어보기', sH], ['4 점포 선정', s4], ['5 하루 운영', s5], ['6 자료 한계', s6], ['7 정할 것', decide]];
    const cur = +(sessionStorage.getItem('rv-tab') || 0);
    $('rv-body').className = ''; $('rv-body').innerHTML = `<div class="rv-tabs" id="rv-tabs">${TABS.map((t, i) => `<button type="button" data-i="${i}"${i === cur ? ' class="on"' : ''}>${t[0]}</button>`).join('')}</div>` +
      TABS.map((t, i) => `<div class="rv-tab" id="rv-tab-${i}"${i === cur ? '' : ' hidden'}>${t[1]}</div>`).join('') +
      `<p class="muted rv-foot">수치 산출: scripts/build_review.py (review.json ${R.updated}) · plan_agent.json · agency.json · monthly_agency.json · store_grade_summary.json. 글은 docs/explore7.js 에서 고칩니다.</p>`;
    $('rv-tabs').addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return; const i = +b.dataset.i;
      $('rv-tabs').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
      TABS.forEach((t, j) => { $('rv-tab-' + j).hidden = j !== i; });
      sessionStorage.setItem('rv-tab', i); dash.render(); window.scrollTo(0, 0);
    });
    dash.render();
  }

  async function init() {
    build();
    try {
      const v = Date.now();
      const f = n => fetch('data/' + n + '.json?v=' + v).then(r => r.json());
      let ma;
      [R, P, G, AG, ma, H] = await Promise.all([f('review'), f('plan_agent'), f('store_grade_summary'), f('agency').then(j => j.rows), f('monthly_agency').then(j => j.rows), f('review_hookit').catch(() => null)]);
      dash.set('monthly_agency', ma);
    } catch (e) { console.error('결산 자료 없음', e); $('rv-body').textContent = '결산 자료(review.json)를 불러오지 못했습니다.'; return; }
    render();
    if (location.hash === '#review') showPanel();
  }
  init();
})();

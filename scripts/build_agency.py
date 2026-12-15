# -*- coding: utf-8 -*-
"""2026 결산 · 인력사별 뜯어보기(후킷·토마스·비욘드) → docs/data/review_agency.json
자료: ref/agent_days(팀·일 판매, 판 날), docs/data/team_day.json(10~12월 활동 기록), docs/data/rows_*.json(내부 판매행),
보고용 stores.json(2025~2026 점포일), ref/store_master.json(주소), ref/recommend_points.json, ref/ops_2026-*/sv.json·activity.json.
사용: py -3 scripts/build_agency.py   (액션에서는 build_review.py 다음에 실행)"""
import os, re, json, glob, collections, datetime, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DST = os.path.join(ROOT, "docs", "data"); REF = os.path.join(ROOT, "ref")
OFF_DIR = os.environ.get("PLOOM_OFFICIAL_DATA", r"C:\Users\VRID\ploom-official\docs\data")
AG = ["토마스컴퍼니", "비욘드", "후킷"]; SH = {"토마스컴퍼니": "토마스", "비욘드": "비욘드", "후킷": "후킷"}
def L(p): return json.load(open(p, encoding="utf-8"))
def official(name):
    p = os.path.join(OFF_DIR, name)
    if os.path.exists(p): return L(p)
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://ploom-mobile-booth.github.io/data/" + name, headers={"User-Agent": "ploom-report-refresh"}), timeout=60).read().decode("utf-8"))
def unpack(j):
    cols, dic = j["cols"], j["dict"]
    return [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
def r1(v): return round(v, 1)
def r2(v): return round(v, 2)
def pct(a, b): return r1(100 * a / b) if b else None
def avg(xs): return r2(sum(xs) / len(xs)) if xs else None
def region(a):
    p = (a or "").split()
    if len(p) < 2: return None, None
    sido = re.sub(r"(특별자치시|특별자치도|특별시|광역시)$", "", p[0])
    if sido in ("경기도", "강원도", "충청남도", "충청북도", "전라남도", "전라북도", "경상남도", "경상북도", "제주도"): sido = sido[:-1]
    if sido in ("서울시", "인천시", "부산시", "대구시", "대전시", "광주시", "울산시", "세종시"): sido = sido[:-1]
    sgg = p[1]
    if len(p) > 2 and p[1].endswith("시") and re.search(r"(구|군)$", p[2]): sgg = p[1] + " " + p[2]
    return sido, sgg
addr = L(os.path.join(REF, "store_master.json"))
def key(code): s, g = region(addr.get(code, "")); return f"{s} {g}" if s else None
def ppl(s): return [p.strip() for p in re.split(r"[·,/]|\s+", s or "") if len(p.strip()) >= 2]
def hm(t):
    try: h, m = str(t).split(":"); return int(h) + int(m) / 60
    except Exception: return None
out = {}

# ---- 판 날 팀·일 (agent_days)
ad = []
for f in sorted(glob.glob(os.path.join(REF, "agent_days", "2026-*.json"))):
    for r in L(f): ad.append({"일자": r[0], "인력사": r[1], "팀": r[2], "에이전트": r[3], "판매": r[4]})
ad.sort(key=lambda r: r["일자"])
mon = sorted(set(r["일자"][:7] for r in ad))
def mlabel(m): return str(int(m[5:])) + "월"
out["month"] = []
for m in mon:
    row = {"월": mlabel(m)}
    for a in AG:
        v = [r for r in ad if r["인력사"] == a and r["일자"][:7] == m]
        row[SH[a]] = avg([r["판매"] for r in v]); row[SH[a] + "팀일"] = len(v)
    out["month"].append(row)
def wk(d):
    dt = datetime.date.fromisoformat(d); return (dt - datetime.timedelta(days=dt.weekday())).isoformat()[5:].replace("-", "/")
out["week"] = []
for w in sorted(set(wk(r["일자"]) for r in ad), key=lambda s: tuple(map(int, s.split("/")))):
    row = {"주": w}
    for a in AG:
        v = [r for r in ad if r["인력사"] == a and wk(r["일자"]) == w]
        row[SH[a]] = avg([r["판매"] for r in v]); row[SH[a] + "팀일"] = len(v)
    out["week"].append(row)
# 개인 기록
per = collections.defaultdict(list)
for r in ad:
    for p in ppl(r["에이전트"]): per[(r["인력사"], p)].append(r)
def share(r): return r["판매"] / max(1, len(ppl(r["에이전트"])))
# 9월 재확대 구성
out["sep_mix"] = []
for a in AG:
    sep = [k for k in per if k[0] == a and any(x["일자"].startswith("2026-09") for x in per[k])]
    cat = collections.defaultdict(lambda: [0, 0, 0.0])
    for k in sep:
        v = per[k]; pre = [x for x in v if x["일자"] < "2026-09"]
        c = "9월 신규" if not pre else ("7~8월에도 활동" if any(x["일자"][:7] in ("2026-07", "2026-08") for x in pre) else "봄 활동 후 복귀")
        sv = [x for x in v if x["일자"].startswith("2026-09")]; cat[c][0] += 1; cat[c][1] += len(sv); cat[c][2] += sum(share(x) for x in sv)
    for c in ["7~8월에도 활동", "9월 신규", "봄 활동 후 복귀"]:
        n, d, s = cat[c]; out["sep_mix"].append({"인력사": SH[a], "구분": c, "사람": n, "활동일": d, "개인일당": r2(s / d) if d else None})
# 입사 월별 첫 10일 개인일당
first = {k: min(x["일자"] for x in v) for k, v in per.items()}
out["cohort"] = []
for m in mon:
    row = {"입사월": mlabel(m)}
    for a in AG:
        ks = [k for k in per if k[0] == a and first[k].startswith(m)]
        f10 = []
        for k in ks:
            v = sorted(per[k], key=lambda x: x["일자"])[:10]; f10.append(sum(share(x) for x in v) / len(v))
        row[SH[a]] = avg(f10); row[SH[a] + "사람"] = len(ks)
    if any(row[SH[a] + "사람"] for a in AG): out["cohort"].append(row)
# 인력사별 팀 월별 (팀일 많은 상위 6팀 + 후킷은 1·2·3팀 고정)
out["team"] = {}
for a in AG:
    cnt = collections.Counter(r["팀"] for r in ad if r["인력사"] == a)
    teams = [1, 2, 3] if a == "후킷" else [t for t, _ in cnt.most_common(6)]
    rows = []
    for t in sorted(teams):
        for m in mon:
            v = [r for r in ad if r["인력사"] == a and r["팀"] == t and r["일자"][:7] == m]
            if len(v) < 3: continue
            c = collections.Counter(p for r in v for p in ppl(r["에이전트"]))
            rows.append({"팀": f"{t}팀", "월": mlabel(m), "팀일": len(v), "팀일당": avg([r["판매"] for r in v]), "주요인원": " · ".join(p for p, _ in c.most_common(3))})
    out["team"][SH[a]] = rows
# 월별 상위 3명 집중도
out["top3"] = {}
for a in AG:
    rows = []
    for m in mon:
        c = collections.Counter()
        for r in ad:
            if r["인력사"] == a and r["일자"][:7] == m:
                for p in ppl(r["에이전트"]): c[p] += share(r)
        t = sum(c.values())
        if t < 30: continue
        top = c.most_common(3)
        rows.append({"월": mlabel(m), "판매": round(t), "인원": len(c), "상위3비중": pct(sum(v for _, v in top), t), "상위3": " · ".join(f"{p} {v:.0f}" for p, v in top)})
    out["top3"][SH[a]] = rows
# 사람 구조
pa = L(os.path.join(DST, "plan_agent.json")); agents = pa["agents"] if isinstance(pa, dict) else pa
out["people"] = []
for a in AG:
    v = [x for x in agents if x["인력사"] == a]; n = len(v); d = [x["활동일수"] for x in v]
    long = [x for x in v if x["활동일수"] >= 60]
    out["people"].append({"인력사": SH[a], "사람": n, "10일미만": pct(sum(1 for x in d if x < 10), n), "60일이상": sum(1 for x in d if x >= 60), "평균활동일": r1(sum(d) / n),
                          "60일이상일당": r2(sum(x["판매"] for x in long) / max(1, sum(x["활동일수"] for x in long))), "활동중": pct(sum(1 for x in v if x.get("상태") == "활동중"), n)})
out["flow"] = {}
for a in AG:
    v = [x for x in agents if x["인력사"] == a]
    c1 = collections.Counter(x["첫날"][:7] for x in v); c2 = collections.Counter(x["마지막날"][:7] for x in v)
    out["flow"][SH[a]] = [{"월": mlabel(m), "신규": c1[m], "마지막활동": c2[m]} for m in sorted(set(c1) | set(c2))]
out["long"] = {}
for a in AG:
    v = sorted([x for x in agents if x["인력사"] == a and x["활동일수"] >= 60], key=lambda x: -x["판매"])
    out["long"][SH[a]] = [{"에이전트": x["에이전트"], "첫날": x["첫날"], "마지막날": x["마지막날"], "활동일수": x["활동일수"], "판매": x["판매"], "일당": x["일당"], "상태": x.get("상태")} for x in v]

# ---- 10~12월 활동 기록 (team_day)
td = [r for r in unpack(L(os.path.join(DST, "team_day.json"))) if r["일자"]]
for r in td: r["k"] = key(r["시작점포코드"]); r["mo"] = r["일자"][:7]; r["st"] = hm(r["활동시작"])
rec = {x["k"] for x in L(os.path.join(REF, "recommend_points.json")) if isinstance(x, dict) and x.get("k")}
out["ops"] = []
for a in AG:
    v = [r for r in td if r["인력사"] == a]; n = len(v); ne = [r for r in v if not r["활동종료"]]; we = [r for r in v if r["활동종료"]]
    out["ops"].append({"인력사": SH[a], "팀일": n, "팀일당": avg([r["판매"] for r in v]), "0대": pct(sum(1 for r in v if not r["판매"]), n),
                       "종료없음": pct(len(ne), n), "종료없음일당": avg([r["판매"] for r in ne]), "종료있음일당": avg([r["판매"] for r in we]), "종료있음0대": pct(sum(1 for r in we if not r["판매"]), len(we)),
                       "11시이후": pct(sum(1 for r in v if r["st"] and r["st"] >= 11), n), "1점포만": pct(sum(1 for r in v if (r["방문점포"] or 0) <= 1), n), "이동": avg([r["이동"] or 0 for r in v]),
                       "추천사용": pct(sum(1 for r in v if r["시작점포코드"] in rec), n)})
out["ops_range"] = td[0]["일자"][:7] + "~" + td[-1]["일자"][:7]
out["ops_month"] = []
for m in sorted(set(r["mo"] for r in td)):
    for a in AG:
        v = [r for r in td if r["인력사"] == a and r["mo"] == m]; n = len(v)
        if not n: continue
        we = [r for r in v if r["활동종료"]]
        out["ops_month"].append({"월": mlabel(m), "인력사": SH[a], "팀일": n, "팀일당": avg([r["판매"] for r in v]), "0대": pct(sum(1 for r in v if not r["판매"]), n), "종료없음": pct(n - len(we), n), "종료있음일당": avg([r["판매"] for r in we]), "11시이후": pct(sum(1 for r in v if r["st"] and r["st"] >= 11), n)})
# SV별 (인력사별)
sv10 = []
for f in sorted(glob.glob(os.path.join(REF, "ops_2026-*", "sv.json"))):
    sv10 += L(f)["rows"]
out["sv"] = {}
for a in AG:
    svg = collections.defaultdict(list)
    for r in td:
        if r["인력사"] == a: svg[r["SV"]].append(r)
    rows = []
    for s, v in sorted(svg.items(), key=lambda x: -(sum(r["판매"] for r in x[1]) / len(x[1]))):
        if len(v) < 20: continue
        we = [r for r in v if r["활동종료"]]; c = collections.Counter(r["k"] for r in v if r["k"])
        iv = [r for r in sv10 if r[1] == a and r[3] == s]
        rows.append({"SV": s, "팀일": len(v), "팀일당": avg([r["판매"] for r in v]), "0대": pct(sum(1 for r in v if not r["판매"]), len(v)), "종료없음": pct(len(v) - len(we), len(v)), "종료있음일당": avg([r["판매"] for r in we]),
                     "11시이후": pct(sum(1 for r in v if r["st"] and r["st"] >= 11), len(v)), "개입": len(iv), "개입후2시간": avg([int(r[8]) for r in iv if str(r[8]).isdigit()]), "권역": " · ".join(k for k, _ in c.most_common(2))})
    out["sv"][SH[a]] = rows
# 지역: 후킷 10~12 시군구 vs 2026 연간 vs 2025
oj = official("stores.json"); od = [r for r in unpack(oj) if r["점포코드"]]
for r in od: r["k"] = key(r["점포코드"]); r["y"] = str(r["일자"])[:4]; r["mo"] = str(r["일자"])[:7]
def by_key(rows):
    d = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r["k"]: d[r["k"]][0] += 1; d[r["k"]][1] += r["판매"]
    return d
s25 = by_key([r for r in od if r["y"] == "2025"]); s26 = by_key([r for r in od if r["y"] == "2026"])
out["region"] = {}
for a in AG:
    rg = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in td:
        if r["인력사"] == a and r["k"]: rg[r["k"]][0] += 1; rg[r["k"]][1] += r["판매"]; rg[r["k"]][2] += 1 if r["활동종료"] else 0; rg[r["k"]][3] += r["판매"] if r["활동종료"] else 0
    rows = []
    for k, (n, s, ne, se) in sorted(rg.items(), key=lambda x: -x[1][0])[:12]:
        rows.append({"시군구": k, "팀일": n, "일당": r2(s / n), "종료있음일당": r2(se / ne) if ne else None,
                     "연간점포일": s26[k][0], "연간일당": r2(s26[k][1] / s26[k][0]) if s26[k][0] else None, "작년점포일": s25[k][0], "작년일당": r2(s25[k][1] / s25[k][0]) if s25[k][0] else None})
    out["region"][SH[a]] = rows
# 시군구 → 주 담당 인력사 (10~12월 팀일 최다)
own = {}
kc = collections.defaultdict(collections.Counter)
for r in td:
    if r["k"]: kc[r["k"]][r["인력사"]] += 1
for k, c in kc.items(): own[k] = c.most_common(1)[0][0]
# 권역 월별: 각 인력사가 주 담당인 시군구의 보고용 점포일을 시도(후킷은 서울 서남·경기·인천)로 묶어 월별
for r in od:
    r["own"] = own.get(r["k"]); s_ = (r["k"] or "").split(" ")[0]; r["g"] = ("서울 서남" if s_ == "서울" else s_) if r["own"] == "후킷" else s_
out["region_month"] = {}; out["ly_month"] = {}
for a in AG:
    rows_a = [r for r in od if r["own"] == a and r["y"] == "2026"]
    groups = [g for g, _ in collections.Counter(r["g"] for r in rows_a).most_common(3)]
    res = []
    for m in sorted(set(r["mo"] for r in rows_a)):
        v = [r for r in rows_a if r["mo"] == m]; t = len(v)
        if t < 30: continue
        row = {"월": mlabel(m), "점포일": t, "전체일당": r2(sum(r["판매"] for r in v) / t)}
        for g in groups:
            w = [r for r in v if r["g"] == g]; row[g + "비중"] = pct(len(w), t); row[g + "일당"] = r2(sum(r["판매"] for r in w) / len(w)) if w else None
        res.append(row)
    out["region_month"][SH[a]] = {"groups": groups, "rows": res}
    ly = []
    for m in sorted(set(r["mo"] for r in od if r["y"] == "2025")):
        v = [r for r in od if r["mo"] == m]; w = [r for r in v if r["own"] == a]
        ly.append({"월": mlabel(m), "전체점포일": len(v), "전체일당": r2(sum(r["판매"] for r in v) / len(v)), "구역점포일": len(w), "구역일당": r2(sum(r["판매"] for r in w) / len(w)) if w else None})
    out["ly_month"][SH[a]] = ly
# 같은 점포 상반기 비교
early = collections.defaultdict(lambda: [0, 0])
for r in od:
    if r["y"] == "2026" and r["mo"] < "2026-10": early[r["점포코드"]][0] += 1; early[r["점포코드"]][1] += r["판매"]
out["same_store"] = []
for a in AG:
    st = collections.defaultdict(lambda: [0, 0])
    for r in td:
        if r["인력사"] == a and r["시작점포코드"]: st[r["시작점포코드"]][0] += 1; st[r["시작점포코드"]][1] += r["판매"]
    b = [c for c in st if c in early]; nw = [c for c in st if c not in early]
    n0 = sum(early[c][0] for c in b); s0 = sum(early[c][1] for c in b); n1 = sum(st[c][0] for c in b); s1 = sum(st[c][1] for c in b)
    out["same_store"].append({"인력사": SH[a], "점포": len(b), "상반기일당": r2(s0 / n0) if n0 else None, "하반기일당": r2(s1 / n1) if n1 else None, "변화": pct(s1 / n1 - s0 / n0, s0 / n0) if n0 and n1 else None,
                              "신규점포": len(nw), "신규일당": r2(sum(st[c][1] for c in nw) / max(1, sum(st[c][0] for c in nw))), "신규팀일비중": pct(sum(st[c][0] for c in nw), sum(v[0] for v in st.values()))})
# 0대 재방문
out["zero_revisit"] = []
for a in AG:
    hist = collections.defaultdict(list)
    for r in td:
        if r["인력사"] == a and r["시작점포코드"]: hist[r["시작점포코드"]].append(r)
    zt = zr = gt = gr_ = 0; zs = []; gs = []
    for rs in hist.values():
        rs.sort(key=lambda r: r["일자"])
        for i, r in enumerate(rs):
            later = rs[i + 1:]
            if r["판매"] == 0:
                zt += 1
                if later: zr += 1; zs.append(later[0]["판매"])
            elif r["판매"] >= 3:
                gt += 1
                if later: gr_ += 1; gs.append(later[0]["판매"])
    out["zero_revisit"].append({"인력사": SH[a], "0대팀일": zt, "0대재방문": pct(zr, zt), "재방문일당": avg(zs), "또0대": pct(sum(1 for x in zs if x == 0), len(zs)), "3대이상팀일": gt, "3대재방문": pct(gr_, gt), "3대재방문일당": avg(gs)})
# 추천 사용률 월별
out["rec_month"] = []
for m in sorted(set(r["mo"] for r in td)):
    row = {"월": mlabel(m)}
    for a in AG:
        v = [r for r in td if r["인력사"] == a and r["mo"] == m]; ins = [r for r in v if r["시작점포코드"] in rec]; outs = [r for r in v if r["시작점포코드"] not in rec]
        row[SH[a]] = pct(len(ins), len(v)); row[SH[a] + "추천"] = avg([r["판매"] for r in ins]); row[SH[a] + "그외"] = avg([r["판매"] for r in outs])
    out["rec_month"].append(row)
# SV 개입 (10월)
out["sv_oct"] = []
oct_ = [r for r in sv10 if str(r[0]).startswith("2026-10")]
for a in AG:
    v = [r for r in oct_ if r[1] == a]; keys = {(r[0], int(re.sub(r"\D", "", str(r[2])) or 0)) for r in v}
    tdm = [r for r in td if r["인력사"] == a and r["mo"] == "2026-10"]
    got = [r for r in tdm if (r["일자"], r["팀"]) in keys]; non = [r for r in tdm if (r["일자"], r["팀"]) not in keys]
    out["sv_oct"].append({"인력사": SH[a], "개입기록": len(v), "개입팀일비율": pct(len(keys), len(tdm)), "효과판정": pct(sum(1 for r in v if r[10] == "효과"), len(v)), "오후개입": sum(1 for r in v if r[12] == "오후"),
                          "개입후2시간": avg([int(r[8]) for r in v if str(r[8]).isdigit()]), "개입있는날": avg([r["판매"] for r in got]), "개입없는날": avg([r["판매"] for r in non])})
out["sv_after"] = {m: sum(1 for r in sv10 if str(r[0]).startswith(m)) for m in ("2026-10", "2026-11", "2026-12")}
# 11월 기록률 (ops_2026-11 activity)
out["lograte"] = []
p = os.path.join(REF, "ops_2026-11", "activity.json")
if os.path.exists(p):
    d = L(p); h = d["header"]; act = [dict(zip(h, r)) for r in d["rows"]]
    def nd(s):
        m = re.match(r"(\d{4})\.\s*(\d+)\.\s*(\d+)", str(s)); return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else str(s)
    for r in act: r["d"] = nd(r["날짜"]); r["t"] = re.sub(r"\D", "", str(r["팀명"]))
    for a in AG:
        ks = {(r["d"], r["t"]) for r in act if r["인력사"] == a and r["기록구분"] == "활동시작"}
        def rate(kind): return pct(len({(r["d"], r["t"]) for r in act if r["인력사"] == a and r["기록구분"] == kind} & ks), len(ks))
        out["lograte"].append({"인력사": SH[a], "활동시작팀일": len(ks), "점심": rate("점심시작"), "오후시작": rate("오후활동시작"), "종료": rate("활동종료"), "이동": rate("점포이동")})
# 요일
out["weekday"] = []
for wd, nm in enumerate("월화수목금"):
    row = {"요일": nm}
    for a in AG:
        v = [r for r in td if r["인력사"] == a and datetime.date.fromisoformat(r["일자"]).weekday() == wd]
        row[SH[a]] = avg([r["판매"] for r in v]); row[SH[a] + "0대"] = pct(sum(1 for r in v if not r["판매"]), len(v))
    out["weekday"].append(row)
# 16시 이후 판매 비중 (내부 행)
srows = []
for f in ["rows_long.json"] + sorted(os.path.basename(x) for x in glob.glob(os.path.join(DST, "rows_20*.json"))):
    try: srows += unpack(L(os.path.join(DST, f)))
    except Exception: pass
out["late_share"] = []
for m in sorted(set(str(r["일자"])[:7] for r in srows if str(r["일자"]).startswith("2026"))):
    row = {"월": mlabel(m)}
    for a in AG:
        v = [r for r in srows if r.get("인력사") == a and str(r["일자"])[:7] == m and r.get("시") is not None]; t = sum(r.get("수량") or 1 for r in v)
        row[SH[a]] = pct(sum(r.get("수량") or 1 for r in v if r["시"] >= 16), t) if t >= 50 else None
    out["late_share"].append(row)

# ---- 대표 보고 기준 (docs/data/report_monthly.json): 월별 판매·구매, 배정 팀·일당
rp = L(os.path.join(DST, "report_monthly.json"))
out["month_report"] = []; yrp = collections.defaultdict(lambda: [0, 0, 0])
for r in rp["rows"]:
    row = {"월": r["월"], "활동일수": r["활동일수"], "출처": r["출처"]}
    for a in ["토마스", "비욘드", "후킷"]:
        td = r["활동일수"] * r["배정팀"][a]
        row[a + "판매"] = r["판매"][a]; row[a + "구매"] = r["구매"][a]; row[a + "배정팀"] = r["배정팀"][a]; row[a + "팀일"] = td; row[a] = r2(r["판매"][a] / td)
        yrp[a][0] += r["판매"][a]; yrp[a][1] += r["구매"][a]; yrp[a][2] += td
    out["month_report"].append(row)
out["year_report"] = [{"인력사": a, "판매": v[0], "구매": v[1], "배정팀일": v[2], "배정팀일당": r2(v[0] / v[2])} for a, v in yrp.items()]
# 보고 기준 vs 실판매(세일즈 제출·결제 기준) 월별 비교
# 실판매는 판매행(rows_*.json, 세일즈 제출)의 수량 합, 실 팀·일당은 판 날 팀·일(agent_days) 기준. 둘의 날짜 범위가 다르면(이번 달) 팀·일당은 비운다.
_real = collections.defaultdict(lambda: [0, 0, set(), set()])
for r in srows:
    k = (mlabel(str(r["일자"])[:7]), SH.get(r["인력사"], r["인력사"])); _real[k][0] += r.get("수량") or 1; _real[k][2].add(str(r["일자"])[:10])
_ad = collections.defaultdict(lambda: [0, 0, set()])
for r in ad: k = (mlabel(r["일자"][:7]), SH[r["인력사"]]); _ad[k][0] += r["판매"] or 0; _ad[k][1] += 1; _ad[k][2].add(r["일자"])
out["month_compare"] = []
for r in out["month_report"]:
    row = {"월": r["월"]}
    for a in ["토마스", "비욘드", "후킷"]:
        rs = _real.get((r["월"], a), [0])[0]; aq, ad_n, ad_days = _ad.get((r["월"], a), [0, 0, set()])
        full = ad_n and len(ad_days) >= len(_real.get((r["월"], a), [0, 0, set()])[2]) - 1
        row[a + "보고"] = r[a + "판매"]; row[a + "실판매"] = rs or None; row[a + "차이"] = (r[a + "판매"] - rs) if rs else None
        row[a + "보고팀일당"] = r[a]; row[a + "실팀일당"] = r2(aq / ad_n) if full else None
    out["month_compare"].append(row)
out["month_compare_long"] = [{"월": r["월"], "인력사": a + " " + k, "판매": r[a + k]} for r in out["month_compare"] for a in ["토마스", "비욘드", "후킷"] for k in ("보고", "실판매") if r[a + k]]
out["month_report_long"] = [{"월": r["월"], "인력사": a, "팀일당": r[a], "판매": r[a + "판매"]} for r in out["month_report"] for a in ["토마스", "비욘드", "후킷"]]

out["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
json.dump(out, open(os.path.join(DST, "review_agency.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("review_agency.json:", {k: (len(v) if isinstance(v, list) else "·") for k, v in out.items()})

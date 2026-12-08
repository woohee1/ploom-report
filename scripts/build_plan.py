# -*- coding: utf-8 -*-
"""내년 설계 자료: (1) 시군구 조합 — 규모를 줄일 때 어느 시군구를 고를지, (2) 에이전트 생애 곡선 — 몇 번째 활동일부터 제 몫을 하고 얼마나 오래 가는지.
결과: docs/data/plan_region.json, docs/data/plan_agent.json
자료:
  시군구  보고용 진행 완료 점포(ploom-official stores.json) + 점포 등급(store_grade.json) + 건 단위 판매(rows_*.json, 팀 수)
  에이전트 ref/agent_days/<달>.json 보관본(달별 에이전트·일 표). 보관본은
           - 폼즈 통합표(work/data/out/long_sales_enriched.csv)가 있으면 시트 집계 달 이전 달을 다시 만들고
           - 웹 앱 원자료(work/data/sales.json·activity.json)가 있으면 그 자료의 달을 다시 만든다 (클라우드도 여기 해당)
  에이전트 활동일은 "판매가 1건 이상 있었던 날"이다 (폼즈 자료에는 판매 0인 날의 에이전트가 없어서, 모든 달을 같은 기준으로 맞춤).
사용: py -3 scripts/build_plan.py"""
import os, re, json, glob, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DST = os.path.join(ROOT, "docs", "data")
REF = os.path.join(ROOT, "ref", "agent_days"); os.makedirs(REF, exist_ok=True)
WORK = os.path.join(ROOT, "work", "data")
OFFICIAL = os.environ.get("PLOOM_OFFICIAL_STORES", r"C:\Users\VRID\ploom-official\docs\data\stores.json")
YEAR = "2026"; SPLIT = "2026-10-01"

def jload(p): return json.load(open(p, encoding="utf-8"))
def jsave(name, obj, where=DST): json.dump(obj, open(os.path.join(where, name), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
def unpack(j):
    cols, dic = j["cols"], j["dict"]
    return [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
def r2(x): return None if x is None else round(x, 2)
def pct(a, b): return round(a / b * 100, 1) if b else None

# ======================= (1) 시군구 조합 =======================
import urllib.request
if os.path.exists(OFFICIAL): oj = jload(OFFICIAL)
else: oj = json.loads(urllib.request.urlopen(urllib.request.Request("https://ploom-mobile-booth.github.io/data/stores.json", headers={"User-Agent": "ploom-report-refresh"}), timeout=60).read().decode("utf-8"))
visits = [r for r in unpack(oj) if r["점포코드"] and str(r["일자"]).startswith(YEAR)]
grade = {r["점포코드"]: r for r in jload(os.path.join(DST, "store_grade.json"))["rows"]}
GR = ["A", "B", "C", "D", "보류·유망", "보류", "야간만"]
reg = {}
def R(key, sido, sgg):
    if key not in reg: reg[key] = {"시도": sido, "시군구": sgg, "점포": set(), **{g: 0 for g in GR}, "점포일": 0, "판매": 0, "최근점포일": 0, "최근판매": 0, "AB점포일": 0, "AB판매": 0, "야간점포일": 0, "야간판매": 0, "팀일": set(), "팀판매": 0, "운영일": set()}
    return reg[key]
for c, g in grade.items():
    if not g.get("시군구"): continue
    o = R(g["시도"] + " " + g["시군구"], g["시도"], g["시군구"]); o["점포"].add(c); o[g["등급"]] += 1
for v in visits:
    g = grade.get(v["점포코드"])
    if not g or not g.get("시군구"): continue
    o = R(g["시도"] + " " + g["시군구"], g["시도"], g["시군구"]); q = int(v["판매"] or 0)
    if v["시간대"] == "야간": o["야간점포일"] += 1; o["야간판매"] += q; continue
    o["점포일"] += 1; o["판매"] += q
    if str(v["일자"]) >= SPLIT: o["최근점포일"] += 1; o["최근판매"] += q
    if g["등급"] in ("A", "B"): o["AB점포일"] += 1; o["AB판매"] += q
# 팀 수: 건 단위 판매 자료의 (일자, 팀) — 시군구 열은 판매 건에 붙어 있음
idx = jload(os.path.join(DST, "rows_index.json"))
for fn in idx["files"]:
    for r in unpack(jload(os.path.join(DST, fn))):
        if r.get("팀") is None: continue
        g = grade.get(r.get("점포코드"))   # 점포코드 → 등급표의 시군구 (판매 건의 시군구는 경기가 '성남시'까지만 있음)
        sido, sgg = (g["시도"], g["시군구"]) if g and g.get("시군구") else (r.get("시도"), r.get("시군구"))
        if not sido or not sgg: continue
        o = R(sido + " " + sgg, sido, sgg)
        o["팀일"].add((r["일자"], r["팀"])); o["팀판매"] += int(r["수량"] or 0); o["운영일"].add(r["일자"])
region_rows = []
for k, o in reg.items():
    n = len(o["점포"]); ab = o["A"] + o["B"]; td = len(o["팀일"]); days = len(o["운영일"])
    region_rows.append({"시도": o["시도"], "시군구": o["시군구"], "점포수": n, **{g: o[g] for g in GR}, "AB": ab, "AB비율": pct(ab, n),
        "점포일": o["점포일"], "판매": o["판매"], "일당": r2(o["판매"] / o["점포일"]) if o["점포일"] else None,
        "최근점포일": o["최근점포일"], "최근일당": r2(o["최근판매"] / o["최근점포일"]) if o["최근점포일"] else None,
        "AB점포일": o["AB점포일"], "AB일당": r2(o["AB판매"] / o["AB점포일"]) if o["AB점포일"] else None,
        "야간점포일": o["야간점포일"], "야간일당": r2(o["야간판매"] / o["야간점포일"]) if o["야간점포일"] else None,
        "팀일": td, "팀일당": r2(o["팀판매"] / td) if td else None, "운영일수": days, "하루팀수": r2(td / days) if days else None})
region_rows.sort(key=lambda r: (-r["AB"], -(r["일당"] or 0)))
tot_ab = sum(r["AB"] for r in region_rows); tot_sales = sum(r["판매"] for r in region_rows)
jsave("plan_region.json", {"rows": region_rows, "기준": {"연도": YEAR, "검증시작": SPLIT, "시군구수": len(region_rows), "AB점포": tot_ab, "판매": tot_sales,
    "팀일": sum(r["팀일"] for r in region_rows), "메모": "점포·일당은 보고용 진행 완료 점포(판매 0 포함, 주간) 기준. 팀·일당은 판매 건의 시군구로 센 (일자, 팀) 기준이라 하루에 두 시군구를 돈 팀은 두 번 셉니다."}})
print("plan_region.json", len(region_rows), "시군구 · A·B", tot_ab)

# ======================= (2) 에이전트 생애 곡선 =======================
SHEET_MONTHS = idx.get("sheet_months", [])
def kdate(s):
    s = str(s).strip(); m = re.match(r"^(\d{4})\D+(\d{1,2})\D+(\d{1,2})", s)
    return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3))) if m else None
def names(s):
    """'52 · 편지혜' → ['편지혜'], '이승현,채재우' → 둘 다, '강나라 / 조민건' → 앞사람(뒤는 SV)"""
    if s is None: return []
    s = re.sub(r"^\s*\d+\s*·\s*", "", str(s)).split("/")[0]
    return [n.strip() for n in s.split(",") if n.strip() and n.strip().lower() != "nan"]
def agency_of(t, tmap):
    if t in tmap: return tmap[t]
    return "토마스컴퍼니" if t >= 911 else "비욘드" if t >= 901 else "비욘드" if t >= 69 else "토마스컴퍼니" if t >= 31 else "후킷"

def build_from_forms():
    """폼즈 통합표 → 달별 보관본 (시트 집계 달 이전만)"""
    src = os.path.join(WORK, "out", "long_sales_enriched.csv")
    if not os.path.exists(src): return
    import pandas as pd
    L = pd.read_csv(src, low_memory=False); L = L[L["일자"].notna() & L["팀"].notna()]
    if SHEET_MONTHS: L = L[L["일자"].str[:7] < min(SHEET_MONTHS)]
    tmap = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "ref", "ops_*", "team_map.json"))):
        for a in jload(f):
            try: tmap[int(a[3])] = a[0]
            except: pass
    acc = {}
    for _, r in L.iterrows():
        ns = names(r["에이전트"])
        if not ns: continue
        t = int(r["팀"]); key = (r["일자"], t); o = acc.setdefault(key, {"인력사": r["인력사"] if isinstance(r["인력사"], str) else agency_of(t, tmap), "에이전트": set(), "판매": 0})
        o["에이전트"].update(ns); o["판매"] += int(r["수량"] or 0)
    by_m = collections.defaultdict(list)
    for (d, t), o in acc.items(): by_m[d[:7]].append([d, o["인력사"], t, ",".join(sorted(o["에이전트"])), o["판매"]])
    for m, rows in by_m.items(): jsave(m + ".json", sorted(rows), REF); print("  보관본(폼즈)", m, len(rows), "팀·일")

def build_from_webapp(sp):
    """웹 앱 원자료(sales.json: 지난달은 ref/ops_<달>/, 이번 달은 work/data/) → 그 자료의 주된 달 보관본"""
    if not os.path.exists(sp): return
    s = jload(sp); h = s["header"]
    try: iD, iT, iQ = h.index("날짜"), h.index("팀 · 판매 에이전트"), h.index("판매수량")
    except ValueError: print("  sales.json 머리글 다름", h[:5]); return
    tmap = {}
    tp = os.path.join(os.path.dirname(sp), "team_map.json")
    if os.path.exists(tp):
        for a in jload(tp):
            try: tmap[int(a[3])] = a[0]
            except: pass
    acc = {}
    for r in s["rows"]:
        d = kdate(r[iD]); m = re.match(r"^\s*(\d+)\s*·\s*(.*)$", str(r[iT]))
        if not d or not m: continue
        t = int(m.group(1)); ns = names(m.group(2))
        if not ns: continue
        try: q = int(float(r[iQ] or 0))
        except: q = 0
        o = acc.setdefault((d, t), {"인력사": agency_of(t, tmap), "에이전트": set(), "판매": 0}); o["에이전트"].update(ns); o["판매"] += q
    by_m = collections.defaultdict(list)
    for (d, t), o in acc.items(): by_m[d[:7]].append([d, o["인력사"], t, ",".join(sorted(o["에이전트"])), o["판매"]])
    if not by_m: return
    main = max(by_m, key=lambda m: len(by_m[m]))   # 자료의 주된 달만 반영 (다른 달 몇 줄이 보관본을 덮지 않게)
    jsave(main + ".json", sorted(by_m[main]), REF); print("  보관본(웹 앱)", main, len(by_m[main]), "팀·일")

build_from_forms()
for sp in sorted(glob.glob(os.path.join(ROOT, "ref", "ops_*", "sales.json"))) + [os.path.join(WORK, "sales.json")]: build_from_webapp(sp)
days = []   # [일자, 인력사, 팀, 에이전트들, 판매]
for f in sorted(glob.glob(os.path.join(REF, "*.json"))): days += jload(f)
if not days: print("에이전트 자료 없음"); raise SystemExit
END = max(d[0] for d in days); END_DT = datetime.date.fromisoformat(END)
A = collections.defaultdict(list)   # 에이전트 → [(일자, 판매, 팀, 인력사, 짝수)]
for d, ag, t, ns, q in days:
    nl = ns.split(",")
    for n in nl: A[n].append((d, q, t, ag, len(nl)))
for n in A: A[n].sort()

BUCKETS = [(1, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 15), (16, 20), (21, 30), (31, 45), (46, 60), (61, 90), (91, 9999)]
def bname(lo, hi): return f"{lo}일" if lo == hi else (f"{lo}일+" if hi == 9999 else f"{lo}~{hi}일")
curve = {b: {"판매": 0, "일": 0, "판매0": 0, "사람": set()} for b in BUCKETS}
TEN = [(1, 3), (4, 7), (8, 15), (16, 30), (31, 60), (61, 9999)]
tenure = {b: {"사람": 0, "판매": 0, "일": 0} for b in TEN}
agents = []; monthly = collections.defaultdict(lambda: {"활동": set(), "신규": set(), "이탈": set(), "판매": 0, "일": 0, "신규판매": 0, "신규일": 0})
agency = collections.defaultdict(lambda: {"사람": 0, "일": 0, "판매": 0, "30일이상": 0, "이탈": 0, "첫10판매": 0, "첫10일": 0, "후판매": 0, "후일": 0, "짝일": 0})
churn_sig = {"이탈": 0, "하락이탈": 0, "마지막5": 0.0, "전체": 0.0}
for n, L in A.items():
    nd = len(L); tot = sum(q for _, q, *_ in L); first, last = L[0][0], L[-1][0]
    status = "활동중" if (END_DT - datetime.date.fromisoformat(last)).days <= 14 else "이탈"
    ag = collections.Counter(x[3] for x in L).most_common(1)[0][0]
    months = collections.defaultdict(lambda: [0, 0])
    for d, q, *_ in L: months[d[:7]][0] += q; months[d[:7]][1] += 1
    best = max(months.items(), key=lambda kv: kv[1][0] / kv[1][1])
    f10 = L[:10]; after = L[10:]
    pair_days = sum(1 for x in L if x[4] > 1)
    agents.append({"인력사": ag, "에이전트": n, "첫날": first, "마지막날": last, "활동일수": nd, "활동월수": len(months), "판매": tot, "일당": r2(tot / nd),
        "첫10일당": r2(sum(q for _, q, *_ in f10) / len(f10)), "이후일당": r2(sum(q for _, q, *_ in after) / len(after)) if after else None,
        "최고월": best[0][5:] + "월 " + str(round(best[1][0] / best[1][1], 1)), "팀수": len(set(x[2] for x in L)), "짝비율": pct(pair_days, nd), "상태": status})
    for i, (d, q, *_) in enumerate(L, 1):
        for b in BUCKETS:
            if b[0] <= i <= b[1]: c = curve[b]; c["판매"] += q; c["일"] += 1; c["판매0"] += (q == 0); c["사람"].add(n); break
    for b in TEN:
        if b[0] <= nd <= b[1]: t = tenure[b]; t["사람"] += 1; t["판매"] += tot; t["일"] += nd; break
    for d, q, *_ in L:
        m = monthly[d[:7]]; m["활동"].add(n); m["판매"] += q; m["일"] += 1
        if d[:7] == first[:7]: m["신규"].add(n); m["신규판매"] += q; m["신규일"] += 1
    monthly[first[:7]]["신규"].add(n)
    if status == "이탈": monthly[last[:7]]["이탈"].add(n)
    a = agency[ag]; a["사람"] += 1; a["일"] += nd; a["판매"] += tot; a["30일이상"] += nd >= 30; a["이탈"] += status == "이탈"; a["짝일"] += pair_days
    a["첫10판매"] += sum(q for _, q, *_ in f10); a["첫10일"] += len(f10); a["후판매"] += sum(q for _, q, *_ in after); a["후일"] += len(after)
    if status == "이탈" and nd >= 15:
        l5 = sum(q for _, q, *_ in L[-5:]) / 5; av = tot / nd
        churn_sig["이탈"] += 1; churn_sig["하락이탈"] += l5 < 0.6 * av; churn_sig["마지막5"] += l5; churn_sig["전체"] += av
tot_sales = sum(a["판매"] for a in agents); tot_people = len(agents)
curve_rows = [{"구간": bname(*b), "순서": i, "사람": len(c["사람"]), "일": c["일"], "일당": r2(c["판매"] / c["일"]) if c["일"] else None} for i, (b, c) in enumerate(curve.items()) if c["일"]]
tenure_rows = [{"구간": bname(*b), "사람": t["사람"], "사람비중": pct(t["사람"], tot_people), "판매": t["판매"], "판매비중": pct(t["판매"], tot_sales), "일당": r2(t["판매"] / t["일"]) if t["일"] else None} for b, t in tenure.items()]
monthly_rows = []
for m in sorted(monthly):
    o = monthly[m]; new_n = len(o["신규"] & o["활동"]); old_sales = o["판매"] - o["신규판매"]; old_days = o["일"] - o["신규일"]
    monthly_rows.append({"월": m, "활동": len(o["활동"]), "신규": new_n, "신규비중": pct(new_n, len(o["활동"])), "이탈": len(o["이탈"]) if m < END[:7] else None, "일당": r2(o["판매"] / o["일"]) if o["일"] else None,
        "신규일당": r2(o["신규판매"] / o["신규일"]) if o["신규일"] else None, "기존일당": r2(old_sales / old_days) if old_days else None})
agency_rows = [{"인력사": k, "사람": a["사람"], "평균활동일": r2(a["일"] / a["사람"]), "30일이상비율": pct(a["30일이상"], a["사람"]), "이탈률": pct(a["이탈"], a["사람"]), "일당": r2(a["판매"] / a["일"]),
    "첫10일당": r2(a["첫10판매"] / a["첫10일"]) if a["첫10일"] else None, "이후일당": r2(a["후판매"] / a["후일"]) if a["후일"] else None, "짝비율": pct(a["짝일"], a["일"])} for k, a in sorted(agency.items(), key=lambda kv: -kv[1]["판매"])]
active = [a for a in agents if a["상태"] == "활동중"]
kpi = {"사람": tot_people, "판매": tot_sales, "활동중": len(active), "이탈": tot_people - len(active), "중앙활동일": sorted(a["활동일수"] for a in agents)[tot_people // 2],
    "30일이상": sum(1 for a in agents if a["활동일수"] >= 30), "30일이상판매비중": pct(sum(a["판매"] for a in agents if a["활동일수"] >= 30), tot_sales),
    "첫3일당": r2(sum(curve[b]["판매"] for b in BUCKETS[:3]) / max(1, sum(curve[b]["일"] for b in BUCKETS[:3]))),
    "안정일당": r2(sum(curve[b]["판매"] for b in BUCKETS[7:]) / max(1, sum(curve[b]["일"] for b in BUCKETS[7:]))),
    "이탈표본": churn_sig["이탈"], "하락이탈비율": pct(churn_sig["하락이탈"], churn_sig["이탈"]), "이탈마지막5": r2(churn_sig["마지막5"] / churn_sig["이탈"]) if churn_sig["이탈"] else None, "이탈평균": r2(churn_sig["전체"] / churn_sig["이탈"]) if churn_sig["이탈"] else None,
    "시작": min(d[0] for d in days), "끝": END}
agents.sort(key=lambda a: -a["판매"])
jsave("plan_agent.json", {"kpi": kpi, "curve": curve_rows, "tenure": tenure_rows, "monthly": monthly_rows, "agency": agency_rows, "agents": agents,
    "메모": "활동일 = 판매가 1건 이상 있던 날(폼즈 자료에는 판매 0인 날의 에이전트가 없음). 일당은 그날 그 팀의 판매(짝으로 일한 날은 둘 다 팀 판매를 받음). 이탈 = 마지막 판매일이 자료 끝 14일 이전."})
print("plan_agent.json 에이전트", tot_people, "활동중", len(active), "기간", kpi["시작"], "~", END)
for r in curve_rows: print("  ", r)
for r in tenure_rows: print("  ", r)
for r in agency_rows: print("  ", r)
print("  이탈 신호", {k: kpi[k] for k in ("이탈표본", "하락이탈비율", "이탈마지막5", "이탈평균")})

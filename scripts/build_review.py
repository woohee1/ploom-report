# -*- coding: utf-8 -*-
"""2026 결산(내부 논의용) 수치 → docs/data/review.json
보고용 사이트 자료(daily·targets·stores)와 내부 자료(monthly·store_grade)에서 결산 화면에 쓰는 표를 만든다.
사용: py -3 scripts/build_review.py   (액션에서는 build_plan.py 다음에 실행)"""
import os, json, collections, datetime, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DST = os.path.join(ROOT, "docs", "data")
OFF_DIR = os.environ.get("PLOOM_OFFICIAL_DATA", r"C:\Users\VRID\ploom-official\docs\data")
YEAR = "2026"

def official(name):
    p = os.path.join(OFF_DIR, name)
    if os.path.exists(p): return json.load(open(p, encoding="utf-8"))
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://ploom-mobile-booth.github.io/data/" + name, headers={"User-Agent": "ploom-report-refresh"}), timeout=60).read().decode("utf-8"))
def local(name): return json.load(open(os.path.join(DST, name), encoding="utf-8"))
def unpack(j):
    cols, dic = j["cols"], j["dict"]
    return [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
def r2(v): return round(v, 2)

out = {}

# ---------- 1. 목표 대비 (보고용 daily + targets) ----------
daily = official("daily.json"); targets = official("targets.json"); ntargets = official("night_targets.json")
mm = collections.defaultdict(lambda: [0, 0, set()])
for r in daily:
    if not str(r["일자"]).startswith(YEAR): continue
    k = r["일자"][:7]; mm[k][0] += r["판매"] or 0; mm[k][1] += r["방문자"] or 0; mm[k][2].add(r["일자"])
tm = []
for k in sorted(mm):
    tgt = (targets.get(k) or 0) + (ntargets.get(k) or 0)
    tm.append({"월": k, "월명": str(int(k[5:])) + "월", "목표": tgt or None, "판매": mm[k][0], "방문자": mm[k][1], "운영일": len(mm[k][2]),
               "달성률": r2(mm[k][0] / tgt * 100) if tgt else None, "전환율": r2(mm[k][0] / mm[k][1] * 100) if mm[k][1] else None})
out["target_month"] = tm
done = [r for r in tm if r["목표"] and r["운영일"] >= 15]
out["target_total"] = {"목표": sum(r["목표"] for r in done), "판매": sum(r["판매"] for r in done), "달성률": r2(sum(r["판매"] for r in done) / sum(r["목표"] for r in done) * 100),
                       "달성한달": sum(1 for r in done if r["달성률"] >= 100), "달수": len(done), "범위": done[0]["월명"] + "~" + done[-1]["월명"]}
# 작년 전환율
ly = collections.defaultdict(lambda: [0, 0])
for r in daily:
    if str(r["일자"]).startswith("2025"): ly[r["일자"][:7]][0] += r["판매"] or 0; ly[r["일자"][:7]][1] += r["방문자"] or 0
out["conv_last_year"] = [{"월": k, "전환율": r2(v[0] / v[1] * 100)} for k, v in sorted(ly.items()) if v[1]]

# ---------- 2. 월별 투입 대비 (내부 monthly: 판매 시트 기준) ----------
mon = local("monthly.json")["rows"]
out["eff_month"] = [{"월": r["월"], "판매": r["판매"], "팀일": r["판매팀일"], "팀일당": r["팀일당"], "회원가입율": r.get("회원가입완료율"), "카카오율": r.get("카카오완료율"), "신규점포비중": r.get("신규점포비중")} for r in mon]
first, last = mon[0], mon[-2] if len(mon) > 1 else mon[-1]
peak = max(mon, key=lambda r: r["판매팀일"])
out["eff_summary"] = {"첫달": first["월"], "첫달팀일": first["판매팀일"], "첫달팀일당": first["팀일당"], "정점달": peak["월"], "정점팀일": peak["판매팀일"], "정점팀일당": peak["팀일당"], "정점판매": peak["판매"], "첫달판매": first["판매"],
                      "팀일증가율": r2((peak["판매팀일"] / first["판매팀일"] - 1) * 100), "판매증가율": r2((peak["판매"] / first["판매"] - 1) * 100)}

# ---------- 3. 점포: 신규 첫날 품질 · 첫 방문 결과별 재방문 · 재방문 간격 (보고용 stores) ----------
rows = [r for r in unpack(official("stores.json")) if r["점포코드"] and str(r["일자"]).startswith(YEAR) and r.get("시간대") != "야간"]
rows.sort(key=lambda r: str(r["일자"]))
first_v = {}; later = collections.defaultdict(list)
for r in rows:
    c = r["점포코드"]
    if c not in first_v: first_v[c] = r
    else: later[c].append(r)
fm = collections.defaultdict(lambda: [0, 0, 0])
for c, r in first_v.items():
    m = str(r["일자"])[:7]; fm[m][0] += 1; fm[m][1] += r["판매"]; fm[m][2] += r["판매"] >= 3
out["new_store_month"] = [{"월": str(int(m[5:])) + "월", "신규점포": v[0], "첫날일당": r2(v[1] / v[0]), "첫날3대이상비율": r2(v[2] / v[0] * 100)} for m, v in sorted(fm.items())]
def bucket(c, lo, hi):
    rs = [first_v[k] for k in first_v if lo <= first_v[k]["판매"] <= hi]; codes = {k for k in first_v if lo <= first_v[k]["판매"] <= hi}
    rev = [x for k in codes for x in later[k]]
    return {"첫방문결과": c, "점포수": len(codes), "재방문점포": sum(1 for k in codes if later[k]), "재방문비율": r2(sum(1 for k in codes if later[k]) / len(codes) * 100) if codes else None,
            "재방문점포일": len(rev), "재방문일당": r2(sum(x["판매"] for x in rev) / len(rev)) if rev else None, "재방문0대비율": r2(sum(1 for x in rev if x["판매"] == 0) / len(rev) * 100) if rev else None}
out["revisit_by_first"] = [bucket("3대 이상", 3, 10**9), bucket("1~2대", 1, 2), bucket("0대", 0, 0)]
last = {}; iv = collections.defaultdict(lambda: [0, 0])
LAB = [("1~3일", 3), ("4~7일", 7), ("8~14일", 14), ("15~30일", 30), ("31~60일", 60), ("61일 이상", 10**9)]
for r in rows:
    c = r["점포코드"]; d = datetime.date.fromisoformat(str(r["일자"])[:10])
    if c in last:
        gap = (d - last[c]).days; k = next(l for l, h in LAB if gap <= h); iv[k][0] += 1; iv[k][1] += r["판매"]
    last[c] = d
out["revisit_gap"] = [{"간격": l, "점포일": iv[l][0], "일당": r2(iv[l][1] / iv[l][0]) if iv[l][0] else None} for l, _ in LAB]
tot_days = len(rows); zero = sum(1 for r in rows if r["판매"] == 0)
out["store_summary"] = {"점포수": len(first_v), "점포일": tot_days, "판매": sum(r["판매"] for r in rows), "미판매율": r2(zero / tot_days * 100), "일당": r2(sum(r["판매"] for r in rows) / tot_days),
                        "한번방문점포": sum(1 for c in first_v if not later[c]), "한번방문0대": sum(1 for c in first_v if not later[c] and first_v[c]["판매"] == 0),
                        "놓친유망": sum(1 for c in first_v if not later[c] and first_v[c]["판매"] >= 3)}

# ---------- 4. 사람·인력사 (이미 있는 plan_agent·agency·monthly_agency를 화면에서 바로 씀) ----------
pa = local("plan_agent.json"); k = pa["kpi"]
t = pa["tenure"]; top = t[-1]
out["people_summary"] = {"사람": k["사람"], "이탈": k["이탈"], "이탈률": r2(k["이탈"] / k["사람"] * 100), "중앙활동일": k["중앙활동일"], "첫날일당": pa["curve"][0]["일당"], "안정일당": k["안정일당"],
                         "이탈평균일당": k["이탈평균"], "하락이탈비율": k["하락이탈비율"], "짧은사람": t[0]["사람"], "짧은사람비중": t[0]["사람비중"], "짧은판매비중": t[0]["판매비중"],
                         "긴사람": top["사람"], "긴사람비중": top["사람비중"], "긴판매비중": top["판매비중"], "긴구간": top["구간"]}
ag = local("agency.json")["rows"]
ma = local("monthly_agency.json")["rows"]
yr = collections.defaultdict(lambda: [0, 0])
for r in ma: yr[r["인력사"]][0] += r["팀일"]; yr[r["인력사"]][1] += r["판매"]
out["agency_year"] = [{"인력사": a, "팀일": v[0], "판매": v[1], "팀일당": r2(v[1] / v[0])} for a, v in yr.items()]
# 대표 보고 기준 연간 (docs/data/report_monthly.json)
_rp = json.load(open(os.path.join(DST, "report_monthly.json"), encoding="utf-8"))["rows"]
_y = collections.defaultdict(lambda: [0, 0, 0])
for r in _rp:
    for a in ["토마스", "비욘드", "후킷"]: _y[a][0] += r["판매"][a]; _y[a][1] += r["구매"][a]; _y[a][2] += r["활동일수"] * r["배정팀"][a]
out["agency_year_report"] = [{"인력사": a, "판매": v[0], "구매": v[1], "배정팀일": v[2], "배정팀일당": r2(v[0] / v[2])} for a, v in _y.items()]
out["report_range"] = _rp[0]["월"] + "~" + _rp[-1]["월"] + " (" + _rp[-1]["출처"] + ")"
best = max(r["팀일평균"] for r in ag); ttd = sum(r["활동팀일"] for r in ag); tsale = sum(r["판매"] for r in ag)
out["agency_counter"] = {"활동팀일": ttd, "판매": tsale, "최고팀일당": best, "최고수준판매": round(ttd * best), "증가율": r2((ttd * best / tsale - 1) * 100), "필요팀일": round(tsale / best), "절감팀일": ttd - round(tsale / best), "절감율": r2((1 - tsale / best / ttd) * 100)}

# ---------- 5. 하루 운영 (내부 team_day + 판매 시각 rows_* + 활동 기록의 파트너) ----------
import glob, re
td = [r for r in unpack(local("team_day.json")) if r["일자"]]
srows = []
for f in ["rows_long.json"] + sorted(os.path.basename(x) for x in glob.glob(os.path.join(DST, "rows_20*.json"))):
    try: srows += unpack(local(f))
    except Exception: pass
sale = collections.defaultdict(list)
for r in srows:
    if r.get("팀") is None or r.get("시") is None: continue
    sale[(str(r["일자"]), int(r["팀"]))].append((int(r["시"]), r.get("수량") or 1))
def stat_rows(keyf, name):
    g = collections.defaultdict(list)
    for r in td:
        k = keyf(r)
        if k is not None: g[k].append(r["판매"] or 0)
    return [{name: k, "팀일": len(v), "팀일당": r2(sum(v) / len(v)), "미판매율": r2(sum(1 for x in v if x == 0) / len(v) * 100)} for k, v in g.items()]
def hm(s):
    if not s: return None
    h, m = str(s).split(":")[:2]; return int(h) * 60 + int(m)
START = ["10시 전", "10:00~10:30", "10:30~11:00", "11:00~12:00", "12시 이후"]
def start_k(r):
    t = hm(r["활동시작"])
    if t is None: return None
    return START[0] if t < 600 else START[1] if t < 630 else START[2] if t < 660 else START[3] if t < 720 else START[4]
ops = {}
ops["start"] = sorted(stat_rows(start_k, "구간"), key=lambda x: START.index(x["구간"]))
MOVE = ["0회", "1회", "2회 이상"]
ops["move"] = sorted(stat_rows(lambda r: MOVE[0] if not r["이동"] else MOVE[1] if r["이동"] == 1 else MOVE[2], "구간"), key=lambda x: MOVE.index(x["구간"]))
STORES = ["1곳", "2곳", "3곳 이상"]
ops["stores"] = sorted(stat_rows(lambda r: None if not r["방문점포"] else STORES[0] if r["방문점포"] == 1 else STORES[1] if r["방문점포"] == 2 else STORES[2], "구간"), key=lambda x: STORES.index(x["구간"]))
HOURS = ["5시간 미만", "5~6시간", "6~7시간", "7시간 이상"]
ops["hours"] = sorted(stat_rows(lambda r: None if r["활동시간"] is None else HOURS[0] if r["활동시간"] < 5 else HOURS[1] if r["활동시간"] < 6 else HOURS[2] if r["활동시간"] < 7 else HOURS[3], "구간"), key=lambda x: HOURS.index(x["구간"]))
ops["month"] = sorted(stat_rows(lambda r: r["일자"][:7], "월"), key=lambda x: x["월"])
FIRST = ["11시 전", "11~12시대", "13~14시대", "15시 이후", "판매 없음"]
fc = collections.Counter(); cut = {12: collections.defaultdict(list), 14: collections.defaultdict(list)}; hour = collections.Counter()
for r in td:
    s = sorted(sale.get((r["일자"], int(r["팀"])), [])); tot = r["판매"] or 0
    fh = s[0][0] if s else None
    fc[FIRST[4] if fh is None else FIRST[0] if fh < 11 else FIRST[1] if fh < 13 else FIRST[2] if fh < 15 else FIRST[3]] += 1
    for c in (12, 14):
        b = sum(q for h, q in s if h < c); cut[c]["%d시까지 0대" % c if b == 0 else "%d시까지 1대 이상" % c].append(tot)
    for h, q in s: hour[h] += q
ops["first_sale"] = [{"구간": k, "팀일": fc[k], "비중": r2(fc[k] / len(td) * 100)} for k in FIRST]
ops["cutoff"] = [{"구간": k, "팀일": len(v), "팀일비중": r2(len(v) / len(td) * 100), "하루결과": r2(sum(v) / len(v)), "끝까지0대": r2(sum(1 for x in v if x == 0) / len(v) * 100), "3대이상": r2(sum(1 for x in v if x >= 3) / len(v) * 100)} for c in (12, 14) for k, v in sorted(cut[c].items())]
ops["hourly"] = [{"시": h, "판매": hour[h]} for h in range(9, 19)]
tm = collections.defaultdict(list)
for r in td: tm[(r["인력사"], r["팀"])].append(r["판매"] or 0)
ZB = ["20% 미만", "20~40%", "40~60%", "60% 이상"]; zd = collections.Counter(); zsale = collections.defaultdict(int); zdays = collections.defaultdict(int)
for k, v in tm.items():
    if len(v) < 10: continue
    z = sum(1 for x in v if x == 0) / len(v); b = ZB[0] if z < .2 else ZB[1] if z < .4 else ZB[2] if z < .6 else ZB[3]; zd[b] += 1; zsale[b] += sum(v); zdays[b] += len(v)
ops["team_zero"] = [{"구간": b, "팀수": zd[b], "팀일": zdays[b], "팀일당": r2(zsale[b] / zdays[b]) if zdays[b] else None} for b in ZB]
part = {}
for f in sorted(glob.glob(os.path.join(ROOT, "ref", "ops_*", "activity.json"))) + [os.path.join(ROOT, "work", "data", "activity.json")]:
    if not os.path.exists(f): continue
    j = json.load(open(f, encoding="utf-8")); h = j["header"]
    for a in j["rows"]:
        x = dict(zip(h, a + [""] * (len(h) - len(a))))
        if x.get("기록구분") != "활동시작": continue
        m = re.match(r"(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})", str(x["날짜"])); t = re.match(r"\s*(\d+)", str(x.get("팀명", "")))
        if m and t: part[(f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}", int(t.group(1)))] = bool(str(x.get("파트너", "")).strip())
pg = collections.defaultdict(list)
for r in td:
    k = (r["일자"], int(r["팀"]))
    if k in part: pg["2인" if part[k] else "1인"].append(r["판매"] or 0)
ops["solo"] = [{"구분": k, "팀일": len(v), "팀일당": r2(sum(v) / len(v)), "미판매율": r2(sum(1 for x in v if x == 0) / len(v) * 100), "사람당": r2(sum(v) / len(v) / (2 if k == "2인" else 1))} for k, v in sorted(pg.items())]
ops["summary"] = {"팀일": len(td), "범위": td[0]["일자"][:7] + "~" + td[-1]["일자"][:7], "활동종료없음": sum(1 for r in td if not r["활동종료"]), "팀일당": r2(sum(r["판매"] or 0 for r in td) / len(td)), "미판매율": r2(sum(1 for r in td if not r["판매"]) / len(td) * 100),
                  "한점포비율": r2(sum(1 for r in td if r["방문점포"] == 1) / max(1, sum(1 for r in td if r["방문점포"])) * 100), "이동비율": r2(sum(1 for r in td if r["이동"]) / len(td) * 100),
                  "1030전비율": r2(sum(1 for r in td if hm(r["활동시작"]) is not None and hm(r["활동시작"]) < 630) / max(1, sum(1 for r in td if r["활동시작"])) * 100),
                  "1인비율": r2(len(pg["1인"]) / max(1, len(pg["1인"]) + len(pg["2인"])) * 100)}
out["ops"] = ops

# ---------- 7. 시간대×월 비중 · 시군구 힘과 한 점포 의존 (내부 판매 행) ----------
day_rows = [r for r in srows if r.get("구분") != "야간" and str(r.get("일자", "")).startswith(YEAR)]
hm_ = collections.defaultdict(collections.Counter)
for r in day_rows:
    if r.get("시") is None: continue
    hm_[str(r["일자"])[:7]][int(r["시"])] += r.get("수량") or 1
HS = list(range(10, 18))
hourly_month = []
for m in sorted(hm_):
    c = hm_[m]; tot = sum(c.values())
    if tot < 100: continue
    row = {"월": str(int(m[5:])) + "월", "합계": tot}
    for h in HS: row[f"{h}시"] = r2(c[h] / tot * 100)
    row["12시전"] = r2(sum(v for h, v in c.items() if h < 12) / tot * 100); row["15시후"] = r2(sum(v for h, v in c.items() if h >= 15) / tot * 100)
    hourly_month.append(row)
out["hourly_month"] = hourly_month
rg = collections.defaultdict(lambda: {"판매": 0, "점포": set(), "점포일": set(), "점포판매": collections.Counter()})
for r in day_rows:
    s_ = r.get("시군구")
    if not s_: continue
    q = r.get("수량") or 1; d = rg[s_]; d["판매"] += q; d["점포"].add(r.get("점포코드")); d["점포일"].add((str(r["일자"]), r.get("점포코드"))); d["점포판매"][r.get("점포코드")] += q
rtot = sum(v["판매"] for v in rg.values())
out["region_power"] = [{"시군구": s_, "판매": v["판매"], "비중": r2(v["판매"] / rtot * 100), "점포수": len(v["점포"]), "점포일당": r2(v["판매"] / len(v["점포일"])),
                       "상위3비중": r2(sum(q for _, q in v["점포판매"].most_common(3)) / v["판매"] * 100)}
                      for s_, v in sorted(rg.items(), key=lambda x: -x[1]["판매"]) if v["판매"] >= 200]

out["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
json.dump(out, open(os.path.join(DST, "review.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("review.json:", {k: (len(v) if isinstance(v, list) else "·") for k, v in out.items()})
print("목표", out["target_total"], "| 점포", out["store_summary"], "| 인력사 어림", out["agency_counter"])

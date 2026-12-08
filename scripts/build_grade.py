# -*- coding: utf-8 -*-
"""점포 등급제: 보고용 리포트의 진행 완료 점포 자료(ploom-official docs/data/stores.json, 판매 0 방문 포함, 2026년)로 점포마다 등급을 매긴다.
주소는 프로젝트 폴더 stores.json(점포 마스터)에서 가져온다. 결과: docs/data/store_grade.json(점포별), store_grade_summary.json(요약·검증).
사용: py -3 scripts/build_grade.py"""
import os, re, json, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DST = os.path.join(ROOT, "docs", "data")
OFFICIAL = os.environ.get("PLOOM_OFFICIAL_STORES", r"C:\Users\VRID\ploom-official\docs\data\stores.json")
MASTER = os.environ.get("PLOOM_STORE_MASTER", r"C:\Users\VRID\Downloads\Ploom_v12_10_FAST_MISSING_SYNC\stores.json")
YEAR = "2026"; SPLIT = "2026-10-01"   # 검증: 10월 전 자료로 등급 → 10월 이후 성과

import urllib.request
if os.path.exists(OFFICIAL): j = json.load(open(OFFICIAL, encoding="utf-8"))
else: j = json.loads(urllib.request.urlopen(urllib.request.Request("https://ploom-mobile-booth.github.io/data/stores.json", headers={"User-Agent": "ploom-report-refresh"}), timeout=60).read().decode("utf-8"))
cols, dic = j["cols"], j["dict"]
rows = [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
rows = [r for r in rows if r["점포코드"] and str(r["일자"]).startswith(YEAR)]
addr = {}
REF_MASTER = os.path.join(ROOT, "ref", "store_master.json")   # 점포코드→주소 보관본 (클라우드용)
if os.path.exists(MASTER):
    for m in json.load(open(MASTER, encoding="utf-8")): addr[m["k"]] = m.get("a") or ""
    json.dump(addr, open(REF_MASTER, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
elif os.path.exists(REF_MASTER): addr = json.load(open(REF_MASTER, encoding="utf-8"))
else: print("점포 마스터 없음")
def region(a):
    p = a.split()
    if len(p) < 2: return None, None
    sido = re.sub(r"(특별자치시|특별자치도|특별시|광역시)$", "", p[0])
    if sido in ("경기도", "강원도", "충청남도", "충청북도", "전라남도", "전라북도", "경상남도", "경상북도", "제주도"): sido = sido[:-1]
    if sido in ("서울시", "인천시", "부산시", "대구시", "대전시", "광주시", "울산시", "세종시"): sido = sido[:-1]
    sgg = p[1]
    if len(p) > 2 and re.search(r"(시)$", p[1]) and re.search(r"(구|군)$", p[2]): sgg = p[1] + " " + p[2]
    return sido, sgg

def grade_of(n, avg, z):
    if n < 3: return "보류·유망" if (n and avg >= 2) else "보류"
    if n >= 5 and avg >= 2.5 and z <= 35: return "A"
    if avg >= 1.5: return "B"
    if avg >= 0.5: return "C"
    return "D"
ORDER = ["A", "B", "C", "D", "보류·유망", "보류"]

def stats(rs):
    n = len(rs); v = sum(r["판매"] for r in rs)
    return {"방문": n, "판매": v, "일당": round(v / n, 2) if n else None, "판매0비율": round(sum(1 for r in rs if r["판매"] == 0) / n * 100, 1) if n else None}

day = [r for r in rows if r["시간대"] != "야간"]; night = [r for r in rows if r["시간대"] == "야간"]
D = collections.defaultdict(list); N = collections.defaultdict(list)
for r in day: D[r["점포코드"]].append(r)
for r in night: N[r["점포코드"]].append(r)
out = []
for c, rs in D.items():
    rs.sort(key=lambda r: str(r["일자"])); s = stats(rs); f = rs[-1]
    months = collections.defaultdict(list)
    for r in rs: months[str(r["일자"])[:7]].append(r["판매"])
    mavg = {m: sum(v) / len(v) for m, v in months.items()}
    good_m = sum(1 for m, a in mavg.items() if a >= 1.5)
    sold = [str(r["일자"]) for r in rs if r["판매"] > 0]
    recent = [r for r in rs if str(r["일자"]) >= "2026-10-01"]
    g = grade_of(s["방문"], s["일당"] or 0, s["판매0비율"] or 0)
    sido, sgg = region(addr.get(c, ""))
    ns = stats(N.get(c, []))
    out.append({"점포코드": c, "점포명": f["점포명"], "브랜드": f["브랜드"], "구분": f["구분"], "시도": sido, "시군구": sgg, "등급": g, **s,
                "최대": max(r["판매"] for r in rs), "활동월수": len(months), "좋은월수": good_m, "첫방문": str(rs[0]["일자"]), "마지막방문": str(rs[-1]["일자"]), "마지막판매": sold[-1] if sold else None,
                "최근방문": len(recent), "최근일당": round(sum(r["판매"] for r in recent) / len(recent), 2) if recent else None,
                "야간방문": ns["방문"], "야간판매": ns["판매"], "야간일당": ns["일당"]})
# 야간만 간 점포
for c, rs in N.items():
    if c in D: continue
    f = rs[0]; ns = stats(rs); sido, sgg = region(addr.get(c, ""))
    out.append({"점포코드": c, "점포명": f["점포명"], "브랜드": f["브랜드"], "구분": f["구분"], "시도": sido, "시군구": sgg, "등급": "야간만", "방문": 0, "판매": 0, "일당": None, "판매0비율": None,
                "최대": 0, "활동월수": 0, "좋은월수": 0, "첫방문": None, "마지막방문": None, "마지막판매": None, "최근방문": 0, "최근일당": None, "야간방문": ns["방문"], "야간판매": ns["판매"], "야간일당": ns["일당"]})
out.sort(key=lambda o: (ORDER.index(o["등급"]) if o["등급"] in ORDER else 9, -(o["판매"]), -(o["야간판매"])))

tot_sales = sum(r["판매"] for r in day); tot_days = len(day)
grades = []
for g in ORDER:
    rs = [o for o in out if o["등급"] == g]
    v = sum(o["판매"] for o in rs); n = sum(o["방문"] for o in rs)
    grades.append({"등급": g, "점포수": len(rs), "점포비중": round(len(rs) / len([o for o in out if o["등급"] != "야간만"]) * 100, 1), "점포일": n, "점포일비중": round(n / tot_days * 100, 1), "판매": v, "판매비중": round(v / tot_sales * 100, 1),
                   "일당": round(v / n, 2) if n else None, "판매0비율": round(sum(1 for o in rs for _ in range(1)) and sum(o["판매0비율"] * o["방문"] / 100 for o in rs) / n * 100, 1) if n else None,
                   "최근일당": (lambda rr: round(sum(o["최근일당"] * o["최근방문"] for o in rr) / sum(o["최근방문"] for o in rr), 2) if rr else None)([o for o in rs if o["최근방문"]])})
# 검증: 10월 전 자료로 등급 → 10월 이후 점포일당
pre = collections.defaultdict(list); post = collections.defaultdict(list)
for r in day: (pre if str(r["일자"]) < SPLIT else post)[r["점포코드"]].append(r)
vg = collections.defaultdict(list)
for c, rs in post.items():
    p = pre.get(c, []); s = stats(p); g = grade_of(s["방문"], s["일당"] or 0, s["판매0비율"] or 0) if p else "미방문(신규)"
    vg[g].extend(rs)
valid = []
for g in ORDER + ["미방문(신규)"]:
    rs = vg.get(g, [])
    if not rs: continue
    s = stats(rs); valid.append({"등급": g, "점포수": len({r["점포코드"] for r in rs}), "점포일": s["방문"], "판매": s["판매"], "일당": s["일당"], "판매0비율": s["판매0비율"], "판매비중": round(s["판매"] / sum(r["판매"] for r in post.values() for r in r) * 100, 1) if False else None})
tp = sum(r["판매"] for rs in post.values() for r in rs)
for v in valid: v["판매비중"] = round(v["판매"] / tp * 100, 1)
# 지역별
reg = []
for (sido, sgg), rs in sorted(collections.defaultdict(list, {k: [o for o in out if (o["시도"], o["시군구"]) == k] for k in {(o["시도"], o["시군구"]) for o in out}}).items(), key=lambda kv: -len([o for o in kv[1] if o["등급"] in ("A", "B")])):
    if sido is None: continue
    cnt = collections.Counter(o["등급"] for o in rs)
    n = sum(o["방문"] for o in rs); v = sum(o["판매"] for o in rs)
    reg.append({"시도": sido, "시군구": sgg, "점포수": len(rs), "A": cnt["A"], "B": cnt["B"], "C": cnt["C"], "D": cnt["D"], "보류": cnt["보류"] + cnt["보류·유망"], "AB비율": round((cnt["A"] + cnt["B"]) / len(rs) * 100, 1), "점포일": n, "판매": v, "일당": round(v / n, 2) if n else None})
# 브랜드·구분별 등급 분포
def dist(keyf, label):
    res = []
    for k, rs in collections.defaultdict(list, {k: [o for o in out if keyf(o) == k] for k in {keyf(o) for o in out}}).items():
        if k is None: continue
        rs = [o for o in rs if o["등급"] != "야간만"]
        if not rs: continue
        cnt = collections.Counter(o["등급"] for o in rs); n = sum(o["방문"] for o in rs); v = sum(o["판매"] for o in rs)
        res.append({label: k, "점포수": len(rs), "A": cnt["A"], "B": cnt["B"], "C": cnt["C"], "D": cnt["D"], "AB비율": round((cnt["A"] + cnt["B"]) / len(rs) * 100, 1), "일당": round(v / n, 2) if n else None})
    return sorted(res, key=lambda o: -o["점포수"])
summary = {"기준": {"연도": YEAR, "검증분기점": SPLIT, "점포수": len(out), "점포일": tot_days, "판매": tot_sales, "규칙": "A: 방문 5일 이상·점포일당 2.5 이상·판매 0 비율 35% 이하 / B: 방문 3일 이상·1.5 이상 / C: 0.5~1.5 / D: 0.5 미만 / 보류: 방문 3일 미만(평균 2대 이상이면 유망)"},
           "등급": grades, "검증": valid, "지역": reg, "브랜드": dist(lambda o: o["브랜드"], "브랜드"), "구분": dist(lambda o: o["구분"], "구분"), "시도": dist(lambda o: o["시도"], "시도")}
json.dump({"rows": out}, open(os.path.join(DST, "store_grade.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(summary, open(os.path.join(DST, "store_grade_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("점포", len(out), "주소 없음", sum(1 for o in out if not o["시도"]))
for g in grades: print(g)
print("검증"); [print(" ", v) for v in valid]
print("지역 상위"); [print(" ", r) for r in reg[:8]]

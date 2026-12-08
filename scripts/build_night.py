# -*- coding: utf-8 -*-
"""야간 세일즈 전체 관리 파일(Ploom N월 야간 세일즈.xlsx, work/night/)의 '야간_전체판매'·'야간_활동이동로그' 탭을
공개 페이지용 docs/data/night_sales.json · night_log.json 으로 바꾼다. 사용: py -3 scripts/build_night.py"""
import os, re, glob, json, datetime
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "night"); DST = os.path.join(ROOT, "docs", "data")

def s(v):
    if v is None or (isinstance(v, float) and pd.isna(v)): return ""
    return str(v).strip()
def day(v):
    if v is None or (not isinstance(v, str) and pd.isna(v)): return None
    if isinstance(v, (datetime.datetime, datetime.date, pd.Timestamp)): return pd.Timestamp(v).strftime("%Y-%m-%d")
    m = re.match(r"(\d{4})\D+(\d{1,2})\D+(\d{1,2})", s(v)); return f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}" if m else None
def hm(v):
    if isinstance(v, (datetime.datetime, datetime.time, pd.Timestamp)): return f"{v.hour:02d}:{v.minute:02d}"
    if isinstance(v, (int, float)) and not pd.isna(v): t = float(v) % 1; h = int(t * 24); return f"{h:02d}:{int(round((t * 24 - h) * 60)) % 60:02d}"
    m = re.match(r"(\d{1,2}):(\d{2})", s(v)); return f"{int(m[1]):02d}:{m[2]}" if m else None
def yn(v, yes):
    t = s(v); return None if not t else (1 if yes in t and "미" + yes not in t and "미완료" not in t else 0)
def team_no(v):
    m = re.search(r"(\d+)", s(v)); return int(m[1]) if m else None

sales, log = [], []
for f in sorted(glob.glob(os.path.join(SRC, "*.xlsx"))):
    if os.path.basename(f).startswith("~$") or "Plan" in os.path.basename(f): continue
    L = pd.read_excel(f, "야간_활동이동로그")
    agency = {}   # (월, 팀) → 인력사
    for _, r in L.iterrows():
        d = day(r["날짜"]); t = team_no(r["팀명"])
        if not d or t is None: continue
        ag = s(r["인력사"]).replace(" 야간", "")
        agency.setdefault((d[:7], t), ag)
        log.append({"일자": d, "시각": hm(r["기록시간"]), "인력사": ag, "팀": t, "에이전트": s(r["판매 에이전트"]), "파트너": s(r["파트너"]) or None,
                    "기록구분": s(r["기록구분"]), "구분": s(r["점포구분"]) or None, "점포코드": s(r["현재점포 코드"]) or None, "브랜드": s(r["점포타입"]) or None,
                    "점포명": s(r["현재점포명"]) or None, "이동사유": s(r["이동사유"]) or None, "비고": s(r["비고"]) or None, "구간판매": int(r["구간 판매수량"]) if s(r["구간 판매수량"]) else 0})
    S = pd.read_excel(f, "야간_전체판매")
    for _, r in S.iterrows():
        d = day(r["날짜"])
        if not d: continue
        tm = s(r["팀 · 판매 에이전트"]); t = team_no(tm); ag = tm.split("·")[-1].strip() if "·" in tm else ""
        h = hm(r["판매시간"])
        sales.append({"일자": d, "시각": h, "시": int(h[:2]) if h else None, "인력사": agency.get((d[:7], t)), "팀": t, "에이전트": ag,
                      "구분": s(r["점포 구분"]) or None, "점포코드": s(r["점포 코드"]) or None, "브랜드": s(r["점포 타입"]) or None, "점포명": s(r["점포명"]) or None,
                      "경로": s(r["판매 경로"]) or None, "색상": s(r["디바이스 색상"]) or None, "수량": int(r["판매수량"]) if s(r["판매수량"]) else 0,
                      "회원가입": yn(r["회원가입 여부"], "완료"), "카카오": yn(r["카카오플러스친구 추가 완료 여부"], "완료"),
                      "기프트": int(r["스타벅스 기프트카드 제공 수량"]) if s(r["스타벅스 기프트카드 제공 수량"]) not in ("", "-") else 0,
                      "리필": yn(r["리필스틱 구매 여부"], "구매"), "성별": s(r["구매자 성별"]) or None, "연령대": s(r["구매자 연령대"]) or None,
                      "사용제품": s(r["구매자 사용 제품"]) or None, "리필종류": s(r["리필스틱 종류"]) or None, "패널": s(r["프런트패널"]) or None})
    print(os.path.basename(f), "판매", len(S), "로그", len(L))
sales.sort(key=lambda r: (r["일자"], r["시각"] or "")); log.sort(key=lambda r: (r["일자"], r["시각"] or ""))
os.makedirs(DST, exist_ok=True)
json.dump({"rows": sales}, open(os.path.join(DST, "night_sales.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"rows": log}, open(os.path.join(DST, "night_log.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
months = sorted({r["일자"][:7] for r in sales})
print("night_sales.json", len(sales), "건", sum(r["수량"] for r in sales), "대 /", "night_log.json", len(log), "건 /", months, "인력사 없음", sum(1 for r in sales if not r["인력사"]))

# ---- 주간·야간 같은 점포 비교 (보고용 리포트의 진행 완료 점포 자료 = ploom-official docs/data/stores.json, 판매 0 방문 포함) ----
OFFICIAL = os.environ.get("PLOOM_OFFICIAL_STORES", r"C:\Users\VRID\ploom-official\docs\data\stores.json")
NIGHT_START = "2026-11-16"   # 잠식 검사 기준: 야간 시작일 (전 10/1~, 후 11/16~)
def cmp_build():
    if not os.path.exists(OFFICIAL): print("stores.json 없음, 비교 생략"); return
    j = json.load(open(OFFICIAL, encoding="utf-8")); cols, dic = j["cols"], j["dict"]
    rows = [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
    rows = [r for r in rows if r["점포코드"] and str(r["일자"]) >= "2026-09-01"]
    night_all = [r for r in rows if r["시간대"] == "야간"]; day_all = [r for r in rows if r["시간대"] != "야간"]
    avg = lambda rs: round(sum(r["판매"] for r in rs) / len(rs), 2) if rs else None
    zero = lambda rs: round(sum(1 for r in rs if r["판매"] == 0) / len(rs) * 100, 1) if rs else None
    D = {}; [D.setdefault(r["점포코드"], []).append(r) for r in day_all]
    first = {}
    for r in sorted(night_all, key=lambda r: str(r["일자"])): first.setdefault(r["점포코드"], str(r["일자"]))
    # 잠식 검사 (달 필터와 무관)
    pre, post = {}, {}
    for r in day_all:
        c = r["점포코드"]
        if c in first and str(r["일자"]) >= "2026-10-01": (pre if str(r["일자"]) < first[c] else post).setdefault(c, []).append(r["판매"])
    paired = [c for c in first if c in pre and c in post]
    ctrl = [r for r in day_all if r["점포코드"] not in first and str(r["일자"]) >= "2026-10-01"]
    c1 = [r["판매"] for r in ctrl if str(r["일자"]) < NIGHT_START]; c2 = [r["판매"] for r in ctrl if str(r["일자"]) >= NIGHT_START]
    m = lambda v: round(sum(v) / len(v), 2) if v else None
    pa = [x for c in paired for x in pre[c]]; po = [x for c in paired for x in post[c]]
    canni = [{"구분": "야간을 돌린 점포", "점포수": len(paired), "전점포일": len(pa), "전": m(pa), "후점포일": len(po), "후": m(po), "변화": round((m(po) - m(pa)) / m(pa) * 100, 1) if pa and po else None},
             {"구분": "야간을 안 간 점포", "점포수": len({r["점포코드"] for r in ctrl}), "전점포일": len(c1), "전": m(c1), "후점포일": len(c2), "후": m(c2), "변화": round((m(c2) - m(c1)) / m(c1) * 100, 1) if c1 and c2 else None}]
    out = {}
    for key in ["all"] + sorted({str(r["일자"])[:7] for r in night_all}):
        nn = night_all if key == "all" else [r for r in night_all if str(r["일자"]).startswith(key)]
        N = {}; [N.setdefault(r["점포코드"], []).append(r) for r in nn]
        both = [c for c in N if c in D]
        dn = [r for c in both for r in D[c] if str(r["일자"]) >= "2026-11-01"]; nb = [r for c in both for r in N[c]]
        kpi = {"야간점포": len(N), "겹침": len(both), "겹침비율": round(len(both) / len(N) * 100, 1) if N else None, "주간점포일": len(dn), "주간평균": avg(dn), "주간0비율": zero(dn),
               "야간점포일": len(nb), "야간평균": avg(nb), "야간0비율": zero(nb), "비율": round(avg(nb) / avg(dn) * 100, 1) if dn and nb and avg(dn) else None}
        dav = {c: avg(v) for c, v in D.items() if len(v) >= 3}
        band = []
        for name, lo, hi in [("주간 3대 이상", 3, 99), ("주간 1.5~3대", 1.5, 3), ("주간 1.5대 미만", 0, 1.5)]:
            cs = [c for c in N if c in dav and lo <= dav[c] < hi]; v = [r for c in cs for r in N[c]]
            band.append({"구간": name, "점포수": len(cs), "주간평균": m([dav[c] for c in cs]), "야간점포일": len(v), "야간평균": avg(v), "야간0비율": zero(v)})
        band.append({"구간": "주간 방문 3일 미만·없음", "점포수": len([c for c in N if c not in dav]), "주간평균": None, "야간점포일": len([r for c in N if c not in dav for r in N[c]]), "야간평균": avg([r for c in N if c not in dav for r in N[c]]), "야간0비율": zero([r for c in N if c not in dav for r in N[c]])})
        stores = []
        for c, v in N.items():
            dd = D.get(c, []); f = v[0]
            stores.append({"점포코드": c, "점포명": f["점포명"], "브랜드": f["브랜드"], "구분": f["구분"], "야간판매": sum(r["판매"] for r in v), "야간일수": len(v), "야간일당": avg(v),
                           "주간판매": sum(r["판매"] for r in dd), "주간일수": len(dd), "주간일당": avg(dd), "차이": round(avg(v) - avg(dd), 2) if dd else None})
        stores.sort(key=lambda s: (-s["야간판매"], -(s["주간판매"])))
        out[key] = {"kpi": [kpi], "band": band, "stores": stores}
    json.dump({"months": out, "canni": canni, "night_start": NIGHT_START}, open(os.path.join(DST, "night_cmp.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("night_cmp.json:", {k: v["kpi"][0]["야간점포"] for k, v in out.items()}, "잠식", canni[0]["전"], "→", canni[0]["후"])
cmp_build()

# ---- 야간 계획표(Visit Plan) 대비 실제: work/night/*Night*Visit Plan*.xlsx 의 'N월 야간 세일즈 스케줄' 탭 ----
def plan_build():
    plans = []
    for f in sorted(glob.glob(os.path.join(SRC, "*Visit Plan*.xlsx"))):
        if os.path.basename(f).startswith("~$"): continue
        x = pd.ExcelFile(f); sh = [t for t in x.sheet_names if "스케줄" in t]
        if not sh: continue
        plans.append((f, pd.read_excel(f, sh[0])))
    if not plans: print("계획표 없음"); return
    log_td = {}; sale_td = {}
    for r in log: log_td.setdefault((r["일자"], r["팀"]), []).append(r)
    for r in sales: sale_td.setdefault((r["일자"], r["팀"]), []).append(r)
    out = []
    for f, P in plans:
        for _, r in P.iterrows():
            d = day(r["날짜"]); t = team_no(r["팀"])
            if not d or t is None or not s(r["점포코드"]): continue
            code = s(r["점포코드"]); lg = log_td.get((d, t), []); sl = sale_td.get((d, t), [])
            st = next((x for x in lg if x["기록구분"] == "활동시작"), None) or (lg[0] if lg else None)
            visited = any(x["점포코드"] == code for x in lg) or any(x["점포코드"] == code for x in sl)
            out.append({"일자": d, "팀": t, "지점": s(r["지점"]).upper() or None, "영업사원": s(r["영업사원"]) or None, "신규기존": s(r["구분"]) or None, "구분": s(r["점포/흡연구역"]) or None,
                        "점포코드": code, "브랜드": s(r["점포 타입"]) or None, "점포명": s(r["점포명"]) or None, "시군구": s(r["CTY_RGN_NM"]) or None, "권역": s(r["Expansion_Region"]) or None,
                        "활동기록": 1 if lg else 0, "시작점포코드": st["점포코드"] if st else None, "시작점포명": st["점포명"] if st else None, "계획시작": 1 if (st and st["점포코드"] == code) else 0, "계획방문": 1 if visited else 0,
                        "계획판매": sum(x["수량"] for x in sl if x["점포코드"] == code), "팀판매": sum(x["수량"] for x in sl), "이동": sum(1 for x in lg if x["기록구분"] == "점포이동"),
                        "인력사": (lg[0]["인력사"] if lg else (sl[0]["인력사"] if sl else None))})
        print(os.path.basename(f), "계획", len(P))
    month_codes = {}
    for r in out: month_codes.setdefault(r["일자"][:7], set()).add(r["점포코드"])
    for r in out: r["리스트내시작"] = 1 if (r["시작점포코드"] and r["시작점포코드"] in month_codes[r["일자"][:7]]) else 0
    out.sort(key=lambda r: (r["일자"], r["팀"]))
    json.dump({"rows": out}, open(os.path.join(DST, "night_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    last = max(r["일자"] for r in sales) if sales else None
    done = [r for r in out if last and r["일자"] <= last]
    print("night_plan.json", len(out), "팀·일 / 지난 것", len(done), "활동기록", sum(r["활동기록"] for r in done), "계획시작", sum(r["계획시작"] for r in done), "계획방문", sum(r["계획방문"] for r in done), "계획판매", sum(r["계획판매"] for r in done), "팀판매", sum(r["팀판매"] for r in done))
plan_build()

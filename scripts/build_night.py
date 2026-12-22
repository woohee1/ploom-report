# -*- coding: utf-8 -*-
"""야간 자료 집계 → docs/data/night_sales.json · night_log.json · night_plan.json · night_cmp.json
자료 출처(달 단위로 합침, 같은 달이 여럿이면 뒤에 오는 것이 이김):
  1) ref/night/<달>.json  : 보관본(이 스크립트가 엑셀을 읽을 때 자동으로 만들어 둠, 깃에 포함 → 클라우드에서도 집계)
  2) work/night/Ploom N월 야간 세일즈*.xlsx : 야간 전체 관리 파일 내보내기(탭 야간_전체판매·야간_활동이동로그)
  3) work/data/night_sales_raw.json · night_log_raw.json : fetch_sheets.py 가 웹 앱에서 받은 이번 달 자료
계획표: ref/night/plan_<달>.json(보관본) 또는 work/night/*Visit Plan*.xlsx(탭 'N월 야간 세일즈 스케줄', 읽으면 보관본 생성)
같은 점포 비교: 공식 사이트 stores.json(로컬 ploom-official 없으면 공개 주소에서 받음)
사용: py -3 scripts/build_night.py"""
import os, re, glob, json, datetime, urllib.request
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "night"); RAW = os.path.join(ROOT, "work", "data"); REF = os.path.join(ROOT, "ref", "night"); DST = os.path.join(ROOT, "docs", "data")
os.makedirs(REF, exist_ok=True); os.makedirs(DST, exist_ok=True)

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
def num(v):
    t = s(v).replace(",", "")
    try: return int(float(t))
    except ValueError: return 0
def yn(v, yes):
    t = s(v); return None if not t else (1 if yes in t and "미" + yes not in t and "미완료" not in t else 0)
def team_no(v):
    m = re.search(r"(\d+)", s(v)); return int(m[1]) if m else None
def col(df, *names):
    for n in names:
        for c in df.columns:
            if s(c).replace(" ", "") == n.replace(" ", ""): return c
    return None
def panel(S, r):   # 프런트패널: 11월~12/8 한 열("루나 실버 1"/"미지급") → 12/9부터 "프런트패널 지급 수량"·"프런트패널 지급 색상" 두 열
    c = col(S, "프런트패널")
    if c is not None: return s(r[c]) or None
    cq, cc = col(S, "프런트패널 지급 수량"), col(S, "프런트패널 지급 색상")
    if cc is None and cq is None: return None
    q = num(r[cq]) if cq is not None else 0; c2 = s(r[cc]) if cc is not None else ""
    if not q or not c2 or c2 == "미지급": return c2 or ("미지급" if cq is not None else None)
    return f"{c2} {q}"
def frame(block):   # 웹 앱 결과 {header, rows} → DataFrame
    return pd.DataFrame(block["rows"], columns=block["header"]) if block and block.get("rows") else pd.DataFrame()

def normalize(L, S):
    """활동이동로그·전체판매 DataFrame → (판매 줄, 로그 줄) 정규화"""
    log, sales, agency = [], [], {}
    if len(L):
        for _, r in L.iterrows():
            d = day(r[col(L, "날짜")]); t = team_no(r[col(L, "팀명")])
            if not d or t is None: continue
            ag = s(r[col(L, "인력사")]).replace(" 야간", "").replace("야간", "").strip() or None
            if ag: agency.setdefault((d[:7], t), ag)
            log.append({"일자": d, "시각": hm(r[col(L, "기록시간")]), "인력사": ag, "팀": t, "에이전트": s(r[col(L, "판매 에이전트")]), "파트너": s(r[col(L, "파트너")]) or None,
                        "기록구분": s(r[col(L, "기록구분")]), "구분": s(r[col(L, "점포구분")]) or None, "점포코드": s(r[col(L, "현재점포 코드")]) or None, "브랜드": s(r[col(L, "점포타입")]) or None,
                        "점포명": s(r[col(L, "현재점포명")]) or None, "이동사유": s(r[col(L, "이동사유")]) or None, "비고": s(r[col(L, "비고")]) or None, "구간판매": num(r[col(L, "구간 판매수량")])})
    if len(S):
        for _, r in S.iterrows():
            d = day(r[col(S, "날짜")])
            if not d: continue
            tm = s(r[col(S, "팀 · 판매 에이전트", "팀·판매 에이전트")]); t = team_no(tm); ag = tm.split("·")[-1].strip() if "·" in tm else ""
            h = hm(r[col(S, "판매시간")])
            sales.append({"일자": d, "시각": h, "시": int(h[:2]) if h else None, "인력사": agency.get((d[:7], t)), "팀": t, "에이전트": ag,
                          "구분": s(r[col(S, "점포 구분")]) or None, "점포코드": s(r[col(S, "점포 코드")]) or None, "브랜드": s(r[col(S, "점포 타입")]) or None, "점포명": s(r[col(S, "점포명")]) or None,
                          "경로": s(r[col(S, "판매 경로")]) or None, "색상": s(r[col(S, "디바이스 색상")]) or None, "수량": num(r[col(S, "판매수량")]),
                          "회원가입": yn(r[col(S, "회원가입 여부")], "완료"), "카카오": yn(r[col(S, "카카오플러스친구 추가 완료 여부")], "완료"),
                          "기프트": sum(num(r[c_]) for c_ in [col(S, "스타벅스 기프트카드 제공 수량", "Gift Card Qty(starbucks)"), col(S, "Gift Card Qty(CVS)")] if c_ is not None), "리필": yn(r[col(S, "리필스틱 구매 여부")], "구매"), "성별": s(r[col(S, "구매자 성별")]) or None, "연령대": s(r[col(S, "구매자 연령대")]) or None,
                          "사용제품": s(r[col(S, "구매자 사용 제품")]) or None, "리필종류": s(r[col(S, "리필스틱 종류")]) or None, "패널": panel(S, r)})
    return sales, log

months = {}   # 달 → {"sales": [...], "log": [...]}
def put(sales, log, src):
    """한 자료의 주된 달(줄이 가장 많은 달)만 그 달 자료로 삼는다. 다른 달 줄(전달 말 활동 종료 기록 같은 것)은 그 달이 아직 없을 때만 넣는다."""
    cnt = {}
    for r in sales + log: cnt[r["일자"][:7]] = cnt.get(r["일자"][:7], 0) + 1
    if not cnt: return []
    main = max(cnt, key=cnt.get); done = []
    for m in sorted(cnt):
        if m != main and m in months: continue
        months[m] = {"sales": [r for r in sales if r["일자"].startswith(m)], "log": [r for r in log if r["일자"].startswith(m)]}; done.append(m)
        print(f"  {m}: 판매 {len(months[m]['sales'])}건 로그 {len(months[m]['log'])}건 ← {src}")
    return done
# 1) 보관본
for f in sorted(glob.glob(os.path.join(REF, "20??-??.json"))):
    j = json.load(open(f, encoding="utf-8")); put(j["sales"], j["log"], os.path.basename(f))
# 2) 엑셀 (읽으면 보관본 갱신)
for f in sorted(glob.glob(os.path.join(SRC, "*.xlsx"))):
    b = os.path.basename(f)
    if b.startswith("~$") or "Plan" in b: continue
    x = pd.ExcelFile(f)
    if "야간_활동이동로그" not in x.sheet_names: continue
    sales, log = normalize(pd.read_excel(f, "야간_활동이동로그"), pd.read_excel(f, "야간_전체판매"))
    for m in put(sales, log, b):
        json.dump(months[m], open(os.path.join(REF, m + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# 3) 웹 앱에서 받은 이번 달
rs, rl = os.path.join(RAW, "night_sales_raw.json"), os.path.join(RAW, "night_log_raw.json")
if os.path.exists(rs) and os.path.exists(rl):
    sales, log = normalize(frame(json.load(open(rl, encoding="utf-8"))), frame(json.load(open(rs, encoding="utf-8"))))
    put(sales, log, "웹 앱(night_*_raw.json)")
sales = [r for m in sorted(months) for r in months[m]["sales"]]; log = [r for m in sorted(months) for r in months[m]["log"]]
sales.sort(key=lambda r: (r["일자"], r["시각"] or "")); log.sort(key=lambda r: (r["일자"], r["시각"] or ""))
json.dump({"rows": sales}, open(os.path.join(DST, "night_sales.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"rows": log}, open(os.path.join(DST, "night_log.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("night_sales.json", len(sales), "건", sum(r["수량"] for r in sales), "대 / night_log.json", len(log), "건 /", sorted(months), "인력사 없음", sum(1 for r in sales if not r["인력사"]))

# ---- 주간·야간 같은 점포 비교 (보고용 리포트의 진행 완료 점포 자료 = 공식 사이트 stores.json, 판매 0 방문 포함) ----
OFFICIAL = os.environ.get("PLOOM_OFFICIAL_STORES", r"C:\Users\VRID\ploom-official\docs\data\stores.json")
OFFICIAL_URL = "https://ploom-mobile-booth.github.io/data/stores.json"
NIGHT_START = "2026-11-16"   # 잠식 검사 기준: 야간 시작일 (전 10/1~, 후 11/16~)
def load_official():
    if os.path.exists(OFFICIAL): return json.load(open(OFFICIAL, encoding="utf-8"))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(OFFICIAL_URL, headers={"User-Agent": "ploom-report-refresh"}), timeout=60).read().decode("utf-8"))
    except Exception as e: print("공식 사이트 stores.json 못 받음:", e); return None
def cmp_build():
    j = load_official()
    if not j: print("비교 생략"); return
    cols, dic = j["cols"], j["dict"]
    rows = [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
    rows = [r for r in rows if r["점포코드"] and str(r["일자"]) >= "2026-09-01"]
    night_all = [r for r in rows if r["시간대"] == "야간"]; day_all = [r for r in rows if r["시간대"] != "야간"]
    avg = lambda rs: round(sum(r["판매"] for r in rs) / len(rs), 2) if rs else None
    zero = lambda rs: round(sum(1 for r in rs if r["판매"] == 0) / len(rs) * 100, 1) if rs else None
    D = {}; [D.setdefault(r["점포코드"], []).append(r) for r in day_all]
    first = {}
    for r in sorted(night_all, key=lambda r: str(r["일자"])): first.setdefault(r["점포코드"], str(r["일자"]))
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
        rest = [r for c in N if c not in dav for r in N[c]]
        band.append({"구간": "주간 방문 3일 미만·없음", "점포수": len([c for c in N if c not in dav]), "주간평균": None, "야간점포일": len(rest), "야간평균": avg(rest), "야간0비율": zero(rest)})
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

# ---- 야간 계획표(Visit Plan) 대비 실제 ----
def plan_build():
    plans = {}   # 달 → 계획 줄
    for f in sorted(glob.glob(os.path.join(REF, "plan_20??-??.json"))):
        plans[os.path.basename(f)[5:12]] = json.load(open(f, encoding="utf-8"))
    for f in sorted(glob.glob(os.path.join(SRC, "*Visit Plan*.xlsx"))):
        if os.path.basename(f).startswith("~$"): continue
        x = pd.ExcelFile(f); sh = [t for t in x.sheet_names if "스케줄" in t]
        if not sh: continue
        P = pd.read_excel(f, sh[0]); rows = []
        for _, r in P.iterrows():
            d = day(r["날짜"]); t = team_no(r["팀"])
            if not d or t is None or not s(r["점포코드"]): continue
            rows.append({"일자": d, "팀": t, "지점": s(r["지점"]).upper() or None, "영업사원": s(r["영업사원"]) or None, "신규기존": s(r["구분"]) or None, "구분": s(r["점포/흡연구역"]) or None,
                         "점포코드": s(r["점포코드"]), "브랜드": s(r["점포 타입"]) or None, "점포명": s(r["점포명"]) or None, "시군구": s(r["CTY_RGN_NM"]) or None, "권역": s(r["Expansion_Region"]) or None})
        for m in {r["일자"][:7] for r in rows}:
            plans[m] = [r for r in rows if r["일자"].startswith(m)]
            json.dump(plans[m], open(os.path.join(REF, f"plan_{m}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(" ", os.path.basename(f), "계획", len(rows))
    if not plans: print("계획표 없음"); return
    log_td = {}; sale_td = {}
    for r in log: log_td.setdefault((r["일자"], r["팀"]), []).append(r)
    for r in sales: sale_td.setdefault((r["일자"], r["팀"]), []).append(r)
    out = []
    for m, rows in sorted(plans.items()):
        codes = {r["점포코드"] for r in rows}
        for r in rows:
            d, t, code = r["일자"], r["팀"], r["점포코드"]; lg = log_td.get((d, t), []); sl = sale_td.get((d, t), [])
            st = next((x for x in lg if x["기록구분"] == "활동시작"), None) or (lg[0] if lg else None)
            visited = any(x["점포코드"] == code for x in lg) or any(x["점포코드"] == code for x in sl)
            out.append({**r, "활동기록": 1 if lg else 0, "시작점포코드": st["점포코드"] if st else None, "시작점포명": st["점포명"] if st else None, "계획시작": 1 if (st and st["점포코드"] == code) else 0, "계획방문": 1 if visited else 0,
                        "리스트내시작": 1 if (st and st["점포코드"] in codes) else 0, "계획판매": sum(x["수량"] for x in sl if x["점포코드"] == code), "팀판매": sum(x["수량"] for x in sl), "이동": sum(1 for x in lg if x["기록구분"] == "점포이동"),
                        "인력사": (lg[0]["인력사"] if lg else (sl[0]["인력사"] if sl else None))})
    out.sort(key=lambda r: (r["일자"], r["팀"]))
    json.dump({"rows": out}, open(os.path.join(DST, "night_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    last = max(r["일자"] for r in sales) if sales else None
    done = [r for r in out if last and r["일자"] <= last]
    print("night_plan.json", len(out), "팀·일 / 지난 것", len(done), "활동기록", sum(r["활동기록"] for r in done), "계획시작", sum(r["계획시작"] for r in done), "계획판매", sum(r["계획판매"] for r in done), "팀판매", sum(r["팀판매"] for r in done))
plan_build()

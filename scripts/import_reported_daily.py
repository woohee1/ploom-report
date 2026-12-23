"""대표 보고용 '인력사별 활동 데이터' 엑셀(일별 판매·구매, 대표님 보고 숫자)을 옮긴다.

사용: py -3 -I scripts/import_reported_daily.py "<보고용 엑셀 경로>"
탭 'N월 일자별'을 모두 읽는다. 각 탭: 1행 머리글(활동일자, 요일, 일차, 후킷 판매, 후킷 구매, 후킷 합계, 토마스컴퍼니 판매, …), '합계' 행까지 주간, 그 아래 '야간' 표시 뒤 같은 꼴의 야간 표.
산출:
  reported_daily.json / reported_agency.json      가장 최근 달 일별 / 인력사 합계
  reported_months_agency.json                     달마다 인력사 합계 (월 열)
  reported_prev_daily.json                        최근 달 이전 달들의 일별 (월 열)
  compare_daily.json / compare_agency.json         최근 달이 내부용(internal_*.json, 결제 내역 실제)과 같은 달이면 보고 − 실제
  report_monthly.json                             파일에 있는 달의 판매·구매·활동일수를 보고표로 갱신
먼저 scripts/import_internal_daily.py로 내부용을 변환해 두어야 비교가 만들어진다. 자동 갱신 대상 아님.
"""
import sys, os, re, json, datetime, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, "..", "docs", "data")
wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
AG = ["후킷", "토마스", "비욘드"]; LONG = {"후킷": "후킷", "토마스": "토마스컴퍼니", "비욘드": "비욘드"}
def num(v): return int(v) if isinstance(v, (int, float)) else 0
def parse_block(rows, start):
    head = [str(c or "").replace("\n", " ").strip() for c in rows[start]]
    cols = {a: (head.index(f"{LONG[a]} 판매") if f"{LONG[a]} 판매" in head else None, head.index(f"{LONG[a]} 구매") if f"{LONG[a]} 구매" in head else None) for a in AG}
    out = {}; i = start + 1
    while i < len(rows) and rows[i][0] != "합계":
        d = rows[i][0]
        if isinstance(d, datetime.datetime) and any(isinstance(rows[i][c], (int, float)) for a in AG for c in cols[a] if c is not None):
            o = {"요일": rows[i][1]}
            for a in AG:
                sc, bc = cols[a]
                if sc is not None: o[f"{a}판매"] = num(rows[i][sc]); o[f"{a}구매"] = num(rows[i][bc]) if bc is not None else 0
            out[d.strftime("%Y-%m-%d")] = o
        i += 1
    return out, i
def agency_sum(out_rows):
    agency = []
    for a in AG:
        ds = sum(o.get(f"주간{a}판매", 0) for o in out_rows); db = sum(o.get(f"주간{a}구매", 0) for o in out_rows)
        ns = sum(o.get(f"야간{a}판매", 0) for o in out_rows); nb = sum(o.get(f"야간{a}구매", 0) for o in out_rows)
        agency.append({"인력사": a, "주간판매": ds, "주간구매": db, "야간판매": ns, "야간구매": nb, "판매": ds + ns, "구매": db + nb,
                       "구매비율": round((db + nb) / (ds + db + ns + nb) * 100, 1) if ds + db + ns + nb else None})
    tot = {"인력사": "전체", **{k: sum(x[k] for x in agency) for k in ["주간판매", "주간구매", "야간판매", "야간구매", "판매", "구매"]}}
    tot["구매비율"] = round(tot["구매"] / (tot["판매"] + tot["구매"]) * 100, 1) if tot["판매"] + tot["구매"] else None; agency.append(tot)
    return agency
months = {}
for ws in wb.worksheets:
    m = re.match(r"(\d{1,2})월 일자별", ws.title)
    if not m: continue
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    day, i = parse_block(rows, 0); night = {}
    while i < len(rows):
        if rows[i][0] == "야간": night, _ = parse_block(rows, i + 1); break
        i += 1
    dates = sorted(set(day) | set(night)); out_rows = []
    for d in dates:
        o = {"일자": d, "요일": (day.get(d) or night.get(d))["요일"]}
        for which, src in (("주간", day), ("야간", night)):
            r = src.get(d)
            for a in AG:
                if r and f"{a}판매" in r: o[f"{which}{a}판매"] = r[f"{a}판매"]; o[f"{which}{a}구매"] = r[f"{a}구매"]
            o[f"{which}판매"] = sum(r[f"{a}판매"] for a in AG if f"{a}판매" in r) if r else None
            o[f"{which}구매"] = sum(r[f"{a}구매"] for a in AG if f"{a}구매" in r) if r else None
        out_rows.append(o)
    mon = f"{int(m[1])}월"; agency = agency_sum(out_rows)
    for r in agency: r["월"] = mon; r["기준일"] = dates[-1]
    months[dates[0][:7]] = {"월": mon, "rows": out_rows, "agency": agency, "first": dates[0], "last": dates[-1], "주간일수": len(day)}
    print("보고", mon, dates[0], dates[-1], len(dates), "일"); [print(" ", x) for x in agency]
keys = sorted(months); latest = months[keys[-1]]; mon, last = latest["월"], latest["last"]
meta = {"설명": f"대표 보고용 일별 판매·구매 수량(대표님 보고 숫자, 주간·야간). {latest['first']}~{last}. 원본: 인력사별 활동 데이터 엑셀(보고용).", "월": mon, "기준일": last, "운영일수": len(latest["rows"])}
json.dump({**meta, "rows": latest["rows"]}, open(os.path.join(DST, "reported_daily.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({**meta, "rows": latest["agency"]}, open(os.path.join(DST, "reported_agency.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"설명": "대표 보고용 달마다 인력사 합계(주간·야간). 원본: 인력사별 활동 데이터 엑셀(보고용).", "rows": [r for k in keys for r in months[k]["agency"]]},
          open(os.path.join(DST, "reported_months_agency.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"설명": "대표 보고용 일별(최근 달 이전). 원본: 인력사별 활동 데이터 엑셀(보고용).", "rows": [{"월": months[k]["월"], **r} for k in keys[:-1] for r in months[k]["rows"]]},
          open(os.path.join(DST, "reported_prev_daily.json"), "w", encoding="utf-8"), ensure_ascii=False)
# ---- 실제(내부용)와 비교 (최근 달)
ip = os.path.join(DST, "internal_agency.json"); idp = os.path.join(DST, "internal_daily.json")
if os.path.exists(ip) and os.path.exists(idp):
    ia = json.load(open(ip, encoding="utf-8")); idl = json.load(open(idp, encoding="utf-8"))
    if ia["월"] == mon:
        cmp_rows = []
        for r in latest["agency"]:
            x = next((y for y in ia["rows"] if y["인력사"] == r["인력사"]), None)
            if not x: continue
            cmp_rows.append({"인력사": r["인력사"], "판매실제": x["판매"], "판매보고": r["판매"], "판매차이": r["판매"] - x["판매"],
                             "구매실제": x["구매"], "구매보고": r["구매"], "구매차이": r["구매"] - x["구매"],
                             "합계실제": x["판매"] + x["구매"], "합계보고": r["판매"] + r["구매"], "합계차이": r["판매"] + r["구매"] - x["판매"] - x["구매"]})
        idx = {o["일자"]: o for o in idl["rows"]}; cd = []
        for o in latest["rows"]:
            x = idx.get(o["일자"]); row = {"일자": o["일자"], "요일": o["요일"]}
            for a in AG:
                for k in ("판매", "구매"):
                    b = o.get(f"주간{a}{k}"); r_ = x.get(f"주간{a}{k}") if x else None
                    row[f"{a}{k}실제"] = r_; row[f"{a}{k}보고"] = b; row[f"{a}{k}차이"] = (b - r_) if b is not None and r_ is not None else None
            cd.append(row)
        cmeta = {"설명": f"{mon} 주간 판매·구매: 대표 보고 − 실제(결제 내역 내부용). 보고 {last}까지, 실제 {ia['기준일']}까지.", "월": mon, "기준일": min(last, ia["기준일"])}
        json.dump({**cmeta, "rows": cmp_rows}, open(os.path.join(DST, "compare_agency.json"), "w", encoding="utf-8"), ensure_ascii=False)
        json.dump({**cmeta, "rows": cd}, open(os.path.join(DST, "compare_daily.json"), "w", encoding="utf-8"), ensure_ascii=False)
        print("비교"); [print(" ", x) for x in cmp_rows]
    else: print("내부용 달이 달라 비교 생략:", ia["월"], mon)
# ---- report_monthly.json 갱신 (주간 보고 수치)
rp = os.path.join(DST, "report_monthly.json"); rm = json.load(open(rp, encoding="utf-8"))
for k in keys:
    M = months[k]
    for r in rm["rows"]:
        if r["월"] == M["월"]:
            r["활동일수"] = M["주간일수"]; r["판매"] = {a: next(x for x in M["agency"] if x["인력사"] == a)["주간판매"] for a in AG}; r["구매"] = {a: next(x for x in M["agency"] if x["인력사"] == a)["주간구매"] for a in AG}
            r["출처"] = f"대표 보고표({M['last'][5:7].lstrip('0')}/{M['last'][8:].lstrip('0')}까지" + (", 잠정)" if k == keys[-1] else ")"); print("report_monthly 갱신:", r)
json.dump(rm, open(rp, "w", encoding="utf-8"), ensure_ascii=False)

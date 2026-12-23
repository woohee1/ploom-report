"""내부용 '인력사별 활동 데이터' 엑셀(결제 내역 기준 일별 판매·구매, 주간/야간)을 docs/data/internal_daily.json·internal_agency.json으로 옮긴다.

사용: py -3 -I scripts/import_internal_daily.py "<엑셀 경로>"
엑셀 첫 탭: 1행 '주간'/'야간' 구역 표시, 2행 머리글(날짜, 요일, 후킷 판매, 후킷 구매, 토마스 판매, 토마스 구매, 비욘드 판매, 비욘드 구매, 전체 판매, 전체 구매, 판매+구매 | 야간: 날짜, 요일, 토마스 판매, 토마스 구매, 비욘드 판매, 비욘드 구매, 전체 판매, 전체 구매).
자동 갱신 대상이 아니라 새 파일을 받을 때마다 직접 돌린다.
"""
import sys, os, json, datetime, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, "..", "docs", "data")
ws = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True).worksheets[0]
rows = list(ws.iter_rows(min_row=2, values_only=True))
head = [str(c or "").replace("\n", " ").strip() for c in rows[0]]
def find(label, start=0):
    for i in range(start, len(head)):
        if head[i] == label: return i
    raise KeyError(label)
d_day = find("날짜"); d_night = find("날짜", d_day + 1)
def col(label, start, end):
    for i in range(start, end):
        if head[i] == label: return i
    return None
AG = ["후킷", "토마스", "비욘드"]
day_cols = {a: (col(f"{a} 판매", d_day, d_night), col(f"{a} 구매", d_day, d_night)) for a in AG}
night_cols = {a: (col(f"{a} 판매", d_night, len(head)), col(f"{a} 구매", d_night, len(head))) for a in AG}
def num(v): return int(v) if isinstance(v, (int, float)) else 0
def has(v): return isinstance(v, (int, float))
by_date = {}
for r in rows[1:]:
    for which, dcol, cols in (("주간", d_day, day_cols), ("야간", d_night, night_cols)):
        d = r[dcol]
        if not isinstance(d, datetime.datetime): continue
        # 그 날 값이 하나도 없으면(미입력) 건너뜀
        if not any(has(r[c]) for a in AG for c in cols[a] if c is not None): continue
        o = by_date.setdefault(d.strftime("%Y-%m-%d"), {"일자": d.strftime("%Y-%m-%d"), "요일": r[dcol + 1]})
        for a in AG:
            sc, bc = cols[a]
            if sc is not None: o[f"{which}{a}판매"] = num(r[sc])
            if bc is not None: o[f"{which}{a}구매"] = num(r[bc])
out_rows = []
for d in sorted(by_date):
    o = by_date[d]
    for which in ("주간", "야간"):
        if any(f"{which}{a}판매" in o for a in AG):
            o[f"{which}판매"] = sum(o.get(f"{which}{a}판매", 0) for a in AG); o[f"{which}구매"] = sum(o.get(f"{which}{a}구매", 0) for a in AG)
        else: o[f"{which}판매"] = None; o[f"{which}구매"] = None
    out_rows.append(o)
agency = []
for a in AG:
    ds = sum(o.get(f"주간{a}판매", 0) for o in out_rows); db = sum(o.get(f"주간{a}구매", 0) for o in out_rows)
    ns = sum(o.get(f"야간{a}판매", 0) for o in out_rows); nb = sum(o.get(f"야간{a}구매", 0) for o in out_rows)
    agency.append({"인력사": a, "주간판매": ds, "주간구매": db, "야간판매": ns, "야간구매": nb, "판매": ds + ns, "구매": db + nb,
                   "구매비율": round((db + nb) / (ds + db + ns + nb) * 100, 1) if ds + db + ns + nb else None})
tot = {"인력사": "전체", **{k: sum(x[k] for x in agency) for k in ["주간판매", "주간구매", "야간판매", "야간구매", "판매", "구매"]}}
tot["구매비율"] = round(tot["구매"] / (tot["판매"] + tot["구매"]) * 100, 1); agency.append(tot)
first, last = out_rows[0]["일자"], out_rows[-1]["일자"]
meta = {"설명": f"결제 내역 내부용 일별 판매·구매 수량(구분 열 판매/구매용, 야간 포함). {first}~{last}. 원본: 인력사별 활동 데이터 (내부용) 엑셀.",
        "월": f"{int(first[5:7])}월", "기준일": last, "운영일수": len(out_rows)}
for r in agency: r["월"] = meta["월"]; r["기준일"] = last
json.dump({**meta, "rows": out_rows}, open(os.path.join(DST, "internal_daily.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({**meta, "rows": agency}, open(os.path.join(DST, "internal_agency.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(first, last, len(out_rows), "일"); [print(x) for x in agency]

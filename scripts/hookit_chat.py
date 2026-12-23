"""후킷 보고 단톡방(카톡 내보내기)에서 팀별 오전 시작 보고 시각을 뽑아 집계한다.

후킷은 앱의 활동시작 기록을 제대로 누르지 않아 앱 기록으로는 시작 시각을 볼 수 없다(2026-12-23 확인).
대신 보고 단톡방의 "N팀 오전 세일즈 시작 보고"를 시작 시각으로 본다.
판매는 세일즈 제출(docs/data/rows_*.json) 기준, 팀·일은 카톡 시작 보고가 있는 날.

사용: py -3 scripts/hookit_chat.py "<카톡 txt 경로>"   → docs/data/hookit_chat.json (이름 없음, 집계만)
카톡 원본은 개인 이름이 있으니 저장소에 넣지 않는다.
"""
import sys, re, json, os, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, "..", "docs", "data")
src = sys.argv[1]
lines = open(src, encoding="utf-8").read().split("\n")
datere = re.compile(r"^-+ (\d{4})년 (\d{1,2})월 (\d{1,2})일")
msgre = re.compile(r"^\[([^\]]*)\] \[(오전|오후) (\d{1,2}):(\d{2})\] ?(.*)$")
msgs = []; cur = None
for ln in lines:
    m = datere.match(ln)
    if m: cur = f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}"; continue
    m = msgre.match(ln)
    if m and cur:
        h = int(m[3]) % 12 + (12 if m[2] == "오후" else 0)
        msgs.append({"d": cur, "min": h * 60 + int(m[4]), "txt": m[5]})
    elif msgs and cur: msgs[-1]["txt"] += "\n" + ln
teamre = re.compile(r"(\d{1,3})\s*팀")
start = {}
for m in msgs:
    first = m["txt"].split("\n")[0]; tm = teamre.search(first)
    if not tm: continue
    k = (m["d"], int(tm[1]))
    if re.search(r"오후\s*(세일즈\s*)?(시작|운영\s*시작)", first): continue
    if m["min"] >= 13 * 60: continue
    if re.search(r"오전\s*세일즈\s*시작|세팅\s*완료.*시작|오전\s*시작\s*보고|운영\s*시작|세일즈\s*시작", first) \
       or (re.fullmatch(r"\s*\d{1,3}\s*팀\s*(입니다)?\.?\s*", first) and re.search(r"대상\s*점포", m["txt"])):
        start.setdefault(k, m["min"])
last = max(d for d, _ in start)
# 세일즈 제출 판매 (후킷)
def dec(p):
    j = json.load(open(p, encoding="utf-8")); cols, dic = j["cols"], j.get("dict", {})
    return [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
sales = collections.Counter()
for f in sorted(os.listdir(DST)):
    if f.startswith("rows_") and f.endswith(".json") and f != "rows_index.json":
        for r in dec(os.path.join(DST, f)):
            if r["인력사"] == "후킷" and r["일자"]:
                try: sales[(r["일자"], int(re.sub(r"\D", "", str(r["팀"])) or 0))] += float(r["수량"] or 0)
                except ValueError: pass
BK = [("10:30 전", 0, 630), ("10:30~11:00", 630, 660), ("11:00 이후", 660, 10 ** 6)]
def bucket(mn): return next(n for n, a, b in BK if a <= mn < b)
def hm(mn): return f"{mn // 60:02d}:{mn % 60:02d}"
def agg(keys):
    n = len(keys); st = [start[k] for k in keys]; s = [sales.get(k, 0) for k in keys]
    return {"팀일": n, "시작중앙값": hm(int(statistics.median(st))) if st else None,
            "1030전": round(sum(1 for v in st if v < 630) / n * 100, 1) if n else None,
            "11시이후": round(sum(1 for v in st if v >= 660) / n * 100, 1) if n else None,
            "판매": round(sum(s)), "팀일당": round(sum(s) / n, 2) if n else None, "0대": round(sum(1 for v in s if v == 0) / n * 100, 1) if n else None}
out = {"기준일": last, "month": [], "bucket": [], "bucket_q4": [], "summary": {}}
months = sorted({d[:7] for d, _ in start})
for mo in months:
    K = [k for k in start if k[0][:7] == mo]
    out["month"].append({"월": f"{int(mo[5:])}월", **agg(K)})
for name, lo, hi in BK:
    K = [k for k, v in start.items() if lo <= v < hi]; out["bucket"].append({"구간": name, **agg(K)})
    K = [k for k, v in start.items() if lo <= v < hi and k[0] >= "2026-10-01"]; out["bucket_q4"].append({"구간": name, **agg(K)})
out["summary"] = {"전체": agg(list(start)), "10~12월": agg([k for k in start if k[0] >= "2026-10-01"])}
# 요일별 시작 (10~12월)
import datetime
wd = collections.defaultdict(list); WD = "월화수목금토일"
for k, v in start.items():
    if k[0] >= "2026-10-01": wd[WD[datetime.date.fromisoformat(k[0]).weekday()]].append(k)
out["weekday_q4"] = [{"요일": w, **agg(wd[w])} for w in WD if wd.get(w)]
json.dump(out, open(os.path.join(DST, "hookit_chat.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("기준일", last, "팀일", len(start)); print(json.dumps(out["summary"], ensure_ascii=False))
for r in out["month"]: print(r)
for r in out["bucket_q4"]: print("Q4", r)
for r in out["bucket"]: print("전체", r)

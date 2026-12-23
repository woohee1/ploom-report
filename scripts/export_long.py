# -*- coding: utf-8 -*-
"""건 단위 자료(docs/data/rows_*.json, 4월~현재) → '한눈에 보기' 탭 장기 집계 JSON
export2.py(폼즈 통합표 4/13~11/16 고정)를 대신해 매일 갱신되는 rows_* 파일로 같은 집계를 다시 만든다.
rows_*에 없는 열(에이전트·추천 목록·점포별 방문 시트)이 필요한 agents_top·rec_month·storeday_month 는 손대지 않고,
summary_all 의 에이전트수·20일이상·20일이상판매비중 도 기존 값을 유지한다.
"""
import os, json
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "docs", "data")
CODE = open(__file__, encoding="utf-8").read()

def dec(p):
    j = json.load(open(p, encoding="utf-8")); cols, dic = j["cols"], j.get("dict", {})
    return [{c: (dic[c][v] if c in dic and v is not None else v) for c, v in zip(cols, a)} for a in j["rows"]]
idx = json.load(open(os.path.join(DST, "rows_index.json"), encoding="utf-8"))
rows = []
for f in idx["files"]: rows += dec(os.path.join(DST, f))
s = pd.DataFrame(rows)
s = s[s["일자"].notna() & s["수량"].notna()].copy()
s["수량"] = s["수량"].astype(float); s["팀"] = s["팀"].astype(str)
s["팀일"] = s["일자"] + "_" + s["팀"]
s["월"] = s["일자"].str[5:7].str.lstrip("0") + "월"
MO = [f"{m}월" for m in range(4, 13)]
src = "rows_long.json + " + " + ".join(f for f in idx["files"] if f != "rows_long.json") + " (세일즈 제출, 매일 갱신)"

def save(name, df, inp=src):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f": df[c] = df[c].round(2)
    out = json.loads(df.to_json(orient="records", force_ascii=False))
    json.dump({"rows": out, "meta": [{"label": "export_long.py", "value": CODE, "type": "code", "lang": "python"}, {"label": "입력", "value": inp}]},
              open(os.path.join(DST, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(name, len(out))
def order(df, col="월"):
    df[col] = pd.Categorical(df[col], MO, ordered=True); return df.sort_values(col).assign(**{col: lambda d: d[col].astype(str)})
def pct(g, mask): return float(g[mask]["수량"].sum() / g["수량"].sum() * 100) if g["수량"].sum() else None

# 월별 종합
m = s.groupby("월").agg(판매=("수량", "sum"), 운영일수=("일자", "nunique"), 판매팀수=("팀", "nunique"), 판매팀일=("팀일", "nunique"), 점포수=("점포코드", "nunique"), 스타벅스=("스타벅스", "sum")).reset_index()
m["일평균"] = m["판매"] / m["운영일수"]; m["팀일당"] = m["판매"] / m["판매팀일"]; m["점포당"] = m["판매"] / m["점포수"]; m["스타벅스건당"] = m["스타벅스"] / m["판매"]
for ag in ["토마스컴퍼니", "비욘드", "후킷"]:
    g = s[s["인력사"] == ag].groupby("월"); m[ag] = m["월"].map(g["수량"].sum()); m[ag + "_팀일당"] = m["월"].map(g["수량"].sum() / g["팀일"].nunique())
first = s.groupby("점포코드")["일자"].min().str[5:7].str.lstrip("0") + "월"; s["신규"] = s["점포코드"].map(first) == s["월"]
gm = s.groupby("월")
m["신규점포비중"] = m["월"].map({k: pct(g, g["신규"]) for k, g in gm})
m["흡연구역비중"] = m["월"].map({k: pct(g, g["구분"] == "흡연구역") for k, g in gm})
m["쿠폰경로비중"] = m["월"].map({k: pct(g, g["경로"].astype(str).str.startswith("CVS")) for k, g in gm})
m["회원가입완료율"] = m["월"].map({k: (float(g["회원가입"].dropna().mean() * 100) if g["회원가입"].notna().any() else None) for k, g in gm})
m["카카오완료율"] = m["월"].map({k: (float(g["카카오"].dropna().mean() * 100) if g["카카오"].notna().any() else None) for k, g in gm})
m["리필동반율"] = m["월"].map({k: (float(g["리필구매"].dropna().mean() * 100) if g["리필구매"].notna().any() else None) for k, g in gm})
m["여성비중"] = m["월"].map({k: pct(g[g["성별"].notna()], g[g["성별"].notna()]["성별"] == "여자") if g["성별"].notna().any() else None for k, g in gm})
m["20대비중"] = m["월"].map({k: pct(g[g["성별"].notna()], g[g["성별"].notna()]["연령대"] == "20대") if g["성별"].notna().any() else None for k, g in gm})
m["판매"] = m["판매"].astype(int); m["스타벅스"] = m["스타벅스"].fillna(0).astype(int)
save("monthly", order(m))

# 월별 인력사
x = s.groupby(["월", "인력사"]).agg(판매=("수량", "sum"), 팀일=("팀일", "nunique"), 팀수=("팀", "nunique")).reset_index(); x["팀일당"] = x["판매"] / x["팀일"]; x["판매"] = x["판매"].astype(int)
save("monthly_agency", order(x))

# 일자별 전체
d = s.groupby("일자").agg(판매=("수량", "sum"), 판매팀수=("팀", "nunique")).reset_index(); d["팀당"] = d["판매"] / d["판매팀수"]; d["판매"] = d["판매"].astype(int)
save("daily_all", d)

# 요일
w = s.copy(); w["요일"] = pd.to_datetime(w["일자"]).dt.day_of_week.map({0: "월", 1: "화", 2: "수", 3: "목", 4: "금", 5: "토", 6: "일"})
w = w.groupby("요일").agg(판매=("수량", "sum"), 일수=("일자", "nunique")).reset_index(); w["일평균"] = w["판매"] / w["일수"]; w = w[w["일수"] >= 5]
w["요일"] = pd.Categorical(w["요일"], ["월", "화", "수", "목", "금"], ordered=True); w = w.dropna(subset=["요일"]).sort_values("요일").assign(요일=lambda d: d["요일"].astype(str)); w["판매"] = w["판매"].astype(int)
w["팀일당"] = w["요일"].map(s.assign(요일=pd.to_datetime(s["일자"]).dt.day_of_week.map({0: "월", 1: "화", 2: "수", 3: "목", 4: "금"})).groupby("요일").apply(lambda g: g["수량"].sum() / g["팀일"].nunique()))
_dd = s.groupby("일자")["수량"].sum().reset_index(); _dd["월"] = _dd["일자"].str[:7]; _dd["요일"] = pd.to_datetime(_dd["일자"]).dt.day_of_week.map({0: "월", 1: "화", 2: "수", 3: "목", 4: "금"}); _dd = _dd.dropna(subset=["요일"])
_dd["월평균대비"] = _dd["수량"] / _dd.groupby("월")["수량"].transform("mean") * 100
w["월평균대비"] = w["요일"].map(_dd.groupby("요일")["월평균대비"].mean())
save("weekday", w)

# 요일 × 월 (하루 평균), 월 내 시기, 판매 상위일
_dd["월명"] = _dd["월"].str[5:7].str.lstrip("0") + "월"
wm = _dd.groupby(["월명", "요일"]).agg(일평균=("수량", "mean"), 일수=("일자", "count")).reset_index().rename(columns={"월명": "월"})
wm["요일"] = pd.Categorical(wm["요일"], ["월", "화", "수", "목", "금"], ordered=True); wm = order(wm).sort_values(["월", "요일"], key=lambda c: c if c.name == "요일" else pd.Categorical(c, MO, ordered=True)).assign(요일=lambda d: d["요일"].astype(str))
save("weekday_month", wm.rename(columns={"월": "달"}))   # 요일 값 "월"과 열 이름이 겹치지 않게
_dd["시기"] = pd.cut(_dd["일자"].str[8:10].astype(int), [0, 10, 20, 31], labels=["초 (1~10일)", "중 (11~20일)", "말 (21일~)"])
wp = _dd.groupby("시기", observed=True).agg(일평균=("수량", "mean"), 일수=("일자", "count"), 월평균대비=("월평균대비", "mean")).reset_index(); wp["시기"] = wp["시기"].astype(str)
save("weekday_pos", wp)
td = d.sort_values("판매", ascending=False).head(10).copy(); td["요일"] = pd.to_datetime(td["일자"]).dt.day_of_week.map({0: "월", 1: "화", 2: "수", 3: "목", 4: "금", 5: "토", 6: "일"})
td = td[["일자", "요일", "판매", "판매팀수", "팀당"]]
save("top_days", td)

# 브랜드·색상 월별 비중
b = s[s["브랜드"].isin(["CU", "세븐일레븐", "GS25", "이마트24"])].groupby(["월", "브랜드"])["수량"].sum().reset_index()
b["비중"] = b["수량"] / b.groupby("월")["수량"].transform("sum") * 100; b = b.rename(columns={"수량": "판매"}); b["판매"] = b["판매"].astype(int)
save("brand_month", order(b))
cm = s[s["색상"].notna()].groupby(["월", "색상"])["수량"].sum().reset_index(); cm["비중"] = cm["수량"] / cm.groupby("월")["수량"].transform("sum") * 100; cm = cm.rename(columns={"수량": "판매"}); cm["판매"] = cm["판매"].astype(int)
save("color_month", order(cm))

# 방문 차수별
sp = s[s["점포코드"].notna()].groupby(["점포코드", "일자"])["수량"].sum().reset_index(); sp["차수"] = sp.groupby("점포코드").cumcount() + 1
sp["차수구간"] = pd.cut(sp["차수"], [0, 1, 2, 3, 5, 10, 20, 999], labels=["1회차", "2회차", "3회차", "4~5회차", "6~10회차", "11~20회차", "21회차 이상"])
v = sp.groupby("차수구간", observed=True)["수량"].agg(점포일="size", 일평균="mean").reset_index().rename(columns={"차수구간": "구간"}); v["구간"] = v["구간"].astype(str)
save("visit_depth_all", v)

# 점포 누적 상위
st = s[s["점포코드"].astype(str).str.startswith("KA")].groupby("점포코드").agg(점포명=("점포명", "first"), 브랜드=("브랜드", "first"), 구분=("구분", "first"), 판매=("수량", "sum"), 판매일수=("일자", "nunique"), 첫달=("월", "first"), 팀수=("팀", "nunique")).reset_index()
st["일당"] = st["판매"] / st["판매일수"]; st["판매"] = st["판매"].astype(int)
save("top_stores_all", st.sort_values("판매", ascending=False).head(20))
conc = pd.DataFrame([{"점포수": int(st["점포코드"].nunique()), "상위10퍼센트점포판매비중": float(st.sort_values("판매", ascending=False).head(len(st) // 10)["판매"].sum() / st["판매"].sum() * 100), "한번만판매점포비중": float((st["판매일수"] == 1).mean() * 100), "중앙값판매일수": float(st["판매일수"].median())}])
save("store_concentration", conc)

# 종합 (에이전트 관련 3개 값은 폼즈 통합표 기준 기존 값 유지)
old = json.load(open(os.path.join(DST, "summary_all.json"), encoding="utf-8"))["rows"][0]
ag = pd.DataFrame([{"에이전트수": old.get("에이전트수"), "20일이상": old.get("20일이상"), "20일이상판매비중": old.get("20일이상판매비중"),
                    "총판매": int(s["수량"].sum()), "운영일수": int(s["일자"].nunique()), "제출건수": int(len(s)), "기간시작": s["일자"].min(), "기간끝": s["일자"].max(), "팀일당전체": float(s["수량"].sum() / s["팀일"].nunique())}])
save("summary_all", ag, src + " (에이전트 수는 4/13~11/16 폼즈 통합표 기준)")

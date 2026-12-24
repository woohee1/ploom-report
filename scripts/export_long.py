# -*- coding: utf-8 -*-
"""건 단위 자료(docs/data/rows_*.json, 4월~현재) → '한눈에 보기' 탭 장기 집계 JSON
export2.py(폼즈 통합표 4/13~11/16 고정)를 대신해 매일 갱신되는 rows_* 파일로 같은 집계를 다시 만든다.
에이전트(agents_top·summary_all의 에이전트 수)는 plan_agent.json, 점포일(storeday_month)은 11월부터 activity.json, 점포 유지(store_persistence)는 rows_* 로 매일 다시 만든다.
rec_month(추천 목록)만 폼즈 통합표 값을 유지한다.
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

# 에이전트 (내년 설계 자료 plan_agent.json: ref/agent_days 보관본 + 이번 달 시트, 매일 갱신. 활동일 = 판매가 1건 이상 있던 날)
pa_p = os.path.join(DST, "plan_agent.json")
pa = json.load(open(pa_p, encoding="utf-8")) if os.path.exists(pa_p) else None
if pa and pa.get("agents"):
    a = pd.DataFrame(pa["agents"])
    a20 = a[a["활동일수"] >= 20]
    ag_vals = {"에이전트수": int(len(a)), "20일이상": int(len(a20)), "20일이상판매비중": float(a20["판매"].sum() / a["판매"].sum() * 100)}
    top = a20.sort_values("일당", ascending=False).head(12)[["인력사", "에이전트", "판매", "활동일수", "활동월수", "일당"]]
    save("agents_top", top, "plan_agent.json (ref/agent_days 보관본 + 이번 달 시트, 매일 갱신. 일당은 그날 그 팀의 판매)")
    ag_src = " (에이전트 수는 plan_agent.json 기준, 매일 갱신)"
else:
    old = json.load(open(os.path.join(DST, "summary_all.json"), encoding="utf-8"))["rows"][0]
    ag_vals = {k: old.get(k) for k in ("에이전트수", "20일이상", "20일이상판매비중")}; ag_src = " (에이전트 수는 4/13~11/16 폼즈 통합표 기준)"

# 종합
ag = pd.DataFrame([{**ag_vals,
                    "총판매": int(s["수량"].sum()), "운영일수": int(s["일자"].nunique()), "제출건수": int(len(s)), "기간시작": s["일자"].min(), "기간끝": s["일자"].max(), "팀일당전체": float(s["수량"].sum() / s["팀일"].nunique())}])
save("summary_all", ag, src + ag_src)

# 방문 점포·일 미판매율: 5~10월은 폼즈 통합표(점포별수량 시트) 값 유지, 11월부터 앱 활동 기록(activity.json: 일자·팀·점포코드)으로 매일 계산
act_p = os.path.join(DST, "activity.json")
if os.path.exists(act_p):
    act = pd.DataFrame(dec(act_p)); act = act[act["점포코드"].notna() & (act["점포코드"].astype(str) != "")]
    act["팀"] = act["팀"].astype(str); act["월"] = act["일자"].str[:7]
    sd = act[act["월"] >= "2026-11"].drop_duplicates(["일자", "팀", "점포코드"])[["일자", "팀", "점포코드", "월"]]
    q = s[s["점포코드"].notna()].groupby(["일자", "팀", "점포코드"])["수량"].sum().rename("판매량").reset_index()
    sd = sd.merge(q, on=["일자", "팀", "점포코드"], how="left"); sd["판매량"] = sd["판매량"].fillna(0)
    tt = sd.groupby("월").agg(점포일=("점포코드", "size"), 미판매점포일=("판매량", lambda v: int((v == 0).sum())), 판매량=("판매량", "sum")).reset_index()
    tt = tt[tt["점포일"] >= 300]; tt["미판매율"] = tt["미판매점포일"] / tt["점포일"] * 100; tt["점포일당"] = tt["판매량"] / tt["점포일"]; tt["판매량"] = tt["판매량"].astype(int)
    tt["월"] = tt["월"].str[5:7].str.lstrip("0") + "월"; tt["기준"] = "앱 활동 기록"
    old_sd = pd.DataFrame(json.load(open(os.path.join(DST, "storeday_month.json"), encoding="utf-8"))["rows"])
    old_sd = old_sd[old_sd["월"].isin([f"{m}월" for m in range(4, 11)])]; old_sd["기준"] = "폼즈 통합표"
    sdm = pd.concat([old_sd, tt], ignore_index=True); sdm["_o"] = sdm["월"].str.rstrip("월").astype(int); sdm = sdm.sort_values("_o").drop(columns="_o")
    save("storeday_month", sdm, "5~10월 폼즈 통합표(점포별수량 시트) + 11월부터 activity.json(앱 활동 기록, 매일 갱신)")

# 점포 유지: 4~9월에 판매가 있던 점포를 그때의 판매일당 일평균으로 4등분하고, 10월 이후 같은 점포의 일평균을 본다 (두 기간 모두 판매가 있는 점포)
def per_store(a, b):
    x = s[(s["일자"] >= a) & (s["일자"] <= b) & s["점포코드"].astype(str).str.startswith("KA")].groupby("점포코드").agg(판매=("수량", "sum"), 일수=("일자", "nunique"))
    x = x[x["판매"] > 0]; return x["판매"] / x["일수"]
e_, l_ = per_store("2026-04-01", "2026-09-30"), per_store("2026-10-01", "2026-12-31")
both = e_.index.intersection(l_.index)
if len(both) >= 40:
    d = pd.DataFrame({"전": e_[both], "후": l_[both]}); d["구간"] = pd.qcut(d["전"], 4, labels=["하위 25%", "중하", "중상", "상위 25%"])
    ps = d.groupby("구간", observed=True).agg(점포수=("전", "size"), 전기일평균=("전", "mean"), 후기일평균=("후", "mean")).reset_index(); ps["구간"] = ps["구간"].astype(str)
    save("store_persistence", ps, src + " (4~9월과 10월 이후 둘 다 판매가 있는 점포, 일평균 = 판매 ÷ 판매일수)")

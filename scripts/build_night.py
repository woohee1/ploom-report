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
    if os.path.basename(f).startswith("~$"): continue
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

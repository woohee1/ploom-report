# 자동 갱신 절차 (클라우드 에이전트용)

이 저장소의 공개 페이지(docs/)는 11월 이후 집계를 구글 시트에서 다시 계산해 갱신한다.
4~10월 장기 집계(export2.py, validate.py 결과)는 고정이며 다시 돌리지 않는다.

## 1. 시트 내려받기

```
python scripts/fetch_sheets.py
```

- 환경 변수 `PLOOM_SHEET_URL`(앱스 스크립트 웹 앱 주소)과 `PLOOM_SHEET_KEY`로 시트 자료를 받아 `work/data/`에 sales.json, activity.json, sv.json, team_map.json을 만든다. 웹 앱 코드는 `scripts/sheet_api.gs`.
- 이 스크립트가 오류로 끝나면(환경 변수 없음, 키 불일치, 열 수 다름, 자료 비어 있음) **갱신을 중단**하고 출력된 사유를 그대로 보고한다. 구글 시트 연결 도구로 값을 손으로 옮겨 적지 않는다.
- 12월부터는 환경 변수 `PLOOM_SALES_TAB`에 새 탭 이름(예: `12월 세일즈 제출`)을 넣어야 한다.
- 12월부터 통합본·개편본이 새 파일이라 시트 ID도 환경 변수로 준다 (2026-12-02 적용):
  `PLOOM_SALES_TAB='12월 세일즈 제출'`, `PLOOM_SALES_ID='15vQVc-Q-fHVBXQK4rY6KpIE1FfTT7aPPVaU4xeSI_LY'`, `PLOOM_OPS_ID='1sHWeGxln2V9jcLUX5xZ-iA152Db5av6B4s0AerABHs0'`.
  11월 자료는 `ref/ops_2026-11/`(activity·sv·team_map + sales.json)에 보관본으로 두어 build.py 가 함께 읽는다. 달이 바뀌면 같은 방법으로 지난달 sales.json 을 `ref/ops_YYYY-MM/` 에 복사하고 `fetch_ops_month.py` 로 운영 자료를 보관한다.

## 2. 집계

```
pip install pandas openpyxl   # 없으면
python scripts/build.py
python scripts/export.py
python scripts/export_rows.py   # 탐색용 건 단위 자료 (docs/data/rows_*.json, team_day.json, activity.json)
python scripts/export.py
python scripts/publish.py "$(cat work/data/fetched_at.txt)"
```

`publish.py`는 work/data/out/dash*/ 의 JSON을 docs/data/ 로 옮긴다. dash2/dash3 폴더가 없으면(클라우드에서는 없음) 기존 docs/data/ 의 장기 집계 파일은 그대로 남는다.

## 3. 확인과 반영

- `docs/data/summary.json`의 판매대수가 0이 아니고, 직전 커밋 값보다 줄지 않았는지 확인한다. 줄었으면 중단하고 보고한다.
- `git add docs/data && git commit -m "자료 갱신 YYYY-MM-DD" && git push`
- work/ 와 ref/ 는 커밋하지 않는다(work/는 .gitignore에 있음).

## 지난달 운영 자료 보관본 (ref/ops_YYYY-MM/)
- 10월 이후(개편본 형식, 활동이동로그·SV개입_기록 탭 있음): `py -3 scripts/fetch_ops_month.py <시트 ID> <YYYY-MM>` → activity·sv·team_map.json
- 4~9월 옛 엑셀 파일(팀배정 탭만 쓸 수 있음): `py -3 scripts/import_ops_xlsx.py <엑셀 파일> <YYYY-MM>` → team_map.json 만 생성.
  4월 파일은 수퍼바이저 이름이 자리표시(SV1~SV5)라 쓰지 않는다.
- build.py·export_rows.py 가 이 폴더를 함께 읽어 그 달 판매에 수퍼바이저를 붙인다. 보관본을 바꾼 뒤에는 `py -3 scripts/export_rows.py --long` 으로 장기 자료를 다시 만든다.

## 작년 비교 자료 (docs/data/rows_prev.json)
- 작년 에이전트 세일즈 폼즈 엑셀(2024.12~2025.12)을 `py -3 scripts/import_last_year.py "<폼즈 엑셀 폴더>"` 로 올해 건 단위 자료와 같은 열로 바꿔 고정 파일로 둔다. 자동 갱신과 무관.
- 사이트의 "작년 비교" 메뉴(docs/explore3.js)가 이 파일을 읽어 올해 자료와 같은 달끼리 비교한다. 작년 파일이 더 생기면 같은 폴더에 넣고 다시 실행한다.

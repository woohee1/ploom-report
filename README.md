# 플룸 현장 판매 분석 페이지

깃허브 페이지로 공개되는 정적 보고서입니다. `docs/` 폴더가 그대로 웹사이트가 됩니다.

- `docs/index.html` — 보고서 페이지 (d3로 그래프를 그림)
- `docs/data/*.json` — 집계 결과 (행만 담김). 페이지가 열릴 때 읽어 옵니다.
- `docs/data/updated.json` — 자료 기준 시각. 페이지 맨 위에 표시됩니다.
- `scripts/` — 집계 스크립트 (파이썬 3, 판다스, openpyxl)
- `work/` — 원본 시트 덤프와 중간 파일. **깃에 올리지 않습니다** (점포·에이전트 개인정보 포함).

## 갱신 순서

1. 구글 시트를 `work/data/sales.json`, `activity.json`, `team_map.json` 등으로 내려받습니다. 앱스 스크립트 웹 앱(`scripts/sheet_api.gs`)이 설치되어 있으면 `py -3 scripts/fetch_sheets.py`로 자동 내려받기가 됩니다(환경 변수 PLOOM_SHEET_URL, PLOOM_SHEET_KEY 필요). 매일 아침 8시 클라우드 예약 작업이 같은 절차(`scripts/REFRESH.md`)를 돌립니다.
2. 집계를 돌립니다.
   ```
   py -3 scripts/build.py        # 11월 시트 → 중간 CSV
   py -3 scripts/export.py       # 11월 상세 집계
   py -3 scripts/export_rows.py  # 탐색용 건 단위 자료 (필터·팀 상세·점포 상세)
   py -3 scripts/export2.py      # 4월~ 장기 집계 (폼즈 자료 필요)
   py -3 scripts/validate.py     # 추천 목록 검증
   py -3 scripts/publish.py "2026-11-18 08:00"
   ```
3. 커밋하고 올리면 몇 분 안에 페이지가 바뀝니다.
   ```
   git add docs/data; git commit -m "자료 갱신"; git push
   ```

과거분(4~10월)은 바뀌지 않으므로 평소에는 1·2단계 중 11월 부분(build, export, publish)만 돌리면 됩니다.

## 야간 활동 탭 (2026-12-08 추가)
야간 세일즈 전체 관리 파일(`Ploom N월 야간 세일즈.xlsx`, 탭 야간_전체판매·야간_활동이동로그)을 `work/night/`에 넣고 `py -3 scripts/build_night.py`를 돌리면 `docs/data/night_sales.json`·`night_log.json`이 만들어진다. 화면은 `docs/explore4.js`(메뉴 "야간 활동", 달·인력사 선택)에서 바로 집계한다. 같은 폴더에 야간 방문 계획표(`*Visit Plan*.xlsx`, 탭 "N월 야간 세일즈 스케줄")를 두면 계획 점포 대비 실제(`night_plan.json`)도 만든다. 같은 스크립트가 공식 사이트 저장소의 `ploom-official/docs/data/stores.json`(보고용 진행 완료 점포, 환경 변수 PLOOM_OFFICIAL_STORES로 바꿀 수 있음)을 읽어 주간·야간 같은 점포 비교 `night_cmp.json`도 만든다. 갱신 때는 같은 이름 파일을 덮어쓰고 다시 돌린 뒤 커밋·푸시.

## 점포 등급 탭 (2026-12-08 추가)
`py -3 scripts/build_grade.py` 가 공식 사이트 저장소의 `ploom-official/docs/data/stores.json`(보고용 진행 완료 점포, 판매 0 방문 포함, 2026년 주간)과 프로젝트 폴더 `stores.json`(점포 마스터, 주소)을 읽어 `docs/data/store_grade.json`(점포별)·`store_grade_summary.json`(등급 요약·10월 전후 검증·시군구·브랜드·구분)을 만든다. 화면은 `docs/explore5.js`(메뉴 "점포 등급"). 규칙은 스크립트의 grade_of() 한 곳에 있다. 보고용 리포트를 공식 사이트에 반영한 뒤 다시 돌리면 갱신된다.

## 야간 자동 갱신 (2026-12-08)
깃허브 액션(매일 08:00)이 `fetch_sheets.py`로 야간 전체 관리 시트(`PLOOM_NIGHT_ID` 변수, 탭 야간_전체판매·야간_활동이동로그)도 받아 `build_night.py`·`build_grade.py`까지 돌린다. 웹 앱(`scripts/sheet_api.gs`)에 `night_id` 파라미터가 있어야 하므로 코드를 바꾼 뒤 새 버전으로 배포해야 한다. 지난 달 야간·계획표는 `ref/night/`에 보관본(JSON)으로 두어 클라우드에서도 합쳐진다. 점포 주소 보관본은 `ref/store_master.json`. 달이 바뀌면 저장소 변수 PLOOM_SALES_TAB·PLOOM_SALES_ID·PLOOM_OPS_ID·PLOOM_NIGHT_ID를 새 달 값으로 바꾼다.

### 내년 설계 (시군구 조합 · 에이전트 생애 곡선)
`py -3 scripts/build_plan.py` 가 `docs/data/plan_region.json`(시군구별 등급 분포·점포일당·A·B 점포 일당·10월 이후 일당·팀일당·하루 팀 수·야간 일당)과 `plan_agent.json`(에이전트별 활동일·판매·첫 10일/이후 일당·상태, 활동일 차수별 곡선, 활동일수 분포, 월별 신규 비중, 인력사별 유지율, 이탈 신호)을 만든다. 화면은 `docs/explore6.js`(메뉴 "내년 설계"): 팀 수·팀당 A·B 점포 수·기준을 바꾸면 시군구 조합을 그 자리에서 다시 고른다. 에이전트 활동일은 "판매가 1건 이상 있던 날"(폼즈 자료엔 판매 0인 날의 에이전트가 없음). 달별 에이전트·일 보관본은 `ref/agent_days/<달>.json`이며, 폼즈 통합표(`work/data/out/long_sales_enriched.csv`)가 있으면 시트 집계 달 이전을, 웹 앱 원자료(`ref/ops_<달>/sales.json`, `work/data/sales.json`)가 있으면 그 달을 다시 만든다. 액션에서도 돌아간다.

# buyers 정제 전·후 비교 (dq_report)

- 입력: `data/checkpoints/d2_start.xlsx` 시트 `buyers` (읽기만) · `workbench/day2/data/fx_krw_daily.csv`
- 출력: `workbench/day2/outputs/d2_buyers_clean.csv` — 150행 × 25열, 첫 열 `buyer_id`, 마지막 열 `late_30d`
- 규칙: `workbench/day2/rules/정제규칙.md` 1–7칸 · 코드: `scripts/clean_buyers.py`
- 기준일: 2026-08-31

## 1. 요약

| 항목 | 전 | 후 |
|---|---|---|
| 행 수 | 150 | 150 |
| 열 수 | 28 | 25 |
| 통화 표기 종류 | 9 | 4 |
| 숫자 열 속 문자 값(ar_balance + 에이징) | 13 | 0 |
| oecd_crc의 `"-"` | 57 | 0 |
| 단위 오류 의심(unit_flag=1) | - | 1 |
| 재무 결측 바이어(fin_missing=1) | - | 47 |
| 자본잠식(neg_equity=1) | - | 2 |

## 2. 통화 (1칸)

| ccy_clean | 원천 표기 | 건수 |
|---|---|---|
| CNY | CNY | 5 |
| CNY | RMB | 2 |
| EUR | EUR | 18 |
| EUR | euro | 5 |
| JPY | JPY | 8 |
| JPY | yen | 2 |
| USD | US$ | 15 |
| USD | USD | 81 |
| USD | usd | 14 |

## 3. 숫자 변환 (2칸)

열별 문자 값 수(전 → 후 0): `ar_balance` 9 · `ar_current` 2 · `ar_1_30` 2 · `ar_31_60` 0 · `ar_61_90` 0 · `ar_91p` 0

| buyer_id | 원천 | amt_num |
|---|---|---|
| B005 | `' 195900 '` | 195,900 |
| B009 | `'CNY 317,000'` | 317,000 |
| B015 | `'7,680'` | 7,680 |
| B029 | `60187.68` | 60,187.68 |
| B034 | `'200,520'` | 200,520 |
| B043 | `'155,200 CNY'` | 155,200 |
| B083 | `'2,200'` | 2,200 |
| B086 | `'EUR 143,620'` | 143,620 |
| B114 | `' 1458000 '` | 1,458,000 |
| B141 | `'47.0k'` | 47,000 |

변환 뒤 구간 합 ≠ 잔액(차이 > 0.5):

| buyer_id | amt_num | aging_sum |
|---|---|---|
| B141 | 47,000 | 47,030 |

→ B141 `47.0k`는 반올림 표기라 30 차이가 남는다. 잔액은 원천 표기대로 47,000을 두고, 에이징 비중은 구간 합(47,030)을 분모로 계산했다(**확인 필요**).

## 4. 단위 의심 (4칸)

판정: USD 환산 잔액 > 신용한도 × 10 → `unit_flag`=1, `amt_num` ÷ 1,000

| buyer_id | 원천 | 변환 | USD환산(보정 전) | 한도 | 배율 | 보정 후 |
|---|---|---|---|---|---|---|
| B072 | 8320000 | 8,320,000 | 9,665,368 | 10,000 | 966.54 | 8,320 |

## 5. 재무 결측 · 자본잠식 (3칸 · 5칸)

`fin_missing`=1: **47개사** (유동자산·유동부채·총부채·자기자본·매출 중 하나라도 빈칸)

| 비율 열 | 계산식 | 채우기 전 빈칸 | 중위수(대체 전 150행) | 채운 수 | 채운 뒤 빈칸 |
|---|---|---|---|---|---|
| current_ratio | 유동자산 ÷ 유동부채 | 39 | 1.4218 | 39 | 0 |
| debt_to_equity | 총부채 ÷ 자기자본(자기자본 ≤ 0이면 빈칸) | 36 | 1.4579 | 34 | 2 |
| dso_buyer | 매출채권 ÷ 매출 × 365 | 39 | 66.4395 | 39 | 0 |
| op_margin | 영업이익 ÷ 매출 | 37 | 0.0654 | 37 | 0 |

자본잠식: B013, B048 — `debt_to_equity` 빈칸 유지

## 6. 국가위험 (6칸)

| 원천 oecd_crc | country_risk | crc_unclassified | 건수 |
|---|---|---|---|
| - | 0 | 1 | 57 |
| 2 | 2 | 0 | 35 |
| 3 | 3 | 0 | 40 |
| 4 | 4 | 0 | 4 |
| 5 | 5 | 0 | 7 |
| 6 | 6 | 0 | 7 |

## 7. 환율 (7칸)

- USD 환산: `amt_num × (KRW/원통화) ÷ 1368.25` (fx_at_ref 2026-08-31, 엔화 = JPY100 ÷ 100)
- `fx_chg_30d_lag30` = 2026-07-31 값 ÷ 2026-07-02 값 − 1 (30일 전 2026-08-01 · 60일 전 2026-07-02, 값이 없으면 직전 관측일)

| 통화 | KRW/1단위 | fx_chg_30d(fx_at_ref) | 교차확인(csv) | fx_chg_30d_lag30 |
|---|---|---|---|---|
| USD | 1,368.25 | -0.0477 | -0.0477 | -0.0658 |
| EUR | 1,589.5 | -0.0396 | -0.0396 | -0.06 |
| CNY | 203.62 | -0.0433 | -0.0433 | -0.0606 |
| JPY | 8.5655 | -0.0512 | -0.0512 | -0.0556 |

## 8. 결과 열 빈칸 (후)

| 열 | 빈칸 |
|---|---|
| pct_current | 51 |
| pct_ar_31p | 51 |
| pct_91plus | 51 |
| avg_days_late | 11 |
| late_ratio | 11 |
| dpd_trend | 55 |
| dispute_ratio | 11 |
| debt_to_equity | 2 |

남은 빈칸은 정의상 계산할 수 없는 값이다: 잔액 0(에이징 비중), 인보이스 0건(late_ratio · dispute_ratio · avg_days_late), 최근/직전 3개월 DPD 중 한쪽 없음(dpd_trend), 자본잠식(debt_to_equity). 규칙에 채우기 지시가 없어 채우지 않았다.

## 9. 원천 타입 (전)

| 열 | 타입 | 결측 |
|---|---|---|
| buyer_id | str 150 | 0 |
| country_code | str 150 | 0 |
| region | str 150 | 0 |
| payment_method | str 150 | 0 |
| oecd_crc | int 93 + str 57 | 0 |
| currency | str 150 | 0 |
| ar_balance | int 140 + str 9 + float 1 | 0 |
| ar_current | int 148 + str 2 | 0 |
| ar_1_30 | int 148 + str 2 | 0 |
| ar_31_60 | int 149 + float 1 | 0 |
| ar_61_90 | int 150 | 0 |
| ar_91p | int 150 | 0 |
| max_dpd | int 150 | 0 |
| avg_days_late_12m | int 92 + float 47 | 11 |
| invoices_12m | int 150 | 0 |
| late_invoices_12m | int 150 | 0 |
| dispute_cnt_12m | int 150 | 0 |
| avg_dpd_last3m | int 80 + float 37 | 33 |
| avg_dpd_prev3m | int 74 + float 34 | 42 |
| current_assets | int 132 | 18 |
| current_liabilities | int 111 | 39 |
| total_liabilities | int 132 | 18 |
| equity | int 116 | 34 |
| accounts_receivable | int 111 | 39 |
| revenue | int 132 | 18 |
| operating_income | int 113 | 37 |
| credit_limit_usd | int 150 | 0 |
| late_30d | int 150 | 0 |

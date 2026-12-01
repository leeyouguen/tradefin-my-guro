"""2일차: buyers 시트 정제 — workbench/day2/rules/정제규칙.md 1–7칸을 그대로 옮긴 스크립트.

원본(data/checkpoints/d2_start.xlsx)은 읽기만 한다.
출력: workbench/day2/outputs/d2_buyers_clean.csv · workbench/day2/outputs/dq_report.md
실행: uv run python scripts/clean_buyers.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

SRC = Path("data/checkpoints/d2_start.xlsx")
FX_DAILY = Path("workbench/day2/data/fx_krw_daily.csv")
OUT_DIR = Path("workbench/day2/outputs")
OUT_CSV = OUT_DIR / "d2_buyers_clean.csv"
OUT_MD = OUT_DIR / "dq_report.md"

REF_DATE = pd.Timestamp("2026-08-31")
AGING = ["ar_current", "ar_1_30", "ar_31_60", "ar_61_90", "ar_91p"]
FIN_KEY = ["current_assets", "current_liabilities", "total_liabilities", "equity", "revenue"]  # 3칸 fin_missing 정의
FIN_ALL = FIN_KEY + ["accounts_receivable", "operating_income"]
RATIOS = ["current_ratio", "debt_to_equity", "dso_buyer", "op_margin"]
UNIT_MULT = 10       # 4칸: 잔액 > 한도 × 10
UNIT_DIV = 1_000     # 4칸: ÷1,000

# 1칸: 통화 표기 → 4종
MAP_CCY = {"USD": "USD", "usd": "USD", "US$": "USD",
           "EUR": "EUR", "euro": "EUR",
           "JPY": "JPY", "yen": "JPY",
           "CNY": "CNY", "RMB": "CNY"}
FX_DAILY_COL = {"USD": "usd_krw", "EUR": "eur_krw", "CNY": "cny_krw", "JPY": "jpy100_krw"}

OUT_COLS = ["buyer_id", "payment_method", "ccy_clean", "amt_num", "ar_balance_usd",
            "pct_current", "pct_ar_31p", "pct_91plus", "max_dpd", "avg_days_late",
            "late_ratio", "dpd_trend", "dispute_ratio", "current_ratio", "debt_to_equity",
            "dso_buyer", "op_margin", "fin_missing", "neg_equity", "country_risk",
            "crc_unclassified", "unit_flag", "fx_chg_30d", "fx_chg_30d_lag30", "late_30d"]


def to_number(v):
    """2칸: 공백·콤마·통화 글자 제거, k = ×1,000. 숫자는 그대로."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan
    if not isinstance(v, str):
        return float(v)
    s = v.strip()
    mult = 1_000 if s.lower().endswith("k") else 1
    s = re.sub(r"[^0-9.\-]", "", s)
    if s in ("", "-", "."):
        raise ValueError(f"숫자로 바꿀 수 없는 값: {v!r} — 정제규칙 2칸에 기록 후 처리")
    return float(s) * mult


def safe_div(a, b):
    """분모가 0 또는 빈칸이면 빈칸."""
    b = b.where(b != 0)
    return a / b


def type_summary(s):
    t = s.dropna().map(lambda v: type(v).__name__).value_counts()
    return " + ".join(f"{k} {v}" for k, v in t.items()) or "-"


# ── 읽기(원본은 읽기만) ─────────────────────────────────────────
raw = pd.read_excel(SRC, sheet_name="buyers", dtype=object)
fx_ref = pd.read_excel(SRC, sheet_name="fx_at_ref")
fx_daily = pd.read_csv(FX_DAILY, parse_dates=["date"]).sort_values("date")
assert len(raw) == 150 and raw.buyer_id.is_unique, "입력이 150개사 고유 ID가 아님"

b = pd.DataFrame({"buyer_id": raw.buyer_id, "payment_method": raw.payment_method})

# ── 1칸 통화 ──────────────────────────────────────────────────
b["ccy_clean"] = raw.currency.map(MAP_CCY)
unmapped = raw.loc[b.ccy_clean.isna(), "currency"].unique().tolist()
assert not unmapped, f"매핑 없는 통화 표기: {unmapped}"

# ── 2칸 숫자 변환 ─────────────────────────────────────────────
bal_raw = raw.ar_balance.map(to_number)
aging = pd.DataFrame({c: raw[c].map(to_number) for c in AGING})
aging_sum = aging.sum(axis=1)

# ── 7칸 환율 (기준일 2026-08-31, 엔화는 100엔 단위) ────────────
ref = fx_ref[pd.to_datetime(fx_ref.ref_date) == REF_DATE].copy()
ref["ccy4"] = ref.ccy.str.replace("JPY100", "JPY")
ref["krw_per_1"] = ref.krw_close / np.where(ref.ccy == "JPY100", 100, 1)
krw_per = ref.set_index("ccy4").krw_per_1
chg30 = ref.set_index("ccy4").chg_30d
usd_krw = krw_per["USD"]


def fx_on_or_before(day):
    """그날 값이 없으면 직전 관측일 값."""
    row = fx_daily[fx_daily.date <= day].iloc[-1]
    return row


d30, d60 = REF_DATE - pd.Timedelta(days=30), REF_DATE - pd.Timedelta(days=60)
r30, r60, r0 = fx_on_or_before(d30), fx_on_or_before(d60), fx_on_or_before(REF_DATE)
lag30 = {c: r30[col] / r60[col] - 1 for c, col in FX_DAILY_COL.items()}
chk30 = {c: r0[col] / r30[col] - 1 for c, col in FX_DAILY_COL.items()}  # fx_at_ref chg_30d 교차 확인용

to_usd = b.ccy_clean.map(krw_per) / usd_krw

# ── 4칸 단위 의심 ─────────────────────────────────────────────
limit = raw.credit_limit_usd.astype(float)
usd_before = bal_raw * to_usd
b["unit_flag"] = (usd_before > limit * UNIT_MULT).astype(int)
b["amt_num"] = np.where(b.unit_flag == 1, bal_raw / UNIT_DIV, bal_raw)
b["ar_balance_usd"] = (b.amt_num * to_usd).round(2)

# 에이징 비중: 분모는 구간 합(= 잔액). 잔액 0이면 빈칸(사전).
den = aging_sum.where(aging_sum > 0)
b["pct_current"] = (aging.ar_current / den).round(4)
b["pct_ar_31p"] = ((aging.ar_31_60 + aging.ar_61_90 + aging.ar_91p) / den).round(4)
b["pct_91plus"] = (aging.ar_91p / den).round(4)

# 행태 지표
num = {c: pd.to_numeric(raw[c]) for c in ["max_dpd", "avg_days_late_12m", "invoices_12m", "late_invoices_12m",
                                         "dispute_cnt_12m", "avg_dpd_last3m", "avg_dpd_prev3m"]}
b["max_dpd"] = num["max_dpd"].astype(int)
b["avg_days_late"] = num["avg_days_late_12m"]
b["late_ratio"] = safe_div(num["late_invoices_12m"], num["invoices_12m"]).round(4)
b["dpd_trend"] = (num["avg_dpd_last3m"] - num["avg_dpd_prev3m"]).round(1)
b["dispute_ratio"] = safe_div(num["dispute_cnt_12m"], num["invoices_12m"]).round(4)

# ── 3칸·5칸 재무비율 ──────────────────────────────────────────
fin = raw[FIN_ALL].apply(pd.to_numeric)
b["fin_missing"] = fin[FIN_KEY].isna().any(axis=1).astype(int)
b["neg_equity"] = (fin.equity <= 0).astype(int)  # 빈칸은 0(판단 불가 → 3칸 결측으로 처리)

ratios = pd.DataFrame({
    "current_ratio": safe_div(fin.current_assets, fin.current_liabilities),
    "debt_to_equity": safe_div(fin.total_liabilities, fin.equity.where(fin.equity > 0)),  # 5칸: 자본잠식은 빈칸
    "dso_buyer": safe_div(fin.accounts_receivable, fin.revenue) * 365,
    "op_margin": safe_div(fin.operating_income, fin.revenue),
})
na_before = ratios.isna().sum()
medians = ratios.median()  # 대체 전 150행 기준(자본잠식 빈칸은 분포에 들어가지 않음)
filled = {}
for c in RATIOS:
    fill_mask = ratios[c].isna()
    if c == "debt_to_equity":
        fill_mask &= b.neg_equity == 0  # 자본잠식 빈칸은 그대로
    filled[c] = int(fill_mask.sum())
    ratios.loc[fill_mask, c] = medians[c]
for c in RATIOS:
    b[c] = ratios[c].round(4)

# ── 6칸 국가위험 ──────────────────────────────────────────────
crc_str = raw.oecd_crc.astype(str).str.strip()
unclass = crc_str.isin(["-", "", "nan", "None"])
b["crc_unclassified"] = unclass.astype(int)
b["country_risk"] = pd.to_numeric(crc_str.where(~unclass, "0")).astype(int)

# ── 7칸 환율 변화 ─────────────────────────────────────────────
b["fx_chg_30d"] = b.ccy_clean.map(chg30)
b["fx_chg_30d_lag30"] = b.ccy_clean.map(lag30).round(4)

b["late_30d"] = pd.to_numeric(raw.late_30d).astype(int)
b = b[OUT_COLS]

# ── 검증 ──────────────────────────────────────────────────────
assert len(b) == 150 and list(b.columns) == OUT_COLS
assert b.columns[0] == "buyer_id" and b.columns[-1] == "late_30d"
assert b.buyer_id.is_unique and b.ccy_clean.isin(MAP_CCY.values()).all()
assert (b.amt_num - aging_sum).abs().max() <= 30 + 1e-6, "구간 합과 잔액 차이가 30 초과"
assert not b.loc[b.neg_equity == 1, "debt_to_equity"].notna().any()

OUT_DIR.mkdir(parents=True, exist_ok=True)
b.to_csv(OUT_CSV, index=False, encoding="utf-8")

# ── 전·후 비교 보고서 ─────────────────────────────────────────
before_types = {c: type_summary(raw[c]) for c in raw.columns}
str_in_num = {c: int(raw[c].map(lambda v: isinstance(v, str)).sum()) for c in ["ar_balance"] + AGING}
diff_rows = b.loc[(b.amt_num - aging_sum).abs() > 0.5, ["buyer_id", "amt_num"]].assign(aging_sum=aging_sum)
unit_rows = pd.DataFrame({"buyer_id": raw.buyer_id, "원천": raw.ar_balance, "변환": bal_raw,
                          "USD환산(보정 전)": usd_before.round(0), "한도": limit,
                          "배율": (usd_before / limit).round(2), "보정 후": b.amt_num})[b.unit_flag == 1]


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else f"{v:,.4f}".rstrip("0").rstrip(".")
                                     if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


miss_after = b.isna().sum()
L = []
L.append("# buyers 정제 전·후 비교 (dq_report)\n")
L.append(f"- 입력: `{SRC.as_posix()}` 시트 `buyers` (읽기만) · `{FX_DAILY.as_posix()}`")
L.append(f"- 출력: `{OUT_CSV.as_posix()}` — {len(b)}행 × {len(b.columns)}열, 첫 열 `buyer_id`, 마지막 열 `late_30d`")
L.append("- 규칙: `workbench/day2/rules/정제규칙.md` 1–7칸 · 코드: `scripts/clean_buyers.py`")
L.append(f"- 기준일: {REF_DATE.date()}\n")

L.append("## 1. 요약\n")
L.append(md_table(pd.DataFrame([
    ["행 수", len(raw), len(b)],
    ["열 수", raw.shape[1], b.shape[1]],
    ["통화 표기 종류", raw.currency.nunique(), b.ccy_clean.nunique()],
    ["숫자 열 속 문자 값(ar_balance + 에이징)", sum(str_in_num.values()), 0],
    ["oecd_crc의 `\"-\"`", int(unclass.sum()), 0],
    ["단위 오류 의심(unit_flag=1)", "-", int(b.unit_flag.sum())],
    ["재무 결측 바이어(fin_missing=1)", "-", int(b.fin_missing.sum())],
    ["자본잠식(neg_equity=1)", "-", int(b.neg_equity.sum())],
], columns=["항목", "전", "후"])))

L.append("\n## 2. 통화 (1칸)\n")
L.append(md_table(raw.assign(ccy_clean=b.ccy_clean).groupby(["ccy_clean", "currency"]).size()
                  .reset_index(name="건수").rename(columns={"currency": "원천 표기"})))

L.append("\n## 3. 숫자 변환 (2칸)\n")
L.append("열별 문자 값 수(전 → 후 0): " + " · ".join(f"`{k}` {v}" for k, v in str_in_num.items()) + "\n")
conv = raw.loc[raw.ar_balance.map(lambda v: not isinstance(v, int)), ["buyer_id", "ar_balance"]].copy()
conv["amt_num"] = b.loc[conv.index, "amt_num"]
conv["ar_balance"] = conv.ar_balance.map(lambda v: f"`{v!r}`")
L.append(md_table(conv.rename(columns={"ar_balance": "원천"})))
L.append("\n변환 뒤 구간 합 ≠ 잔액(차이 > 0.5):\n")
L.append(md_table(diff_rows))
L.append("\n→ B141 `47.0k`는 반올림 표기라 30 차이가 남는다. 잔액은 원천 표기대로 47,000을 두고, 에이징 비중은 구간 합(47,030)을 분모로 계산했다(**확인 필요**).")

L.append("\n## 4. 단위 의심 (4칸)\n")
L.append(f"판정: USD 환산 잔액 > 신용한도 × {UNIT_MULT} → `unit_flag`=1, `amt_num` ÷ {UNIT_DIV:,}\n")
L.append(md_table(unit_rows))

L.append("\n## 5. 재무 결측 · 자본잠식 (3칸 · 5칸)\n")
L.append(f"`fin_missing`=1: **{int(b.fin_missing.sum())}개사** (유동자산·유동부채·총부채·자기자본·매출 중 하나라도 빈칸)\n")
L.append(md_table(pd.DataFrame({
    "비율 열": RATIOS,
    "계산식": ["유동자산 ÷ 유동부채", "총부채 ÷ 자기자본(자기자본 ≤ 0이면 빈칸)", "매출채권 ÷ 매출 × 365", "영업이익 ÷ 매출"],
    "채우기 전 빈칸": [int(na_before[c]) for c in RATIOS],
    "중위수(대체 전 150행)": [round(medians[c], 4) for c in RATIOS],
    "채운 수": [filled[c] for c in RATIOS],
    "채운 뒤 빈칸": [int(miss_after[c]) for c in RATIOS],
})))
L.append(f"\n자본잠식: {', '.join(b.loc[b.neg_equity == 1, 'buyer_id'])} — `debt_to_equity` 빈칸 유지")

L.append("\n## 6. 국가위험 (6칸)\n")
L.append(md_table(pd.DataFrame({"원천 oecd_crc": crc_str, "country_risk": b.country_risk,
                                "crc_unclassified": b.crc_unclassified})
                  .value_counts().reset_index(name="건수").sort_values("country_risk")))

L.append("\n## 7. 환율 (7칸)\n")
L.append(f"- USD 환산: `amt_num × (KRW/원통화) ÷ {usd_krw}` (fx_at_ref {REF_DATE.date()}, 엔화 = JPY100 ÷ 100)")
L.append(f"- `fx_chg_30d_lag30` = {r30.date.date()} 값 ÷ {r60.date.date()} 값 − 1 "
         f"(30일 전 {d30.date()} · 60일 전 {d60.date()}, 값이 없으면 직전 관측일)\n")
L.append(md_table(pd.DataFrame({
    "통화": list(FX_DAILY_COL),
    "KRW/1단위": [round(krw_per[c], 4) for c in FX_DAILY_COL],
    "fx_chg_30d(fx_at_ref)": [chg30[c] for c in FX_DAILY_COL],
    "교차확인(csv)": [round(chk30[c], 4) for c in FX_DAILY_COL],
    "fx_chg_30d_lag30": [round(lag30[c], 4) for c in FX_DAILY_COL],
})))

L.append("\n## 8. 결과 열 빈칸 (후)\n")
L.append(md_table(pd.DataFrame({"열": miss_after.index, "빈칸": miss_after.values})[miss_after.values > 0]))
L.append("\n남은 빈칸은 정의상 계산할 수 없는 값이다: 잔액 0(에이징 비중), 인보이스 0건(late_ratio · dispute_ratio · avg_days_late), "
         "최근/직전 3개월 DPD 중 한쪽 없음(dpd_trend), 자본잠식(debt_to_equity). 규칙에 채우기 지시가 없어 채우지 않았다.")

L.append("\n## 9. 원천 타입 (전)\n")
L.append(md_table(pd.DataFrame({"열": list(before_types), "타입": list(before_types.values()),
                                "결측": [int(raw[c].isna().sum()) for c in raw.columns]})))

OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"saved: {OUT_CSV} {b.shape} · {OUT_MD}")
print(f"fin_missing={int(b.fin_missing.sum())} unit_flag={b.loc[b.unit_flag == 1, 'buyer_id'].tolist()} "
      f"neg_equity={b.loc[b.neg_equity == 1, 'buyer_id'].tolist()}")
print("medians:", {c: round(medians[c], 4) for c in RATIOS})
print("fx_chg_30d vs csv:", {c: (chg30[c], round(chk30[c], 4)) for c in FX_DAILY_COL})

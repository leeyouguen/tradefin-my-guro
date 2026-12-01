"""2일차: d2_start.xlsx buyers 시트 진단(읽기 전용).

원본은 수정하지 않는다. 결과 문서: workbench/day2/outputs/buyers_진단.md
실행: uv run python scripts/d2_buyers_diagnose.py
"""
import re
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

SRC = "data/checkpoints/d2_start.xlsx"
REF_DATE = "2026-08-31"
AGING = ["ar_current", "ar_1_30", "ar_31_60", "ar_61_90", "ar_91p"]
FIN = ["current_assets", "current_liabilities", "total_liabilities", "equity",
       "accounts_receivable", "revenue", "operating_income"]
CCY = {"USD": "USD", "usd": "USD", "US$": "USD", "EUR": "EUR", "euro": "EUR",
       "JPY": "JPY", "yen": "JPY", "CNY": "CNY", "RMB": "CNY"}


def to_num(v):
    """진단용 변환: 공백·콤마·통화 글자 제거, k = ×1000."""
    if not isinstance(v, str):
        return float(v)
    s = v.strip()
    mult = 1000 if s.lower().endswith("k") else 1
    s = re.sub(r"[A-Za-z$,\s]", "", s)
    return float(s) * mult


df = pd.read_excel(SRC, sheet_name="buyers", dtype=object)
print(f"shape: {df.shape}")

# 1) 열별 타입·결측·고유값
rows = []
for c in df.columns:
    s = df[c]
    types = s.dropna().map(lambda v: type(v).__name__).value_counts().to_dict()
    rows.append({"열": c, "타입": types, "결측": int(s.isna().sum()), "고유": s.nunique()})
print(pd.DataFrame(rows).to_string(index=False))

# 2) 숫자 열 속 문자/소수 값
for c in ["ar_balance"] + AGING:
    odd = df.loc[df[c].map(lambda v: not isinstance(v, int)), ["buyer_id", c]]
    if len(odd):
        print(f"\n[{c}] 정수가 아닌 값\n{odd.to_string(index=False)}")

n = df.copy()
for c in ["ar_balance"] + AGING:
    n[c] = df[c].map(to_num)

# 3) 구간 합 = 잔액
aging_sum = n[AGING].sum(axis=1)
mis = n.loc[(n.ar_balance - aging_sum).abs() > 0.5, ["buyer_id", "ar_balance"]]
print(f"\n구간 합 불일치\n{mis.assign(aging_sum=aging_sum[mis.index]).to_string(index=False)}")

# 4) 단위 의심: USD 환산 잔액 / 신용한도 (기준일 환율)
fx = pd.read_excel(SRC, sheet_name="fx_at_ref")
fx = fx[fx.ref_date.astype(str).str[:10] == REF_DATE]
krw = {r.ccy.replace("JPY100", "JPY"): r.krw_close / (100 if r.ccy == "JPY100" else 1)
       for r in fx.itertuples()}
usd = n.ar_balance * df.currency.map(CCY).map(krw) / krw["USD"]
ratio = usd / df.credit_limit_usd.astype(float)
print("\n잔액/한도 > 3배\n" + df.assign(usd=usd.round(0), ratio=ratio.round(2))
      .loc[ratio > 3, ["buyer_id", "currency", "ar_balance", "usd", "credit_limit_usd", "ratio"]]
      .to_string(index=False))

# 5) 재무 결측 · 국가위험
miss = df[FIN].isna()
print(f"\n재무 전부 결측: {df.loc[miss.all(axis=1), 'buyer_id'].tolist()}")
print(f"재무 일부 결측: {int((miss.any(axis=1) & ~miss.all(axis=1)).sum())}개사")
crc = pd.to_numeric(df.oecd_crc, errors="coerce").fillna(0)
print(pd.crosstab(crc >= 3, miss.any(axis=1), rownames=["CRC>=3"], colnames=["재무결측"]))
print(f"\n음수 자본\n{df.loc[pd.to_numeric(df.equity) < 0, ['buyer_id', 'equity']].to_string(index=False)}")

# 6) 표기 종류
for c in ["currency", "oecd_crc", "payment_method"]:
    print(f"\n[{c}] {df[c].astype(str).value_counts().to_dict()}")

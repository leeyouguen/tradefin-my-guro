"""1일차: 바이어 원천 데이터(d1_buyers_raw.xlsx) 품질 진단 — 읽기 전용.

원본은 수정하지 않는다. 값을 고치는 코드는 없다(정제는 2일차).
실행: uv run python scripts/d1_quality_check.py
"""
import re
from collections import Counter

import pandas as pd

SRC = "data/day1/d1_buyers_raw.xlsx"
DICT = "data/data_dictionary.xlsx"
REF_DATE = pd.Timestamp("2026-09-30")  # readme 기준일

df = pd.read_excel(SRC, sheet_name="buyers", dtype=object)
print(f"행 {len(df)} · 열 {df.shape[1]}")

NUM_COLS = ["ar_balance", "max_dpd_days", "overdue_amount", "pay_score", "oecd_crc",
            "revenue_usd_fy2025", "current_ratio_fy2025", "debt_to_equity_fy2025",
            "dso_fy2025", "op_margin_fy2025"]


def is_blank(x):
    return x is None or (isinstance(x, float) and pd.isna(x)) or (isinstance(x, str) and x.strip() == "")


# ── 1) 열별 프로파일 ─────────────────────────────────────────
print("\n## 열별 프로파일")
for c in df.columns:
    s = df[c]
    types = Counter(type(v).__name__ for v in s if not is_blank(v))
    n_null = sum(is_blank(v) for v in s)
    n_ws = sum(isinstance(v, str) and v != v.strip() for v in s)
    print(f"- {c}: 유형={dict(types)} 결측={n_null} 앞뒤공백={n_ws}")

# ── 2) 중복 ──────────────────────────────────────────────────
print("\n## 중복")
full_dup = df[df.duplicated(keep=False)]
print("완전 중복 행(엑셀 행번호=index+2):", [(i + 2, r.buyer_id) for i, r in full_dup.iterrows()])
id_dup = df[df.duplicated("buyer_id", keep=False)].sort_values("buyer_id")
for bid, g in id_dup.groupby("buyer_id"):
    diff = [c for c in df.columns if g[c].astype(str).nunique() > 1]
    print(f"buyer_id {bid}: 엑셀행 {[i + 2 for i in g.index]} 다른 열={diff}")
    for c in diff:
        print("    ", c, list(g[c]))
name_dup = df[df.duplicated("buyer_name", keep=False)]
print("buyer_name 중복:", [(i + 2, r.buyer_id, r.buyer_name) for i, r in name_dup.iterrows()])
norm = df["buyer_name"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
nd = df[norm.duplicated(keep=False)]
print("이름 정규화(소문자·기호 제거) 후 중복:", [(i + 2, r.buyer_id, r.buyer_name) for i, r in nd.iterrows()])

# ── 3) 숫자처럼 보이는 글자(숫자 열에 들어간 문자열) ───────────
print("\n## 숫자 열의 문자열 값")
for c in NUM_COLS:
    for i, v in df[c].items():
        if isinstance(v, str):
            print(f"  {c} | 엑셀행 {i + 2} | {df.at[i, 'buyer_id']} | {v!r} | 통화={df.at[i, 'ar_currency']}")
    floats_nonint = [v for v in df[c] if isinstance(v, float) and not pd.isna(v) and c in
                     ("ar_balance", "max_dpd_days", "overdue_amount", "pay_score") and v != int(v)]
    if floats_nonint:
        print(f"  {c} 정수 아닌 소수:", floats_nonint)

# ── 4) 날짜 형식 ─────────────────────────────────────────────
print("\n## since_date 형식")
PATTERNS = [
    ("YYYY-MM-DD (ISO)", r"^\d{4}-\d{2}-\d{2}$"),
    ("YYYY.M.D (점 구분)", r"^\d{4}\.\d{1,2}\.\d{1,2}$"),
    ("DD/MM/YYYY (슬래시)", r"^\d{2}/\d{2}/\d{4}$"),
    ("Mon D YYYY (영문 월)", r"^[A-Z][a-z]{2} \d{1,2} \d{4}$"),
]
fmt_of = {}
for i, v in df["since_date"].items():
    v2 = str(v).strip()
    f = next((n for n, p in PATTERNS if re.match(p, v2)), "기타")
    fmt_of[i] = f
cnt = Counter(fmt_of.values())
for n, _ in PATTERNS + [("기타", "")]:
    ex = [df.at[i, "since_date"] for i, f in fmt_of.items() if f == n][:3]
    print(f"  {n}: {cnt.get(n, 0)}건 예={ex}")
# 슬래시형: 앞자리 >12 이면 DD/MM 확정, 둘 다 ≤12 이면 모호
sl = [str(df.at[i, "since_date"]) for i, f in fmt_of.items() if f.startswith("DD/MM")]
a = [x for x in sl if int(x[:2]) > 12]
b = [x for x in sl if int(x[3:5]) > 12]
amb = [x for x in sl if int(x[:2]) <= 12 and int(x[3:5]) <= 12]
print(f"  슬래시형 {len(sl)}건: 앞자리>12(일/월 확정) {len(a)} · 가운데>12(월/일이라야 함) {len(b)} · 모호 {len(amb)} 예={amb[:5]}")


def parse(v, f):
    v = str(v).strip()
    if f.startswith("YYYY-"):
        return pd.to_datetime(v, format="%Y-%m-%d")
    if f.startswith("YYYY."):
        return pd.to_datetime(v, format="%Y.%m.%d")
    if f.startswith("DD/MM"):
        return pd.to_datetime(v, format="%d/%m/%Y")
    if f.startswith("Mon"):
        return pd.to_datetime(v, format="%b %d %Y")
    return pd.NaT


dates = pd.Series({i: parse(df.at[i, "since_date"], f) for i, f in fmt_of.items()})
fut = dates[dates > REF_DATE]
print("  기준일(2026-09-30) 이후 날짜:", [(i + 2, df.at[i, 'buyer_id'], df.at[i, 'since_date']) for i in fut.index])
print("  최소/최대:", dates.min().date(), dates.max().date())

# ── 5) 결제조건 ──────────────────────────────────────────────
print("\n## payment_terms_raw")
m = pd.read_excel(DICT, sheet_name="payment_terms_map", header=2, dtype=str)
mp = dict(zip(m["raw_upper"], m["payment_method"]))
up = df["payment_terms_raw"].str.strip().str.upper()
print("  원문 고유", df["payment_terms_raw"].nunique(), "· TRIM 후", df["payment_terms_raw"].str.strip().nunique(),
      "· TRIM+UPPER 후", up.nunique())
unm = df.loc[~up.isin(mp.keys()), "payment_terms_raw"]
print("  코드표 미매핑:", unm.value_counts().to_dict())
code = up.map(mp)
print("  매핑 결과 분포:", code.value_counts(dropna=False).to_dict())
print("  표기 변형 상위:", df["payment_terms_raw"].value_counts().head(70).to_dict())

# ── 6) 국가 · 코드 · 권역 ───────────────────────────────────
print("\n## 국가")
for cc, g in df.groupby("country_code"):
    print(f"  {cc}: country={g['country'].value_counts().to_dict()} region={g['region'].unique().tolist()} oecd={g['oecd_crc'].astype(str).unique().tolist()}")

# ── 7) 통화 ─────────────────────────────────────────────────
print("\n## 통화")
for i, r in df[df["ar_currency"].isin(["¥", "€", "US$", "usd"])].iterrows():
    pass
print("  ¥ 행:", [(i + 2, r.buyer_id, r.country) for i, r in df[df.ar_currency == "¥"].iterrows()])
print("  € 행:", [(i + 2, r.buyer_id, r.country) for i, r in df[df.ar_currency == "€"].iterrows()])
print("  국가별 통화:", df.groupby("country_code")["ar_currency"].agg(lambda s: dict(Counter(s))).to_dict())

# ── 8) 범주 정합성 ───────────────────────────────────────────
print("\n## segment × buyer_type × industry")
print(pd.crosstab(df["segment"], df["buyer_type"]))
print(pd.crosstab(df["industry"].fillna("(결측)"), df["segment"]))
print("  industry 결측 행:", [(i + 2, r.buyer_id, r.buyer_name, r.segment) for i, r in df[df.industry.isna()].iterrows()])

# ── 9) 숫자 범위 · 논리 ─────────────────────────────────────
print("\n## 숫자 범위 · 논리")
num = df[NUM_COLS].apply(pd.to_numeric, errors="coerce")
print(num.describe().T.to_string())
print("  pay_score <50:", [(i + 2, df.at[i, 'buyer_id'], v) for i, v in num.pay_score.items() if v < 50])
print("  D/E 음수:", [(i + 2, df.at[i, 'buyer_id'], v) for i, v in num.debt_to_equity_fy2025.items() if v < 0])
print("  DSO >120:", [(i + 2, df.at[i, 'buyer_id'], v) for i, v in num.dso_fy2025.items() if v > 120])
print("  max_dpd_days ≥ 91:", [(i + 2, df.at[i, 'buyer_id'], v) for i, v in df.max_dpd_days.items() if isinstance(v, int) and v >= 91])
both = df[[isinstance(a, int) and isinstance(b, (int, float)) for a, b in zip(df.max_dpd_days, df.overdue_amount)]]
x1 = both[(both.max_dpd_days > 0) & (both.overdue_amount == 0)]
x2 = both[(both.max_dpd_days == 0) & (both.overdue_amount > 0)]
print("  연체일>0 인데 미납=0:", [(i + 2, r.buyer_id) for i, r in x1.iterrows()])
print("  연체일=0 인데 미납>0:", [(i + 2, r.buyer_id) for i, r in x2.iterrows()])
nn = df[[isinstance(a, (int, float)) and not pd.isna(a) and isinstance(b, (int, float)) for a, b in zip(df.ar_balance, df.overdue_amount)]]
print("  미납 > 잔액:", [(i + 2, r.buyer_id, r.ar_balance, r.overdue_amount) for i, r in nn.iterrows() if r.overdue_amount > r.ar_balance])
z = df[[a == 0 for a in df.ar_balance]]
print("  잔액=0 행 수:", len(z), " 잔액 결측:", [(i + 2, r.buyer_id) for i, r in df[df.ar_balance.isna()].iterrows()])

# ── 10) 재무 요약문 ↔ 숫자 열 ───────────────────────────────
print("\n## fin_summary_text ↔ 숫자")
nr = df[df.fin_summary_text.str.contains("not received", case=False)]
print("  '미수령' 문장:", len(nr), "그중 매출 있음:", [(i + 2, r.buyer_id) for i, r in nr.iterrows() if not pd.isna(r.revenue_usd_fy2025)])
print("  매출 결측인데 '미수령' 문장 아님:", [(i + 2, r.buyer_id, r.fin_summary_text) for i, r in df.iterrows()
                                       if pd.isna(r.revenue_usd_fy2025) and "not received" not in r.fin_summary_text])
mis = []
for i, r in df.iterrows():
    mm = re.search(r"USD ([\d.]+)M", r.fin_summary_text)
    if mm and not pd.isna(r.revenue_usd_fy2025):
        if abs(float(mm.group(1)) * 1e6 - float(r.revenue_usd_fy2025)) > 0.06e6:
            mis.append((i + 2, r.buyer_id, mm.group(0), r.revenue_usd_fy2025))
print("  문장 매출 ≠ 숫자 매출(±0.05M 초과):", mis)
mis2 = []
for i, r in df.iterrows():
    mm = re.search(r"operating (?:margin|loss \()(-?[\d.]+)%", r.fin_summary_text)
    if mm and not pd.isna(r.op_margin_fy2025):
        if abs(float(mm.group(1)) / 100 - float(r.op_margin_fy2025)) > 0.0006:
            mis2.append((i + 2, r.buyer_id, mm.group(0), r.op_margin_fy2025))
print("  문장 영업이익률 ≠ 숫자:", mis2)
print("  요약문 유형:", Counter(re.sub(r"[\d.\-]+", "#", t) for t in df.fin_summary_text).most_common(30))

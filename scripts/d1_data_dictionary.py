"""1일차: d1_buyers_raw.xlsx 데이터 사전용 열 프로파일 — 읽기 전용.

결측 수 · 값 유형 · 고유값 · 숫자 범위를 계산해 출력한다(d1_data_dictionary.md의 숫자 근거).
결측 정의: 빈 셀(NaN) 또는 공백만 있는 문자열. oecd_crc의 "-"는 '분류 대상 아님'이므로 결측이 아니다.
실행: PYTHONIOENCODING=utf-8 uv run python scripts/d1_data_dictionary.py
"""
from collections import Counter

import pandas as pd

SRC = "data/day1/d1_buyers_raw.xlsx"
df = pd.read_excel(SRC, sheet_name="buyers", dtype=object)

NUM_COLS = ["ar_balance", "max_dpd_days", "overdue_amount", "pay_score", "oecd_crc",
            "revenue_usd_fy2025", "current_ratio_fy2025", "debt_to_equity_fy2025",
            "dso_fy2025", "op_margin_fy2025"]


def is_blank(x):
    return x is None or (isinstance(x, float) and pd.isna(x)) or (isinstance(x, str) and x.strip() == "")


def to_num(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return float(x)
    try:
        return float(str(x).replace(",", "").strip())
    except ValueError:
        return None


print(f"행 {len(df)} · 열 {df.shape[1]}\n")
for c in df.columns:
    s = df[c]
    vals = [v for v in s if not is_blank(v)]
    n_null = len(s) - len(vals)
    types = dict(Counter(type(v).__name__ for v in vals))
    print(f"## {c}  결측={n_null}  유형={types}  고유={len(set(map(str, vals)))}")
    if c in NUM_COLS:
        nums = [to_num(v) for v in vals]
        ok = [n for n in nums if n is not None]
        bad = Counter(str(v) for v, n in zip(vals, nums) if n is None)
        strnum = [v for v, n in zip(vals, nums) if n is not None and isinstance(v, str)]
        if ok:
            q = pd.Series(ok)
            print(f"   min={q.min():g} p50={q.median():g} max={q.max():g}  음수={int((q < 0).sum())}  "
                  f"0={int((q == 0).sum())}  문자로된숫자={strnum}  비숫자={dict(bad)}")
        if c == "oecd_crc":
            print("   분포:", dict(sorted(Counter(map(str, vals)).items())))
    elif c == "since_date":
        import re
        pats = {"YYYY-MM-DD": r"^\d{4}-\d{2}-\d{2}$", "DD/MM/YYYY": r"^\d{2}/\d{2}/\d{4}$",
                "Mon D YYYY": r"^[A-Z][a-z]{2} \d{1,2} \d{4}$", "YYYY.M.D": r"^\d{4}\.\d{1,2}\.\d{1,2}$"}
        pyfmt = {"YYYY-MM-DD": "%Y-%m-%d", "DD/MM/YYYY": "%d/%m/%Y", "Mon D YYYY": "%b %d %Y",
                 "YYYY.M.D": "%Y.%m.%d"}
        kinds = [next((k for k, p in pats.items() if re.match(p, str(v).strip())), "기타") for v in vals]
        fmt = Counter(kinds)
        d = pd.Series([pd.to_datetime(str(v).strip(), format=pyfmt[k], errors="coerce") if k in pyfmt
                       else pd.NaT for v, k in zip(vals, kinds)])
        print(f"   형식={dict(fmt)}  min={d.min().date()} max={d.max().date()}  변환실패={int(d.isna().sum())}  "
              f"기준일(2026-09-30) 이후={int((d > '2026-09-30').sum())}")
    elif c in ("buyer_id",):
        dup = s[s.duplicated(keep=False)].tolist()
        bad = [v for v in vals if not (isinstance(v, str) and len(v) == 4 and v[0] == "B" and v[1:].isdigit())]
        print(f"   중복={sorted(set(dup))}  형식이탈={bad}")
    elif c in ("buyer_name", "fin_summary_text"):
        L = [len(str(v)) for v in vals]
        print(f"   글자수 min={min(L)} max={max(L)}  앞뒤공백={sum(str(v) != str(v).strip() for v in vals)}")
    else:
        print("   값:", dict(Counter(map(repr, vals)).most_common()))

# ── 결제조건 표기 → 표준 코드표(payment_terms_map) 등록 여부 ─────────────
pm = pd.read_excel("data/data_dictionary.xlsx", sheet_name="payment_terms_map", header=2, dtype=str)
keys = set(pm["raw_upper"].str.strip())
pt = df["payment_terms_raw"].astype(str)
up = pt.str.strip().str.upper()
print("\n## payment_terms_raw 점검")
print(f"   앞뒤공백 셀={int((pt != pt.str.strip()).sum())}  대소문자 차이만 있는 셀={int(((pt.str.strip() != pt.str.strip().str.upper()) & up.isin(keys) & ~pt.str.strip().isin(pm['raw_variant'])).sum())}")
miss = pt[~up.isin(keys)]
print(f"   TRIM·UPPER 후에도 코드표 미등록 셀={len(miss)}  값={dict(Counter(miss.str.strip()))}")

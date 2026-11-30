"""1일차: 바이어 원천 데이터 → EDA용 분석 표 (메모리에서만 만든다).

원본(data/day1/d1_buyers_raw.xlsx)은 읽기만 하고, 파일로 저장하지 않는다.
근거: workbench/day1/outputs/d1_quality_report.md (진단) · d1_code_table.csv (결제조건 코드표)

정리 규칙
  R1 중복 제거      buyer_id가 같은 행은 첫 행만 남긴다 (153 → 150행). 남는 이름은 'Co., Ltd.' 표기.
  R2 max_dpd_days  숫자는 그대로. '90일' · '381 days'처럼 숫자+단위면 숫자만 뽑는다.
                   '-' · '확인중'처럼 숫자가 없으면 0으로 채우지 않고 NaN + dpd_status='확인 필요'.
  R3 연체 여부      연체 바이어 = max_dpd_days > 0.
                   일수를 읽을 수 없는 행은 미납액(overdue_amount) > 0이면 연체로 간주,
                   미납액이 0이면 판단 불가(NA)로 두어 비율 분모에서 뺀다. (수강생 결정: 2026-11-30)
  R4 국가          집계 키는 country_code. 표준 국가명은 코드별 가장 많이 쓰인 표기(오타 · 약칭 제외 효과).
  R5 결제방식      payment_terms_raw 원문(공백 포함) 그대로 코드표에 맞춰 표준 코드를 붙인다.
                   코드표의 '검토 필요'는 7종에 섞지 않고 그대로 둔다.

사용:  from scripts.d1_clean_rules import load_buyers  →  df, log = load_buyers()
확인:  uv run python scripts/d1_clean_rules.py
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/day1/d1_buyers_raw.xlsx"
CODE_TABLE = ROOT / "workbench/day1/outputs/d1_code_table.csv"

PAY_ORDER = ["TT_ADV", "TT_SPLIT_30_70", "LC_SIGHT", "LC_USANCE", "DP", "DA", "OA", "검토 필요"]


def parse_dpd(v):
    """R2: 숫자 또는 '숫자+단위'만 숫자로. 나머지는 None."""
    if isinstance(v, (int, float)) and not pd.isna(v):
        return int(v)
    m = re.fullmatch(r"\s*(\d+)\s*(일|days?)?\s*", str(v), flags=re.I)
    return int(m.group(1)) if m else None


def parse_amount(v):
    """R3 보조: 미납액이 0보다 큰지만 판단하는 용도. 'USD 10,610' · '48.3k' · '약 7천' 처리."""
    if isinstance(v, (int, float)):
        return None if pd.isna(v) else float(v)
    s = str(v).strip().replace(",", "")
    s = re.sub(r"^(USD|US\$|EUR|약)\s*", "", s, flags=re.I)
    m = re.fullmatch(r"([\d.]+)\s*k", s, flags=re.I)
    if m:
        return float(m.group(1)) * 1000
    m = re.fullmatch(r"(?:(\d+)만)?\s*(?:(\d+)천)?", s)
    if m and any(m.groups()):
        return int(m.group(1) or 0) * 10000 + int(m.group(2) or 0) * 1000
    try:
        return float(s)
    except ValueError:
        return None


def load_buyers():
    """원본 → 분석용 표(DataFrame)와 규칙별 처리 기록(list[str])."""
    log = []
    raw = pd.read_excel(SRC, sheet_name="buyers", dtype=object)
    log.append(f"원본 {len(raw)}행 × {raw.shape[1]}열 읽음 (원본 파일은 수정하지 않음)")

    # R1 중복 제거
    dup_ids = sorted(raw.loc[raw["buyer_id"].duplicated(), "buyer_id"])
    df = raw.drop_duplicates("buyer_id", keep="first").reset_index(drop=True)
    log.append(f"R1 중복 제거: {dup_ids} → {len(raw)} - {len(dup_ids)} = {len(df)}행")

    # R2 max_dpd_days
    df["max_dpd_raw"] = df["max_dpd_days"]
    df["max_dpd_days"] = pd.array([parse_dpd(v) for v in df["max_dpd_raw"]], dtype="Int64")
    df["dpd_status"] = df["max_dpd_days"].isna().map({True: "확인 필요", False: "숫자"})
    text_rows = df[df["max_dpd_raw"].map(lambda v: isinstance(v, str))]
    for _, r in text_rows.iterrows():
        log.append(f"R2 {r['buyer_id']}: max_dpd_days {r['max_dpd_raw']!r} → "
                   f"{'NaN (확인 필요)' if pd.isna(r['max_dpd_days']) else r['max_dpd_days']}")

    # R3 연체 여부
    overdue_amt = df["overdue_amount"].map(parse_amount)
    flag, basis = [], []
    for d, a in zip(df["max_dpd_days"], overdue_amt):
        if not pd.isna(d):
            flag.append(bool(d > 0)); basis.append("max_dpd_days > 0" if d > 0 else "max_dpd_days = 0")
        elif a is not None and a > 0:
            flag.append(True); basis.append("일수 확인 필요 · 미납액 > 0 → 연체 간주")
        else:
            flag.append(pd.NA); basis.append("일수 확인 필요 · 미납액 0 → 판단 불가(분모 제외)")
    df["is_overdue"] = pd.array(flag, dtype="boolean")
    df["overdue_basis"] = basis
    for _, r in df[df["dpd_status"] == "확인 필요"].iterrows():
        log.append(f"R3 {r['buyer_id']}: 미납액 {r['overdue_amount']!r} → is_overdue={r['is_overdue']} ({r['overdue_basis']})")
    n_valid = int(df["is_overdue"].notna().sum())
    log.append(f"R3 연체 판단 가능 {n_valid}곳 · 연체 {int(df['is_overdue'].sum())}곳 · 판단 불가 {len(df) - n_valid}곳")

    # R4 국가
    std = df.groupby("country_code")["country"].agg(lambda s: s.str.strip().value_counts().index[0])
    df["country_std"] = df["country_code"].map(std)
    n_fix = int((df["country"].str.strip() != df["country_std"]).sum())
    log.append(f"R4 국가: country_code {df['country_code'].nunique()}개국 기준, 표기가 표준명과 다른 {n_fix}행은 표준명으로 표시")

    # R5 결제방식
    ct = pd.read_csv(CODE_TABLE, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    code_map = dict(zip(ct["원래 표기"], ct["표준 코드"]))
    df["pay_method"] = df["payment_terms_raw"].map(code_map).fillna("미매핑")
    n_unmapped = int((df["pay_method"] == "미매핑").sum())
    log.append(f"R5 결제방식: 코드표 {len(ct)}개 표기로 매핑, 미매핑 {n_unmapped}행, "
               f"'검토 필요' {int((df['pay_method'] == '검토 필요').sum())}행")
    df["pay_method"] = pd.Categorical(df["pay_method"], categories=PAY_ORDER + ["미매핑"], ordered=True)

    cols = ["buyer_id", "buyer_name", "country_code", "country_std", "region", "segment", "buyer_type",
            "payment_terms_raw", "pay_method", "max_dpd_raw", "max_dpd_days", "dpd_status",
            "overdue_amount", "is_overdue", "overdue_basis"]
    return df[cols], log


if __name__ == "__main__":
    df, log = load_buyers()
    print("\n".join(log))
    print(df.head())

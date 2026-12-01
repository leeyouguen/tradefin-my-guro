"""2일차: 정제 결과(d2_buyers_clean.csv) 검증.

먼저 `uv run python scripts/clean_buyers.py`로 결과를 만든 뒤
`uv run pytest workbench/day2/tests -q`로 실행한다(저장소 맨 위 폴더 기준).
"""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[3]
CLEAN = ROOT / "workbench/day2/outputs/d2_buyers_clean.csv"
AMOUNT_COLS = ["amt_num", "ar_balance_usd"]


@pytest.fixture(scope="module")
def df():
    assert CLEAN.exists(), f"결과 파일 없음: {CLEAN} — scripts/clean_buyers.py를 먼저 실행"
    return pd.read_csv(CLEAN)


def test_row_count(df):
    assert len(df) == 150


def test_buyer_id_unique(df):
    assert df.columns[0] == "buyer_id"
    assert df.buyer_id.notna().all()
    assert df.buyer_id.is_unique


def test_currency_four_kinds(df):
    assert df.ccy_clean.notna().all()
    assert set(df.ccy_clean) == {"USD", "EUR", "JPY", "CNY"}


@pytest.mark.parametrize("col", AMOUNT_COLS)
def test_amount_non_negative(df, col):
    assert pd.api.types.is_numeric_dtype(df[col]), f"{col}가 숫자 열이 아님"
    assert df[col].notna().all(), f"{col}에 빈칸"
    bad = df.loc[df[col] < 0, ["buyer_id", col]]
    assert bad.empty, f"{col} 음수:\n{bad}"


def test_b072_unit_flag(df):
    row = df.set_index("buyer_id").loc["B072"]
    assert row.unit_flag == 1
    assert row.amt_num == pytest.approx(8_320)  # 8,320,000 ÷ 1,000
    # 단위 보정은 B072 한 곳뿐
    assert df.loc[df.unit_flag == 1, "buyer_id"].tolist() == ["B072"]

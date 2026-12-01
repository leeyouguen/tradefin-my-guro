"""2일차 마무리: 바이어 피처 + 연체(USD) + 30일 뉴스 점수 → d2_end_features.csv

기준일 2026-08-31, 뉴스 창 (2026-08-01, 2026-08-31] — 08-01은 빼고 08-31은 넣는다.

입력 (모두 읽기만)
- workbench/day2/outputs/d2_buyers_clean.csv   실습 A 결과 (150행 × 25열)
- workbench/day2/outputs/news_scored.jsonl     뉴스 채점 결과 (news_score_v1)
- data/checkpoints/d2_news.csv                 원본 뉴스 — 창 안 기사가 모두 채점됐는지 대조용
- data/checkpoints/d2_start.xlsx               buyer_features_raw(ref_date=2026-08-31) · fx_at_ref

계산
- news_cnt_30d        = 창 안 기사 수
- news_sent_0_10_30d  = 창 안 점수 평균 (뉴스 없으면 5)
- news_sent_min_30d   = 창 안 점수 최솟값 (뉴스 없으면 5 — 평균과 같은 중립값)
- news_risk_30d       = 10 − news_sent_0_10_30d
- no_news_flag        = 창 안 기사 0건이면 1
- overdue_usd         = overdue_amount × (KRW / 1 원통화) ÷ (KRW / 1 USD), fx_at_ref 2026-08-31, JPY100 ÷ 100
- cum_dpd_days        = buyer_features_raw 그대로

실행: uv run python scripts/d2_end_features.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "workbench/day2/outputs/d2_buyers_clean.csv"
SCORED = ROOT / "workbench/day2/outputs/news_scored.jsonl"
NEWS_RAW = ROOT / "data/checkpoints/d2_news.csv"
START = ROOT / "data/checkpoints/d2_start.xlsx"
OUT = ROOT / "workbench/day2/outputs/d2_end_features.csv"

REF_DATE = pd.Timestamp("2026-08-31")
WIN_START = pd.Timestamp("2026-08-01")  # 열린 끝: 이 날짜는 포함하지 않는다
NO_NEWS_SENT = 5
NEWS_COLS = ["news_cnt_30d", "news_sent_0_10_30d", "news_sent_min_30d", "news_risk_30d", "no_news_flag"]


def in_window(d: pd.Series) -> pd.Series:
    return (d > WIN_START) & (d <= REF_DATE)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    clean = pd.read_csv(CLEAN)
    base_cols = [c for c in clean.columns if c != "late_30d"]  # buyer_id … fx_chg_30d_lag30 (24열)

    # ── 1. 뉴스 30일 집계 ─────────────────────────────────────
    scored = pd.DataFrame([json.loads(l) for l in SCORED.read_text(encoding="utf-8").splitlines()])
    scored["date"] = pd.to_datetime(scored["date"])
    win = scored[in_window(scored["date"])]

    # 원본에서 창 안 기사 ID ⊆ 채점된 ID 인지 (채점 안 된 기사가 창에 있으면 집계가 빠진다)
    raw = pd.read_csv(NEWS_RAW, encoding="utf-8-sig", parse_dates=["date"])
    raw_win_ids = set(raw.loc[in_window(raw["date"]), "news_id"])
    unscored = raw_win_ids - set(scored["news_id"])

    agg = (win.groupby("buyer_id")["news_sent_0_10"]
              .agg(news_cnt_30d="count", news_sent_0_10_30d="mean", news_sent_min_30d="min")
              .reset_index())

    # ── 2. 연체 금액 USD 환산 · 누적연체일수 ────────────────────
    feat = pd.read_excel(START, sheet_name="buyer_features_raw")
    feat = feat[pd.to_datetime(feat["ref_date"]) == REF_DATE]
    fx = pd.read_excel(START, sheet_name="fx_at_ref")
    fx = fx[pd.to_datetime(fx["ref_date"]) == REF_DATE].copy()
    fx["ccy4"] = fx["ccy"].str.replace("JPY100", "JPY")
    fx["krw_per_1"] = fx["krw_close"] / fx["ccy"].eq("JPY100").map({True: 100, False: 1})
    krw_per = fx.set_index("ccy4")["krw_per_1"]
    to_usd = feat["overdue_ccy"].map(krw_per) / krw_per["USD"]
    feat = feat.assign(overdue_usd=(feat["overdue_amount"] * to_usd).round(2))[
        ["buyer_id", "overdue_usd", "cum_dpd_days"]]

    # ── 3. LEFT JOIN (기준: d2_buyers_clean) ───────────────────
    out = (clean.merge(feat, on="buyer_id", how="left", validate="one_to_one")
                .merge(agg, on="buyer_id", how="left", validate="one_to_one"))
    out["no_news_flag"] = out["news_cnt_30d"].isna().astype(int)
    out["news_cnt_30d"] = out["news_cnt_30d"].fillna(0).astype(int)
    out["news_sent_0_10_30d"] = out["news_sent_0_10_30d"].fillna(NO_NEWS_SENT).round(4)
    out["news_sent_min_30d"] = out["news_sent_min_30d"].fillna(NO_NEWS_SENT).astype(int)
    out["news_risk_30d"] = (10 - out["news_sent_0_10_30d"]).round(4)

    cols = base_cols + ["overdue_usd", "cum_dpd_days"] + NEWS_COLS + ["late_30d"]
    out = out[cols]

    # ── 4. 검사 ──────────────────────────────────────────────
    checks = {
        "창 안 9월(이후) 기사 0건": int((win["date"] > REF_DATE).sum()) == 0,
        "창 안 원본 기사 모두 채점됨": not unscored,
        "150행": len(out) == 150,
        "buyer_id 중복 없음": not out["buyer_id"].duplicated().any(),
        "32열 · 첫 열 buyer_id · 끝 열 late_30d": len(cols) == 32 and cols[0] == "buyer_id" and cols[-1] == "late_30d",
        "buyer_features_raw 08-31 매칭 150건": out["overdue_usd"].notna().all() and out["cum_dpd_days"].notna().all(),
        "환율 없는 통화 없음": to_usd.notna().all(),
        "news_cnt_30d 합계 = 창 안 기사 수": int(out["news_cnt_30d"].sum()) == len(win),
    }
    for name, ok in checks.items():
        print(f"[{'OK' if ok else 'FAIL'}] {name}")
    if unscored:
        print("  채점 안 된 창 안 기사:", sorted(unscored))
    if not all(checks.values()):
        print("검사 실패 — 파일을 쓰지 않습니다.")
        return 1

    out.to_csv(OUT, index=False, encoding="utf-8")
    print(f"\n저장: {OUT.relative_to(ROOT).as_posix()}  {out.shape[0]}행 × {out.shape[1]}열")
    print(f"창 {WIN_START.date()} < date ≤ {REF_DATE.date()}: 기사 {len(win)}건 · 바이어 {win['buyer_id'].nunique()}명"
          f" · 뉴스 없음 {int(out['no_news_flag'].sum())}명")
    print("환율(KRW/1):", {k: round(v, 4) for k, v in krw_per.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())

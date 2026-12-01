"""2일차: 뉴스 채점(news_score_v1) 평가 → outputs/eval.md

정답 data/checkpoints/d2_news_answer.csv(20건)와 outputs/news_scored.jsonl을 news_id로 붙여 비교한다.
- MAE            = mean(|예측 점수 − 정답 점수|)
- 정확 일치율     = 예측 점수 == 정답 점수 비율
- ±1 이내 비율    = |오차| ≤ 1 비율
- 라벨 일치율     = label == label_true 비율
- 오차 큰 건      = |오차| 내림차순 → 라벨 불일치 우선 → news_id

실행: uv run python scripts/d2_eval_news.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ANSWER = ROOT / "data/checkpoints/d2_news_answer.csv"
SCORED = ROOT / "workbench/day2/outputs/news_scored.jsonl"
NEWS_RAW = ROOT / "data/checkpoints/d2_news.csv"
OUT = ROOT / "workbench/day2/outputs/eval.md"
LABELS = ["severe", "high", "watch", "low"]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ans = pd.read_csv(ANSWER, encoding="utf-8-sig")
    pred = pd.DataFrame([json.loads(l) for l in SCORED.read_text(encoding="utf-8").splitlines()])
    raw = pd.read_csv(NEWS_RAW, encoding="utf-8-sig")[["news_id", "headline"]]

    m = ans.merge(pred, on="news_id", how="left", validate="one_to_one").merge(raw, on="news_id", how="left")
    missing = m["news_sent_0_10"].isna().sum()
    if missing:
        print(f"정답 {missing}건이 채점 파일에 없습니다:", m.loc[m.news_sent_0_10.isna(), "news_id"].tolist())
        return 1

    m["err"] = m["news_sent_0_10"].astype(int) - m["news_sent_0_10_true"]
    m["abs_err"] = m["err"].abs()
    m["label_ok"] = m["label"] == m["label_true"]
    n = len(m)
    mae = m["abs_err"].mean()
    exact = (m["abs_err"] == 0).mean()
    within1 = (m["abs_err"] <= 1).mean()
    lab = m["label_ok"].mean()
    bias = m["err"].mean()

    conf = pd.crosstab(m["label_true"], m["label"]).reindex(index=LABELS, columns=LABELS, fill_value=0)
    worst = m.sort_values(["abs_err", "label_ok", "news_id"], ascending=[False, True, True])

    L = ["# 뉴스 채점 평가 — news_score_v1", ""]
    L.append(f"- 정답: `{ANSWER.relative_to(ROOT).as_posix()}` {n}건 · 예측: `{SCORED.relative_to(ROOT).as_posix()}`")
    L.append("- 코드: `scripts/d2_eval_news.py` · 채점: prompts/news_score_v1.md 규칙으로 직접 읽고 채점(외부 API · 키워드 스크립트 없음)")
    L.append("")
    L.append("## 요약")
    L.append("")
    L.append("| 지표 | 값 | 계산 |")
    L.append("|---|---|---|")
    L.append(f"| MAE | {mae:.2f} | Σ\\|예측 − 정답\\| ÷ {n} = {int(m.abs_err.sum())} ÷ {n} |")
    L.append(f"| 평균 오차(편향) | {bias:+.2f} | Σ(예측 − 정답) ÷ {n} = {int(m.err.sum())} ÷ {n} (＋면 낙관) |")
    L.append(f"| 정확 일치 | {exact:.0%} | {int((m.abs_err == 0).sum())} / {n} |")
    L.append(f"| ±1 이내 | {within1:.0%} | {int((m.abs_err <= 1).sum())} / {n} |")
    L.append(f"| 라벨 일치 | {lab:.0%} | {int(m.label_ok.sum())} / {n} |")
    L.append("")
    L.append("## 라벨 혼동표 (행 = 정답, 열 = 예측)")
    L.append("")
    L.append("| 정답 \\ 예측 | " + " | ".join(LABELS) + " |")
    L.append("|---|" + "---|" * len(LABELS))
    for t in LABELS:
        L.append(f"| {t} | " + " | ".join(str(conf.loc[t, p]) for p in LABELS) + " |")
    L.append("")
    L.append("## 건별 비교 (|오차| 큰 순)")
    L.append("")
    L.append("| news_id | 헤드라인 | 예측 | 정답 | 오차 | 예측 라벨 | 정답 라벨 | 정답 메모 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in worst.itertuples():
        L.append(f"| {r.news_id} | {r.headline} | {int(r.news_sent_0_10)} | {r.news_sent_0_10_true} | {int(r.err):+d} "
                 f"| {r.label} | {r.label_true}{'' if r.label_ok else ' ✕'} | {r.note_ko} |")
    L.append("")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"정답 {n}건  MAE {mae:.2f}  편향 {bias:+.2f}  정확 {exact:.0%}  ±1 {within1:.0%}  라벨 {lab:.0%}")
    print("오차 큰 순 상위 5:")
    print(worst.head(5)[["news_id", "news_sent_0_10", "news_sent_0_10_true", "err", "label", "label_true", "headline"]].to_string(index=False))
    print(f"\n저장: {OUT.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

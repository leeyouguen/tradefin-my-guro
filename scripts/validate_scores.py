"""2일차: news_scored.jsonl 형식 검사.

검사 항목
1. 줄 수가 기대값(기본 100)과 같은가
2. news_sent_0_10이 0–10 정수인가 (bool · 실수 · 문자열은 위반)
3. label이 점수 대역과 맞는가: 0–2 severe, 3–4 high, 5 watch, 6–10 low
4. evidence가 원문(같은 news_id 행)의 headline 또는 body_short 안에 글자 그대로 있는가

채점은 하지 않는다. 위반 행만 보고하고, 위반이 있으면 종료 코드 1.

실행: uv run python scripts/validate_scores.py [--expected 100] [--file 경로.jsonl]
"""

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEWS_CSV = ROOT / "data" / "checkpoints" / "d2_news.csv"
SCORED = ROOT / "workbench" / "day2" / "outputs" / "news_scored.jsonl"


def band(score: int) -> str:
    if score <= 2:
        return "severe"
    if score <= 4:
        return "high"
    if score == 5:
        return "watch"
    return "low"


def main() -> int:
    # Windows 콘솔(cp949)에서도 한글·원문 인용이 깨지거나 오류 나지 않게 UTF-8로 출력한다.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--expected", type=int, default=100, help="기대 줄 수")
    ap.add_argument("--file", type=Path, default=SCORED, help="검사할 JSONL (기본: outputs/news_scored.jsonl)")
    args = ap.parse_args()
    scored = args.file.resolve()

    # 원본 CSV는 BOM이 붙은 UTF-8이라 utf-8-sig로 읽는다.
    with NEWS_CSV.open(encoding="utf-8-sig", newline="") as f:
        news = {r["news_id"]: r for r in csv.DictReader(f)}

    lines = scored.read_text(encoding="utf-8").splitlines()
    problems: list[tuple[int, str, str]] = []  # (줄 번호, news_id, 내용)

    if len(lines) != args.expected:
        problems.append((0, "-", f"줄 수 {len(lines)} ≠ 기대 {args.expected}"))

    for no, line in enumerate(lines, 1):
        try:
            o = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append((no, "?", f"JSON 파싱 실패: {e}"))
            continue
        nid = o.get("news_id", "?")

        s = o.get("news_sent_0_10")
        score_ok = isinstance(s, int) and not isinstance(s, bool) and 0 <= s <= 10
        if not score_ok:
            problems.append((no, nid, f"점수가 0~10 정수가 아님: {s!r}"))
        elif o.get("label") != band(s):
            problems.append((no, nid, f"label {o.get('label')!r} ≠ 점수 {s}의 대역 {band(s)!r}"))

        src = news.get(nid)
        if src is None:
            problems.append((no, nid, "원본 CSV에 없는 news_id"))
            continue
        ev = o.get("evidence")
        if not isinstance(ev, str) or not ev or (ev not in src["headline"] and ev not in src["body_short"]):
            problems.append((no, nid, f"evidence가 원문에 그대로 없음: {ev!r}"))

    shown = scored.relative_to(ROOT) if scored.is_relative_to(ROOT) else scored
    print(f"검사 파일: {shown}  ({len(lines)}줄)")
    if not problems:
        print("위반 없음")
        return 0
    print(f"위반 {len(problems)}건")
    for no, nid, msg in problems:
        print(f"  {no:>3}줄  {nid}  {msg}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

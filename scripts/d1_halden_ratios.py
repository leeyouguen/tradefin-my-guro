"""1일차 A-2: Halden(가상) 연차보고서 재무비율 계산.

원천: data/day1/reports/halden_fictional_annual_report.md
- [H6] 손익계산서, [H7] 재무상태표 (단위 £'000)
- [H2] KPI, [H8] 주석 2·13·15·16·24 (단위 £m)
숫자는 원문에서 그대로 옮겨 적었다. 실행: uv run python scripts/d1_halden_ratios.py
"""

# [H6] Statement of Profit or Loss (£'000)
pl = {
    2026: dict(revenue=86_420, cos=68_790, gross=17_630, op=-920, fin=1_240, pbt=-2_160, net=-1_770),
    2025: dict(revenue=92_950, cos=71_570, gross=21_380, op=3_500, fin=980, pbt=2_520, net=1_890),
}
# [H7] Statement of Financial Position (£'000)
bs = {
    2026: dict(inv=19_450, tr=18_700, cash=1_140, ca=40_500, tp=16_580, bank_cur=8_370, bank_nc=0,
               cl=28_920, tl=34_070, eq=21_110, share=2_000, gw=3_960),
    2025: dict(inv=19_860, tr=14_940, cash=2_860, ca=39_000, tp=12_160, bank_cur=0, bank_nc=9_000,
               cl=16_450, tl=31_770, eq=22_880, share=2_000, gw=4_120),
}
# [H2] KPI (£m)
ebitda = {2026: 1.1, 2025: 5.5}

rows = []
def add(name, formula, v26, v25, unit=""):
    rows.append((name, formula, v26, v25, unit))

p, q = pl[2026], pl[2025]
b, c = bs[2026], bs[2025]

add("매출 증감률", "(86,420-92,950)/92,950", (p["revenue"] / q["revenue"] - 1) * 100, None, "%")
add("매출총이익률", "매출총이익/매출", p["gross"] / p["revenue"] * 100, q["gross"] / q["revenue"] * 100, "%")
add("영업이익률", "영업손익/매출", p["op"] / p["revenue"] * 100, q["op"] / q["revenue"] * 100, "%")
add("순이익률", "당기손익/매출", p["net"] / p["revenue"] * 100, q["net"] / q["revenue"] * 100, "%")
add("이자보상배율(EBIT)", "영업손익/금융비용", p["op"] / p["fin"], q["op"] / q["fin"], "배")
add("EBITDA/금융비용", "EBITDA/금융비용", ebitda[2026] * 1000 / p["fin"], ebitda[2025] * 1000 / q["fin"], "배")
add("유동비율", "유동자산/유동부채", b["ca"] / b["cl"], c["ca"] / c["cl"], "배")
add("당좌비율", "(유동자산-재고)/유동부채", (b["ca"] - b["inv"]) / b["cl"], (c["ca"] - c["inv"]) / c["cl"], "배")
add("현금비율", "현금/유동부채", b["cash"] / b["cl"], c["cash"] / c["cl"], "배")
add("부채비율", "총부채/자본", b["tl"] / b["eq"] * 100, c["tl"] / c["eq"] * 100, "%")
nd26 = b["bank_cur"] + b["bank_nc"] - b["cash"]
nd25 = c["bank_cur"] + c["bank_nc"] - c["cash"]
add("순차입금(리스 제외)", "은행차입-현금 (£'000)", nd26, nd25, "")
add("순차입금/EBITDA", "순차입금/EBITDA (약정 한도 3.0배)", nd26 / 1000 / ebitda[2026], nd25 / 1000 / ebitda[2025], "배")
add("매출채권회전일수", "매출채권/매출×365", b["tr"] / p["revenue"] * 365, c["tr"] / q["revenue"] * 365, "일")
add("매입채무회전일수", "매입채무/매출원가×365", b["tp"] / p["cos"] * 365, c["tp"] / q["cos"] * 365, "일")
add("재고회전일수", "재고/매출원가×365", b["inv"] / p["cos"] * 365, c["inv"] / q["cos"] * 365, "일")
add("자본 증감률", "(21,110-22,880)/22,880", (b["eq"] / c["eq"] - 1) * 100, None, "%")
add("자본잠식률", "(자본금-자본총계)/자본금 (음수면 잠식 없음)",
    (b["share"] - b["eq"]) / b["share"] * 100, (c["share"] - c["eq"]) / c["share"] * 100, "%")
add("유형 순자산", "자본-영업권·무형자산 (£'000)", b["eq"] - b["gw"], c["eq"] - c["gw"], "")

# [H8] 주석 (£m)
add("최소 EBITDA 약정까지 부족액", "2.5-1.1 (£m)", 2.5 - ebitda[2026], None, "")
add("필요 EBITDA 증가율", "2.5/1.1-1", (2.5 / ebitda[2026] - 1) * 100, None, "%")
add("RCF 미사용 한도", "11.0-8.37 (£m)", 11.0 - b["bank_cur"] / 1000, None, "")
add("공급망금융 한도 초과분", "7.6-3.0 (£m, 2026-08-01 한도 축소)", 7.6 - 3.0, None, "")
add("공급망금융/매입채무", "7.6/16.58", 7.6 / (b["tp"] / 1000) * 100, 3.9 / (c["tp"] / 1000) * 100, "%")
gross26, gross25 = 18.7 + 0.4, 14.94 + 0.3
add("60일 초과 연체 비중(총채권)", "연체/(순채권+충당금)", 2.6 / gross26 * 100, 0.9 / gross25 * 100, "%")
add("60일 초과 연체 증가배수", "2.6/0.9", 2.6 / 0.9, None, "배")
add("증자금/순차입금", "4.0/7.2", 4.0 / 7.2 * 100, None, "%")


def fmt(v, unit):
    if v is None:
        return "—"
    if unit in ("%",):
        return f"{v:,.1f}%"
    if unit in ("배",):
        return f"{v:,.2f}배"
    if unit == "일":
        return f"{v:,.1f}일"
    return f"{v:,.2f}" if abs(v) < 100 else f"{v:,.0f}"


print("| 지표 | 계산식 | FY2026 | FY2025 |")
print("|---|---|---:|---:|")
for name, formula, v26, v25, unit in rows:
    print(f"| {name} | {formula} | {fmt(v26, unit)} | {fmt(v25, unit)} |")

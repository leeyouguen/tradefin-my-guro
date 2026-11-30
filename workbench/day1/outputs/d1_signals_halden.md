# Halden Industrial Supplies Ltd.(가상) — 대금 지급 위험 신호 점검

| 항목 | 내용 |
|---|---|
| 원천 | `data/day1/reports/halden_fictional_annual_report.md` (가상 연차보고서, FY2026 = 2025-07-01 ~ 2026-06-30) |
| 관점 | 수출기업 신용관리 분석가 · 60일 O/A(사후송금) 외상 수출 계속 여부 |
| 보고서 기준일 | 재무제표 2026-06-30 · 감사보고서 2026-09-24 · 본 점검일 2026-11-30 |
| 계산 코드 | `scripts/d1_halden_ratios.py` (`uv run python scripts/d1_halden_ratios.py`) |
| 결정 | 이 문서는 판단 보조 자료이며, 여신 결정은 담당자가 한다 |

---

## 1. 세 줄 요약

1. **감사인이 '계속기업 중요한 불확실성'을 명시했고**, 은행 차입 £8.4m의 만기(2027-03-31) 갱신이 미합의이며, 이미 레버리지 약정을 위반해 면제(waiver)를 받은 상태로 2026-12-31 최소 EBITDA £2.5m 약정(FY2026 실적 £1.1m)을 다시 시험받는다.
2. **Halden은 아시아 공급사의 결제조건을 60일→90일로 늘리고 L/C를 O/A로 바꿔 현금을 만들었으며**(매입채무회전일수 62→88일), 공급사 조기지급을 받쳐 주던 공급망금융 한도가 £10.0m→£3.0m로 축소돼 £7.6m 사용분 중 £4.6m가 빠지는 구조다. 이는 한국 수출기업의 외상채권 위험을 직접 키운다.
3. **모회사 £4.0m 증자·감사의견 적정·순자산 £21.1m(자본잠식 없음)는 안심 요소**지만 은행 고정·유동담보로 무담보 무역채권자는 후순위이므로, 신규 O/A 확대는 보류하고 신용보험·L/C 전환·한도 축소 등 보전책을 사람이 검토할 필요가 있다.

---

## 2. 체크리스트 8개 유형 점검 결과

| # | 유형 | 판정 | 심각도 | 핵심 근거 위치 |
|---|---|---|:---:|---|
| 1 | 계속기업 불확실성 | 해당 | **상** | [H5] p.14, [H8] 주석 2 p.21 |
| 2 | 유동성 부족 | 해당 | **상** | [H7] p.19, [H8] 주석 2·16 |
| 3 | 차입 약정 위반 | 해당 | **상** | [H3] p.5, [H8] 주석 15 p.30 |
| 4 | 차입 만기 | 해당 | **상** | [H5] p.14, [H8] 주석 15 p.30 |
| 5 | 매출 감소·영업손실 | 해당 | **중** | [H1] p.3, [H6] p.18 |
| 6 | 자본잠식 | **명시되지 않음** | — | [H7] p.19 (계산상 잠식 없음) |
| 7 | 결제조건 변경 | 해당 | **상** | [H3] p.5, [H8] 주석 16 p.31 |
| 8 | 구조조정 | **명시되지 않음** | (하) | [H1] p.3 (비용 조치 언급만 있음) |

---

## 3. 위험 신호 표

| # | 신호 | 원문 인용 | 위치 | 심각도 |
|---|---|---|---|:---:|
| 1-a | 감사인의 계속기업 중요한 불확실성 강조 | "these events or conditions, along with the other matters set out in note 2, indicate that a material uncertainty exists that may cast significant doubt on the Company's ability to continue as a going concern." | [H5] Independent Auditor's Report, p.14 | **상** |
| 1-b | 경영진 스스로 계속기업 불확실성 인정, 하방 시나리오(매출 -5%)에서 약정 미충족 | "In a reasonably possible downside scenario, in which revenue is 5% below the base case, the Company would not meet the minimum EBITDA covenant at 31 December 2026 and would require a further waiver from the bank." | [H8] 주석 2, p.21 | **상** |
| 2-a | 기본 시나리오에서도 자금 여유가 2026년 11월 £0.9m까지 축소 | "In the base case the Company operates within its facilities, with minimum headroom of £0.9 million in November 2026." | [H8] 주석 2, p.21 | **상** |
| 2-b | 현금 급감 | "Cash and cash equivalents \| 1,140 \| 2,860" (£'000) | [H7] Statement of Financial Position, p.19 | **상** |
| 2-c | 공급망금융 한도 축소(£10.0m→£3.0m), 사용액 £7.6m | "Following its annual review, the bank reduced the programme limit from £10.0 million to £3.0 million with effect from 1 August 2026." | [H8] 주석 16, p.31 | **상** |
| 3-a | 레버리지 약정 위반 | "At the 31 March 2026 quarterly test date the Company did not meet its leverage covenant." | [H3] Financial Review, p.5 | **상** |
| 3-b | 면제 조건: 한도 축소·가산금리 인상·최소 EBITDA 약정·배당 금지 | "(i) the facility limit was reduced from £15.0 million to £11.0 million; (ii) the margin increased from 2.25% to 3.75% over SONIA; (iii) until the facility is refinanced, the leverage covenant is replaced by a minimum EBITDA covenant of £2.5 million for the twelve months to 31 December 2026" | [H8] 주석 15, p.30 | **상** |
| 4-a | 차입 만기 임박·갱신 미합의, 유동부채로 재분류 | "The facility expires on 31 March 2027. Discussions on a renewal have commenced, but no terms had been agreed at the date of approval of these financial statements. Accordingly, the amount drawn of £8.4 million is presented within current liabilities" | [H8] 주석 15, p.30 | **상** |
| 4-b | 은행이 전 자산에 담보 설정(무담보 무역채권자 후순위) | "is secured by a fixed and floating charge over all of the Company's assets." | [H8] 주석 15, p.30 | **중** |
| 5-a | 매출 감소·영업손실 전환 | "Revenue was £86.4 million (2025: £93.0 million), a decrease of 7.0%" / "we reported an operating loss of £0.9 million (2025: operating profit of £3.5 million)." | [H1] Chief Executive's Review, p.3 | **중** |
| 5-b | 매출총이익률 하락 | "Gross margin was 20.4% (2025: 23.0%), reflecting price competition and the higher cost of US dollar-denominated purchases." | [H1] Chief Executive's Review, p.3 | **중** |
| 5-c | 당기순손실 | "(Loss)/profit for the year \| (1,770) \| 1,890" (£'000) | [H6] Statement of Profit or Loss, p.18 | **중** |
| 6 | 자본잠식 | 명시되지 않음 (순자산 "Net assets \| 21,110 \| 22,880", 자본금 "Share capital \| 2,000 \| 2,000") | [H7] p.19 | — |
| 7-a | **공급사 결제조건 60→90일 연장, L/C→O/A 전환(매입의 약 35%)** | "extending standard payment terms from 60 to 90 days from the bill of lading date and replacing documentary letters of credit with open account terms for suppliers representing approximately 35% of our purchases. Creditor days increased to 88 (2025: 62)." | [H3] Financial Review, p.5 | **상** |
| 7-b | 영업현금흐름이 결제조건 연장에 의존 | "Net cash generated from operating activities was £1.9 million (2025: £4.6 million), of which working capital initiatives contributed £4.4 million." | [H3] Financial Review, p.5 | **상** |
| 7-c | 공급사의 조건 연장 동의가 공급망금융 조기지급을 전제 | "Certain suppliers agreed to extended payment terms on the basis that early payment would be available under the programme." | [H8] 주석 16, p.31 | **상** |
| 7-d | 최대 고객의 결제조건 90일로 연장(매출채권 증가) | "mainly reflecting the move of our largest customer to 90-day payment terms from January 2026" | [H3] Financial Review, p.5 | **중** |
| 8 | 구조조정 | 명시되지 않음 ("We have taken decisive action on costs and working capital" — 비용·운전자본 조치 언급만 있으며 구조조정·인원감축·사업 매각은 기재되지 않음) | [H1] p.3 | (하) |
| 추가-1 | 고객 집중도 상승 | "Our largest customer accounted for 31% of revenue (2025: 24%) and our three largest customers for 52% (2025: 44%)." | [H4] Principal Risks, p.7 | **중** |
| 추가-2 | 60일 초과 연체채권 약 2.9배 증가 | "Trade receivables more than 60 days past due were £2.6 million (2025: £0.9 million)." | [H8] 주석 13, p.28 | **중** |
| 추가-3 | 회사 스스로 공급사 조건 변경을 유동성 위험으로 공시 | "Changes to the payment terms or to the availability of credit offered by our suppliers could affect our liquidity." | [H4] Principal Risks, p.7 | **중** |

---

## 4. 안심 요소 표

| # | 안심 요소 | 원문 인용 | 위치 | 한계(분석가 의견) |
|---|---|---|---|---|
| A | 모회사 £4.0m 현금 증자 완료 | "On 5 September 2026, Altmoor Holdings Ltd, the Company's parent company, subscribed £4.0 million in cash for 4,000,000 new ordinary shares of £1 each. The proceeds were received on that date and will be used for working capital." | [H8] 주석 24, p.34 | 순차입금 £7.2m의 55.6%, 공급망금융 축소분 £4.6m보다 작음. 추가 지원 약속은 명시되지 않음 |
| B | 감사의견은 적정(비변형) | "Our opinion is not modified in respect of this matter." | [H5] p.14 | 계속기업 불확실성 강조 단락은 그대로 남음 |
| C | 은행이 약정 위반을 면제 | "On 12 May 2026 the bank agreed to waive the covenant breach for the March and June 2026 test dates" | [H3] p.5 | 면제는 2026-06 시험일까지만. 조건이 강화됨 |
| D | 경영진은 차입 갱신을 합리적으로 기대 | "The directors nevertheless have a reasonable expectation that the facility will be renewed and have therefore prepared the financial statements on a going concern basis." | [H8] 주석 2, p.21 | 기대일 뿐 합의된 조건 없음 |
| E | 매출채권 91% 신용보험 부보, 대손 소액 | "At 30 June 2026, 91% of gross trade receivables (2025: 89%) were covered by trade credit insurance with Arcbridge Credit Insurance Ltd." / "impairment losses recognised on trade receivables were £0.1 million (2025: £0.1 million)." | [H8] 주석 13, p.28 | Halden이 받을 채권 보호이며, 한국 수출기업이 받을 채권(Halden의 매입채무)과는 무관 |
| F | 순자산 플러스, 자본잠식 없음 | "Net assets \| 21,110 \| 22,880" (£'000) | [H7] p.19 | 자본 7.7% 감소. 영업권·무형 제외 유형순자산 £17.2m |
| G | 배당 금지로 현금 유출 차단 | "(iv) no dividends may be paid until the facility is refinanced." | [H8] 주석 15, p.30 | 은행이 부과한 조건으로, 신용 악화의 결과이기도 함 |
| H | 최대 고객과 관계 강화(구매 20% 증가) | "whose purchases from us grew by 20% during the year." | [H1] p.3 | 동시에 고객 집중·90일 조건 연장 위험 |

---

## 5. 계산 근거 (`scripts/d1_halden_ratios.py` 출력)

원문 단위: 재무표 £'000, 주석 £m. 회전일수는 기말 잔액 기준 단순 계산이며 보고서 KPI(79일·88일)와 일치한다.

| 지표 | 계산식 | FY2026 | FY2025 | 해석 |
|---|---|---:|---:|---|
| 매출 증감률 | (86,420-92,950)/92,950 | -7.0% | — | [H1] 7.0% 감소와 일치 |
| 매출총이익률 | 17,630/86,420 · 21,380/92,950 | 20.4% | 23.0% | 2.6%p 하락 |
| 영업이익률 | -920/86,420 · 3,500/92,950 | -1.1% | 3.8% | 적자 전환 |
| 순이익률 | -1,770/86,420 · 1,890/92,950 | -2.0% | 2.0% | |
| 이자보상배율(EBIT) | -920/1,240 · 3,500/980 | -0.74배 | 3.57배 | 영업이익으로 이자 못 갚음 |
| EBITDA/금융비용 | 1,100/1,240 · 5,500/980 | 0.89배 | 5.61배 | 1배 미만 |
| 유동비율 | 40,500/28,920 · 39,000/16,450 | 1.40배 | 2.37배 | 차입 유동성 재분류 영향 |
| 당좌비율 | (40,500-19,450)/28,920 · (39,000-19,860)/16,450 | 0.73배 | 1.16배 | 1배 미만 |
| 현금비율 | 1,140/28,920 · 2,860/16,450 | 0.04배 | 0.17배 | 유동부채의 4%만 현금 |
| 부채비율 | 34,070/21,110 · 31,770/22,880 | 161.4% | 138.9% | |
| 순차입금(리스 제외, £'000) | 8,370-1,140 · 9,000-2,860 | 7,230 | 6,140 | [H2] 7.2·6.1과 일치 |
| 순차입금/EBITDA | 7.23/1.1 · 6.14/5.5 | 6.57배 | 1.12배 | 약정 한도 3.0배의 2.2배 |
| 매출채권회전일수 | 18,700/86,420×365 · 14,940/92,950×365 | 79.0일 | 58.7일 | |
| 매입채무회전일수 | 16,580/68,790×365 · 12,160/71,570×365 | 88.0일 | 62.0일 | 공급사에 대한 지급 지연 |
| 재고회전일수 | 19,450/68,790×365 · 19,860/71,570×365 | 103.2일 | 101.3일 | |
| 자본 증감률 | (21,110-22,880)/22,880 | -7.7% | — | |
| 자본잠식률 | (2,000-21,110)/2,000 | -955.5% | -1,044.0% | 음수 = 잠식 없음 |
| 유형 순자산(£'000) | 21,110-3,960 · 22,880-4,120 | 17,150 | 18,760 | |
| 최소 EBITDA 약정 부족액(£m) | 2.5-1.1 | 1.40 | — | 12개월 EBITDA를 127.3% 늘려야 함 |
| RCF 미사용 한도(£m) | 11.0-8.37 | 2.63 | — | 주석 2의 최소 여유 £0.9m(2026-11) |
| 공급망금융 한도 초과분(£m) | 7.6-3.0 | 4.60 | — | 2026-08-01 이후 해소해야 할 금액 |
| 공급망금융/매입채무 | 7.6/16.58 · 3.9/12.16 | 45.8% | 32.1% | 매입채무 절반 가까이가 프로그램 의존 |
| 60일 초과 연체 비중(총채권) | 2.6/(18.7+0.4) · 0.9/(14.94+0.3) | 13.6% | 5.9% | 2.89배 증가 |
| 증자금/순차입금 | 4.0/7.2 | 55.6% | — | |

---

## 6. 일정 관점 (점검일 2026-11-30 기준)

| 날짜 | 사건 | 원문 위치 | 60일 O/A 영향 |
|---|---|---|---|
| 2026-08-01 | 공급망금융 한도 £10.0m→£3.0m | [H8] 주석 16 | 이미 발효. 공급사 조기지급 축소 |
| 2026-09-05 | 모회사 £4.0m 증자 | [H8] 주석 24 | 이미 반영 |
| 2026-11 | 기본 시나리오 최소 여유 £0.9m | [H8] 주석 2 | **지금 이 시점** |
| 2026-12-31 | 최소 EBITDA £2.5m 약정 시험 | [H8] 주석 15 | 오늘 선적분(B/L 2026-11-30)의 만기 2027-01-29 이전 |
| 2027-03-31 | RCF 만기 | [H8] 주석 15 | 2027-01-30 이후 선적분의 만기는 RCF 만기 이후 |

날짜 계산: 2026-11-30 + 60일 = 2027-01-29, 2027-01-30 + 60일 = 2027-03-31.

---

## 7. 확인 필요 사항

| # | 항목 | 이유 |
|---|---|---|
| 1 | 2026-09-24 이후 RCF 갱신 협상 결과 | 보고서 승인일 이후 정보 없음 |
| 2 | 당사 거래분이 공급망금융 프로그램 대상인지, 당사 결제조건이 60일→90일로 변경 요구되었는지 | [H3]에서 한국 공급사 조건 변경을 언급하나 당사 해당 여부는 원문에 없음 |
| 3 | Halden 앞 당사 수출보험(K-SURE 단기수출보험 등) 인수 가능 여부·한도 | 원문 밖 정보 |
| 4 | 2026년 7월 이후 당사 채권의 실제 결제 지연 여부 | 당사 내부 데이터 필요 |
| 5 | 모회사 Altmoor의 추가 지원 의지·여력 | 원문에 추가 지원 약속 명시되지 않음 |

> 이 문서는 가상 교육용 자료를 분석한 판단 보조 자료이며, O/A 지속·한도·결제조건 결정은 담당자가 한다.

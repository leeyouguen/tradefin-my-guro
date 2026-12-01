# 뉴스 채점 평가 — news_score_v1

- 정답: `data/checkpoints/d2_news_answer.csv` 20건 · 예측: `workbench/day2/outputs/news_scored.jsonl`
- 코드: `scripts/d2_eval_news.py` · 채점: prompts/news_score_v1.md 규칙으로 직접 읽고 채점(외부 API · 키워드 스크립트 없음)

## 요약

| 지표 | 값 | 계산 |
|---|---|---|
| MAE | 0.35 | Σ\|예측 − 정답\| ÷ 20 = 7 ÷ 20 |
| 평균 오차(편향) | -0.15 | Σ(예측 − 정답) ÷ 20 = -3 ÷ 20 (＋면 낙관) |
| 정확 일치 | 65% | 13 / 20 |
| ±1 이내 | 100% | 20 / 20 |
| 라벨 일치 | 95% | 19 / 20 |

## 라벨 혼동표 (행 = 정답, 열 = 예측)

| 정답 \ 예측 | severe | high | watch | low |
|---|---|---|---|---|
| severe | 3 | 0 | 0 | 0 |
| high | 0 | 2 | 0 | 0 |
| watch | 0 | 1 | 2 | 0 |
| low | 0 | 0 | 0 | 12 |

## 건별 비교 (|오차| 큰 순)

| news_id | 헤드라인 | 예측 | 정답 | 오차 | 예측 라벨 | 정답 라벨 | 정답 메모 |
|---|---|---|---|---|---|---|---|
| N01339 | Nilora Water & Wastewater Authority warns margins will narrow on higher input costs | 4 | 5 | -1 | high | watch ✕ | 약한 부정·경계(실적 둔화 전망·원가 상승·소규모 소송·투자·가동 연기) → 앵커 5 |
| N01314 | Tareon Contracting LLC loses its largest customer contract | 4 | 3 | +1 | high | high | 뚜렷한 부정(감원·대금 지연·신용등급 하향·주요 고객 이탈) → 앵커 3–4 · 위험 표현: loss of major customer |
| N01321 | Kalora Machinery LLC to exhibit at international water technology fair | 7 | 8 | -1 | low | low | 중립·일상 소식(신제품·전시회·인사 — 위험 신호 없음) → 앵커 6–8 |
| N01347 | Briari Contracting JSC shortens payment terms to suppliers after cash boost | 9 | 10 | -1 | low | low | 지급 위험을 낮추는 소식(수주·증자·대출 확보·지급 조건 개선) → 앵커 9–10 |
| N01356 | Indavara Rural Water Programme PIU, 한국 센서 공급사와 판매 대리점 계약 | 7 | 8 | -1 | low | low | 중립·일상 소식(신제품·전시회·인사 — 위험 신호 없음) → 앵커 6–8 |
| N01361 | Hefei Belum Machinery Co., Ltd. partners with local university on sensor research | 7 | 8 | -1 | low | low | 중립·일상 소식(신제품·전시회·인사 — 위험 신호 없음) → 앵커 6–8 |
| N01371 | Marano Home & Lab Stores FZE to cut 6% of workforce in restructuring | 4 | 3 | +1 | high | high | 뚜렷한 부정(감원·대금 지연·신용등급 하향·주요 고객 이탈) → 앵커 3–4 · 위험 표현: layoffs |
| N01295 | Inflation in United Kingdom eases to two-year low | 7 | 7 | +0 | low | low | 회사가 아닌 국가·업황 뉴스 — 지급 능력과 간접 연결이라 점수 폭이 넓다(3–8) |
| N01311 | Tianjin Wenum Manufacturing Co., Ltd. files for court-supervised restructuring in China | 0 | 0 | +0 | severe | severe | 심각(파산·회생·약정 위반·계속기업 의문·지급 불능) → 앵커 0–2 · 위험 표현: insolvency filing |
| N01312 | 일본 정부, 인프라 투자 확대 발표 | 7 | 7 | +0 | low | low | 회사가 아닌 국가·업황 뉴스 — 지급 능력과 간접 연결이라 점수 폭이 넓다(3–8) |
| N01327 | 독일 정부, 인프라 투자 확대 발표 | 7 | 7 | +0 | low | low | 회사가 아닌 국가·업황 뉴스 — 지급 능력과 간접 연결이라 점수 폭이 넓다(3–8) |
| N01334 | Davix Industrietechnik AG delays new plant opening by one quarter | 5 | 5 | +0 | watch | watch | 약한 부정·경계(실적 둔화 전망·원가 상승·소규모 소송·투자·가동 연기) → 앵커 5 |
| N01343 | Ralora Kogyo K.K., 분기 매출 12% 감소 | 5 | 5 | +0 | watch | watch | 약한 부정·경계(실적 둔화 전망·원가 상승·소규모 소송·투자·가동 연기) → 앵커 5 |
| N01351 | Camolin Instrumentación S.A. de C.V. gana contrato plurianual con organismo operador de agua | 9 | 9 | +0 | low | low | 지급 위험을 낮추는 소식(수주·증자·대출 확보·지급 조건 개선) → 앵커 9–10 |
| N01354 | Changzhou Wenant Engineering Co., Ltd. seeks protection from creditors | 0 | 0 | +0 | severe | severe | 심각(파산·회생·약정 위반·계속기업 의문·지급 불능) → 앵커 0–2 · 위험 표현: insolvency filing |
| N01357 | Inflation in Netherlands eases to two-year low | 7 | 7 | +0 | low | low | 회사가 아닌 국가·업황 뉴스 — 지급 능력과 간접 연결이라 점수 폭이 넓다(3–8) |
| N01360 | Oroasta Handelsgesellschaft AG signs framework agreement with major vehicle maker | 9 | 9 | +0 | low | low | 지급 위험을 낮추는 소식(수주·증자·대출 확보·지급 조건 개선) → 앵커 9–10 |
| N01374 | Corida Trading LLC lays off half of staff as orders collapse | 2 | 2 | +0 | severe | severe | 심각(파산·회생·약정 위반·계속기업 의문·지급 불능) → 앵커 0–2 · 위험 표현: layoffs; unpaid wages |
| N01381 | Briera Messtechnik GmbH secures new credit facility from local banks | 9 | 9 | +0 | low | low | 지급 위험을 낮추는 소식(수주·증자·대출 확보·지급 조건 개선) → 앵커 9–10 |
| N01383 | Helvara Humanitarian Supply Agency reorganizes sales teams by industry | 7 | 7 | +0 | low | low | 중립·일상 소식(신제품·전시회·인사 — 위험 신호 없음) → 앵커 6–8 |


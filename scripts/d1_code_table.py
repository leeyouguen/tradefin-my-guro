"""1일차: payment_terms_raw 표기 → 표준 결제조건 코드 7종 매핑표 만들기.

원본은 읽기만 한다. 결과: workbench/day1/outputs/d1_code_table.csv (utf-8-sig)
판정은 표기 속 '단어'로만 한다. 애매하면 '검토 필요'로 두고 추측하지 않는다.
실행: uv run python scripts/d1_code_table.py
"""
import csv
import re

import pandas as pd

SRC = "data/day1/d1_buyers_raw.xlsx"
OUT = "workbench/day1/outputs/d1_code_table.csv"
REVIEW = "검토 필요"

# (정규식, 코드, 근거, 확신) — 위에서부터 먼저 맞는 규칙을 쓴다. 검사 대상은 TRIM + UPPER 한 값.
RULES = [
    # 애매한 혼합 조건은 가장 먼저 걸러 낸다
    (r"^10% T/T ADVANCE \+ 90% O/A 90 DAYS$", REVIEW,
     "'10% advance' + '90% O/A 90 days' — 선수 10% · 사후송금 90%. 7종 중 30/70 분할과 비율이 다르고 순수 O/A도 아님", "낮음"),
    # 분할 송금 30/70
    (r"30\s*[/:]\s*70", "TT_SPLIT_30_70", "'30/70'(또는 '30:70') 비율 표기", "높음"),
    (r"30% T/T ADVANCE.*70% WITHIN 30 DAYS AFTER B/L", "TT_SPLIT_30_70",
     "'30% T/T advance' + '70% within 30 days after B/L'", "높음"),
    # 선수금
    (r"IN ADVANCE|BEFORE SHIPMENT", "TT_ADV", "'in advance' 또는 'before shipment'(선적 전 송금)", "높음"),
    # 신용장
    (r"신용장\s*일람불", "LC_SIGHT", "'신용장'(L/C) + '일람불'(at sight)", "높음"),
    (r"USANCE", "LC_USANCE", "'usance'(기한부) + 'L/C'", "높음"),
    (r"\bL/?C\b.*AT SIGHT|SIGHT L/?C", "LC_SIGHT", "'L/C'(LC) + 'at sight'", "높음"),
    (r"^L/?C \d+ DAYS$", "LC_USANCE",
     "'L/C' + 'N days' — 'usance' 단어는 없으나 신용장에 일수가 붙어 기한부로 판단", "낮음"),
    # 추심
    (r"\bD/?P\b", "DP", "'D/P'(DP) = Documents against Payment", "높음"),
    (r"\bD/?A(\b|\d)|DOCUMENTS AGAINST ACCEPTANCE", "DA",
     "'D/A'(DA) 또는 'Documents against acceptance'", "높음"),
    # 사후송금
    (r"\bO/?A\b|O/A\d|OA\d|OPEN (ACCOUNT|ACCT)", "OA", "'O/A'(OA) 또는 'open account'(open acct)", "높음"),
    (r"^NET \d+", "OA", "'Net N' — 청구 후 N일 내 송금(사후송금)", "높음"),
    (r"T/T \d+ DAYS AFTER B/L", "OA", "'T/T' + 'N days after B/L' — 선적 후 송금(사후송금)", "높음"),
    (r"^T/T \d+\s*DAYS$", "OA",
     "'T/T' + 'N days' — 'after/before' 단어 없음. 과정 사전 codes 시트 주석('T/T + 일수 표기는 사후송금 = O/A')에 기댐",
     "낮음"),
    # 송금 방식만 있고 시점이 없음
    (r"^T/?T$", REVIEW,
     "'T/T'(송금) 단어만 있음 — 선적 전(선수금)인지 선적 후(사후송금)인지 알 수 없음", "낮음"),
]


def note_raw(raw: str) -> str:
    """원문의 공백 · 대소문자 특이사항."""
    notes = []
    if raw != raw.lstrip():
        notes.append(f"앞 공백 {len(raw) - len(raw.lstrip())}칸")
    if raw != raw.rstrip():
        notes.append(f"뒤 공백 {len(raw) - len(raw.rstrip())}칸")
    letters = re.sub(r"[^A-Za-z]", "", raw)
    if letters and letters == letters.lower():
        notes.append("전부 소문자")
    return f" [표기: {', '.join(notes)}]" if notes else ""


def classify(raw: str):
    key = raw.strip().upper()
    for pat, code, why, conf in RULES:
        if re.search(pat, key):
            return code, why + note_raw(raw), conf
    return REVIEW, "어느 규칙에도 맞지 않음" + note_raw(raw), "낮음"


df = pd.read_excel(SRC, sheet_name="buyers", dtype=object)
raws = df["payment_terms_raw"].drop_duplicates().tolist()

ORDER = ["TT_ADV", "TT_SPLIT_30_70", "LC_SIGHT", "LC_USANCE", "DP", "DA", "OA", REVIEW]
rows = [(r, *classify(r)) for r in raws]
rows.sort(key=lambda x: (ORDER.index(x[1]), x[0].strip().upper(), x[0]))

out = pd.DataFrame(rows, columns=["원래 표기", "표준 코드", "판단 근거(어느 단어로)", "확신(높음/낮음)"])
out.to_csv(OUT, index=False, encoding="utf-8-sig", quoting=csv.QUOTE_ALL)  # 앞뒤 공백 보존을 위해 모두 따옴표

print(f"고유 표기 {len(out)}개 → {OUT}")
cnt = df["payment_terms_raw"].map(dict(zip(out["원래 표기"], out["표준 코드"])))
print("행 기준 분포:", cnt.value_counts().to_dict())
print("표기 기준 분포:", out["표준 코드"].value_counts().to_dict())
print("확신 분포:", out["확신(높음/낮음)"].value_counts().to_dict())

# 과정 코드표(data_dictionary.xlsx → payment_terms_map)와 대조
m = pd.read_excel("data/data_dictionary.xlsx", sheet_name="payment_terms_map", header=2, dtype=str)
ref = dict(zip(m["raw_upper"], m["payment_method"]))
print("\n과정 코드표와 다른 판정 / 코드표에 없는 표기:")
for r, code, why, conf in rows:
    k = r.strip().upper()
    if k not in ref:
        print(f"  [코드표에 없음] {r!r} → 내 판정 {code} ({conf})")
    elif ref[k] != code:
        print(f"  [다름] {r!r} → 내 판정 {code} / 코드표 {ref[k]}")

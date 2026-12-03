"""마감 브리핑용 시트 읽기 (읽기만) -> close_data.json"""
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import surge_sheet as S  # noqa: E402

DAY = sys.argv[1]
sh = A._open_sheet()
table = lambda t: (lambda v: [dict(zip(v[0], r)) for r in v[1:]])(sh.worksheet(t).get_all_values())
num = lambda s: (lambda x: x)(float(str(s).replace(",", "")) if str(s).replace(",", "").replace(".", "").replace("-", "").isdigit() else None)
vol = [r for r in table("거래대금상위") if r["date"] == DAY]
hist = [r for r in table("이력") if r["date"] == DAY]
stock = {r["code"]: r for r in table("종목") if r["code"]}
by = {}
for r in vol:
    by[r["code"]] = {"name": r["name"], "rank": r["rank"], "pct": r["pct"], "amount": r["amount"], "foreign": r["foreign"], "inst": r["inst"], "program": r["program"], "src": "상위30"}
for r in hist:
    d = by.setdefault(r["code"], {"name": r["name"], "rank": "", "pct": r["pct"], "amount": "", "src": "급등"})
    d.update({"foreign": r["foreign"], "inst": r["inst"], "program": r["program"]})
    d["pct_h"] = r["pct"]
    d["telegram"] = r["telegram"].lstrip("* ")
    d["theme_tg"] = S.extract_themes(d["telegram"])
    d["theme"] = stock.get(r["code"], {}).get("theme", "")
json.dump({"day": DAY, "stocks": by}, open(os.path.join(D, "close_data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(by), "종목, 텔레그램 있는 종목", sum(1 for v in by.values() if v.get("telegram")))
tg = [(v["name"], v["pct_h"], v["theme_tg"], v["telegram"][:130]) for v in by.values() if v.get("telegram")]
for t in tg[:60]:
    print(t)

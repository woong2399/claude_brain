"""어제 테마 지도 데이터 -> JSON (시트 읽기만)."""
import collections
import json
import os
import sys

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import surge_sheet as S  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
sh = A._open_sheet()
table = lambda t: (lambda v: [dict(zip(v[0], r)) for r in v[1:]])(sh.worksheet(t).get_all_values())
split = lambda s: [x.strip() for x in (s or "").split(",") if x.strip()]


def num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


vol, hist = table("거래대금상위"), table("이력")
stock = {r["code"]: r for r in table("종목") if r["code"]}
dates = sorted({r["date"] for r in vol})
day = sys.argv[1] if len(sys.argv) > 1 else dates[-1]
i = dates.index(day)
last5 = dates[max(0, i - 4): i + 1]
prev = dates[i - 1]


def themes_of(code):
    return split(stock.get(code, {}).get("theme", ""))


def top30(d):
    return sorted((r for r in vol if r["date"] == d and (num(r["rank"]) or 99) <= 30), key=lambda r: num(r["rank"]))


def surge(d):
    return [r for r in hist if r["date"] == d and (num(r["pct"]) or 0) >= 10]


def surge_themes(r):
    return split(S.extract_themes(r["telegram"].lstrip("* "))) or themes_of(r["code"])


T = top30(day)
prev_codes = {r["code"] for r in top30(prev)}
SG = surge(day)
allh = {r["code"]: r for r in hist if r["date"] == day}

# 상위30
stocks = []
for r in T:
    h = allh.get(r["code"])
    stocks.append({"rank": int(num(r["rank"])), "name": r["name"], "code": r["code"], "pct": r["pct"], "amount": num(r["amount"]),
                   "new": r["code"] not in prev_codes, "themes": themes_of(r["code"]),
                   "surge": r["code"] in {x["code"] for x in SG}, "reason": r["reason"][:80],
                   "tg": (h["telegram"].lstrip("* ")[:140] if h else "")})
total = sum(s["amount"] or 0 for s in stocks)

# 테마별 상위30 거래대금
mon = collections.defaultdict(lambda: {"n": 0, "amt": 0.0, "names": []})
unclassified = {"n": 0, "amt": 0.0, "names": []}
for s in stocks:
    if not s["themes"]:
        unclassified["n"] += 1
        unclassified["amt"] += s["amount"] or 0
        unclassified["names"].append(s["name"])
    for t in s["themes"]:
        m = mon[t]
        m["n"] += 1
        m["amt"] += s["amount"] or 0
        m["names"].append(f"{s['name']}({s['rank']})")

# 급등 테마
mv = collections.defaultdict(lambda: {"n": 0, "pcts": [], "names": []})
nothem = []
for r in SG:
    th = surge_themes(r)
    if not th:
        nothem.append({"name": r["name"], "pct": r["pct"], "amt": num(r["amount_est"])})
    for t in th:
        m = mv[t]
        m["n"] += 1
        m["pcts"].append(num(r["pct"]) or 0)
        m["names"].append(f"{r['name']} {r['pct']}%")

# 5일 흐름
flow = {}
for d in last5:
    tops = collections.Counter(t for r in top30(d) for t in themes_of(r["code"]))
    sg = collections.Counter(t for r in surge(d) for t in surge_themes(r))
    flow[d] = {"top": tops, "surge": sg}
alln = set()
for d in last5:
    alln |= set(flow[d]["top"]) | set(flow[d]["surge"])
lead = []
for t in alln:
    days_top = sum(flow[d]["top"].get(t, 0) >= 2 for d in last5)
    days_sg = sum(flow[d]["surge"].get(t, 0) >= 1 for d in last5)
    lead.append({"theme": t, "days_top2": days_top, "days_surge": days_sg,
                 "series_top": [flow[d]["top"].get(t, 0) for d in last5],
                 "series_surge": [flow[d]["surge"].get(t, 0) for d in last5]})
lead.sort(key=lambda x: (-x["days_top2"], -x["days_surge"], -sum(x["series_top"])))

# 새로 뜬 / 식은
today_t = {t for t, v in mon.items() if v["n"] >= 2} | {t for t, v in mv.items() if v["n"] >= 2}
before = set()
for d in last5[:-1]:
    before |= {t for t, c in flow[d]["top"].items() if c >= 2} | {t for t, c in flow[d]["surge"].items() if c >= 2}
new = sorted(today_t - before)
cooled = sorted(t for t in before if t not in today_t and flow[prev]["top"].get(t, 0) + flow[prev]["surge"].get(t, 0) >= 2)

# 이슈
issues = [{"name": r["name"], "pct": r["pct"], "amt": num(r["amount_est"]), "tg": r["telegram"].lstrip("* ")[:160]}
          for r in sorted(SG, key=lambda r: -(num(r["amount_est"]) or 0))[:8]]

data = {"day": day, "prev": prev, "last5": last5, "total": total, "stocks": stocks, "surge_n": len(SG),
        "new_n": sum(s["new"] for s in stocks), "both": sum(s["surge"] for s in stocks),
        "money": sorted(({"theme": t, **v} for t, v in mon.items()), key=lambda x: -x["amt"]),
        "unclassified": unclassified,
        "moved": sorted(({"theme": t, "n": v["n"], "avg": round(sum(v["pcts"]) / len(v["pcts"]), 1), "names": v["names"]}
                         for t, v in mv.items()), key=lambda x: (-x["n"], -x["avg"])),
        "surge_no_theme": nothem, "lead": lead[:12], "new": new, "cooled": cooled, "issues": issues}
path = os.path.join(OUT, "report_data.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("saved", path)
print(day, "상위30", len(stocks), "합계", round(total), "급등", len(SG), "신규", data["new_n"])
print("돈:", [(m["theme"], m["n"], round(m["amt"])) for m in data["money"][:8]], "| 미분류", unclassified["n"], round(unclassified["amt"]))
print("움직임:", [(m["theme"], m["n"], m["avg"]) for m in data["moved"][:8]], "| 테마없는 급등", len(nothem))
print("주도:", [(x["theme"], x["days_top2"], x["days_surge"]) for x in lead[:8]])
print("신규:", new, "| 식음:", cooled)

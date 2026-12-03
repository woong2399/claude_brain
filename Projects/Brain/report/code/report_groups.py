"""섹터 묶음 기준 5일 흐름 (시트 읽기만) -> report_groups.json"""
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

RULES = [("반도체·부품", ["반도체", "HBM", "MLCC"]), ("로봇·피지컬AI", ["로봇", "피지컬"]),
         ("2차전지·ESS", ["2차전지", "ESS", "전력저장"]), ("수소·연료전지", ["수소", "연료전지", "SOFC"]),
         ("전력설비·원전", ["전력", "변압기", "원자력", "SMR", "풍력"]), ("보안·양자", ["보안", "양자"]),
         ("AI·데이터센터", ["데이터센터", "인공지능"]), ("우주항공", ["우주항공"]),
         ("제약·바이오", ["제약", "바이오", "CDMO", "의료기기"]), ("금융", ["은행", "금융", "스테이블", "Low PBR"]),
         ("자동차", ["자동차", "전기차", "자율주행"]), ("조선·플랜트", ["조선", "플랜트", "해양", "MASGA"]),
         ("소비재", ["화장품", "패션"])]


def grp(theme):
    for g, keys in RULES:
        if any(k in theme for k in keys):
            return g
    return None


def num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


vol, hist = table("거래대금상위"), table("이력")
stock = {r["code"]: r for r in table("종목") if r["code"]}
dates = sorted({r["date"] for r in vol})
day = sys.argv[1]
i = dates.index(day)
last5 = dates[i - 4: i + 1]
themes_of = lambda c: split(stock.get(c, {}).get("theme", ""))


def primary(code):
    for t in themes_of(code):
        g = grp(t)
        if g:
            return g
    return "미분류" if not themes_of(code) else "기타"


def surge_themes(r):
    return split(S.extract_themes(r["telegram"].lstrip("* "))) or themes_of(r["code"])


res = {"days": last5, "groups": {}}
for d in last5:
    top = [r for r in vol if r["date"] == d and (num(r["rank"]) or 99) <= 30]
    for r in top:
        g = primary(r["code"])
        x = res["groups"].setdefault(g, {}).setdefault(d, {"top_n": 0, "top_amt": 0.0, "top_names": [], "sg_n": 0, "sg_pcts": [], "sg_names": []})
        x["top_n"] += 1
        x["top_amt"] += num(r["amount"]) or 0
        x["top_names"].append(f"{r['name']}({int(num(r['rank']))}위 {r['pct']}%)")
    for r in hist:
        if r["date"] != d or (num(r["pct"]) or 0) < 10:
            continue
        gs = {grp(t) for t in surge_themes(r)} - {None}
        if not surge_themes(r):
            gs = {"미분류"}
        for g in gs:
            x = res["groups"].setdefault(g, {}).setdefault(d, {"top_n": 0, "top_amt": 0.0, "top_names": [], "sg_n": 0, "sg_pcts": [], "sg_names": []})
            x["sg_n"] += 1
            x["sg_pcts"].append(num(r["pct"]))
            x["sg_names"].append(f"{r['name']} {r['pct']}%")
with open(os.path.join(OUT, "report_groups.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
for g, v in res["groups"].items():
    print(g, [(d[5:], v.get(d, {}).get("top_n", 0), round(v.get(d, {}).get("top_amt", 0)), v.get(d, {}).get("sg_n", 0)) for d in last5])

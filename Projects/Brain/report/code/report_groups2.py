"""섹터 묶음 5일 흐름 — 하락(마이너스) 종목은 상위 30 집계에서 뺀다 (시트 읽기만, 정규장 등락률은 야후).
사용: python report_groups2.py 2026-12-02   -> report_groups.json (기존 파일은 report_groups_all.json 으로 보관)"""
import datetime
import json
import os
import shutil
import sys
import urllib.request

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import surge_sheet as S  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (data-probe)"}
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


# ---- 야후 정규장 등락률 (코드별 1회) ----
cache = {}


def ypct(code):
    if code in cache:
        return cache[code]
    res = None
    for suf in (".KS", ".KQ"):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{code}{suf}?range=1mo&interval=1d", headers=UA), timeout=20)
            j = json.loads(r.read())["chart"]["result"][0]
            ts, cl = j["timestamp"], j["indicators"]["quote"][0]["close"]
            rows = [(datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d"), c) for t, c in zip(ts, cl) if c]
            res = {rows[k][0]: (rows[k][1] / rows[k - 1][1] - 1) * 100 for k in range(1, len(rows))}
            break
        except Exception:
            continue
    cache[code] = res
    return res


fallback = []
top_rows = {d: [r for r in vol if r["date"] == d and (num(r["rank"]) or 99) <= 30] for d in last5}
for d in last5:
    for r in top_rows[d]:
        ypct(r["code"])


def pct_of(d, r):
    y = cache.get(r["code"])
    if y and d in y:
        return y[d], "야후"
    fallback.append((d, r["name"]))
    return num(r["pct"]) or 0.0, "시트"


res = {"days": last5, "rule": "10%↑ 급등은 그대로, 상위 30은 등락률이 마이너스인 종목을 뺌(0은 포함)", "groups": {}, "excluded": {}}
blank = lambda: {"top_n": 0, "top_amt": 0.0, "top_names": [], "sg_n": 0, "sg_pcts": [], "sg_names": []}
for d in last5:
    res["excluded"][d] = []
    for r in top_rows[d]:
        p, srcname = pct_of(d, r)
        if p < 0:
            res["excluded"][d].append(f"{r['name']} {p:+.2f}%")
            continue
        g = primary(r["code"])
        x = res["groups"].setdefault(g, {}).setdefault(d, blank())
        x["top_n"] += 1
        x["top_amt"] += num(r["amount"]) or 0
        x["top_names"].append(f"{r['name']}({int(num(r['rank']))}위 {p:+.2f}%)")
    for r in hist:
        if r["date"] != d or (num(r["pct"]) or 0) < 10:
            continue
        gs = {grp(t) for t in surge_themes(r)} - {None}
        if not surge_themes(r):
            gs = {"미분류"}
        for g in gs:
            x = res["groups"].setdefault(g, {}).setdefault(d, blank())
            x["sg_n"] += 1
            x["sg_pcts"].append(num(r["pct"]))
            x["sg_names"].append(f"{r['name']} {r['pct']}%")
res["fallback_sheet_pct"] = len(fallback)
path = os.path.join(OUT, "report_groups.json")
if os.path.exists(path) and not os.path.exists(os.path.join(OUT, "report_groups_all.json")):
    shutil.copy(path, os.path.join(OUT, "report_groups_all.json"))
json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("야후 못 찾아 시트값 쓴 건수", len(fallback), fallback[:5])
for d in last5:
    print(d, "제외", len(res["excluded"][d]), res["excluded"][d][:8])
for g, v in sorted(res["groups"].items(), key=lambda kv: -kv[1].get(day, {}).get("top_amt", 0)):
    print(g, [(d[5:], v.get(d, {}).get("top_n", 0), round(v.get(d, {}).get("top_amt", 0)), v.get(d, {}).get("sg_n", 0)) for d in last5])

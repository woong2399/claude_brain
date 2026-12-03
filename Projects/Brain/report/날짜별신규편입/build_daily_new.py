"""날짜별 '거래대금 상위 50 신규 편입' 데이터 만들기 (읽기 전용: 시트 + 로컬 DB).
사용 (Storage .venv): python build_daily_new.py  ->  daily_new.json
- 신규 편입: 그날 상위 50에 있고 직전 거래일 상위 50에 없던 종목.
- 등락률(정규장): 수정주가 정규장 종가 / 그 종목의 직전 거래일 종가 - 1. 마이너스(0 미만)는 뺀다(2026-12-02 사용자 규칙), 뺀 수는 센다.
- 현재: DB 의 마지막 날짜 종가. 그 사이 최고: 편입일 이후 고가 최댓값(수정주가).
- 이슈: 그날 일지(이력 탭) 텔레그램 글. 없으면 빈 값."""
import json
import sys
from collections import defaultdict

import duckdb

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import surge_sheet as S  # noqa: E402

num = lambda s: float(str(s).replace(",", "")) if str(s).strip() not in ("", "-") else None  # noqa: E731
sh = A._open_sheet()
tab = lambda n: (lambda v: [dict(zip(v[0], r)) for r in v[1:]])(sh.worksheet(n).get_all_values())  # noqa: E731
vol, hist, stock = tab("거래대금상위"), tab("이력"), {r["code"]: r for r in tab("종목")}

top = defaultdict(dict)  # date -> code -> row
for r in vol:
    top[r["date"]][r["code"]] = r
dates = sorted(top)
issue = {(r["date"], r["code"]): r["telegram"].lstrip("* ").strip() for r in hist if r["telegram"].strip()}

con = duckdb.connect(r"C:\Users\Jinwo\Documents\storage\data\storage.duckdb", read_only=True)
codes = sorted({c for d in top.values() for c in d})
rows = con.execute("""select code, date, close, high from daily_bar
  where venue='KRX_REG' and adjusted and close > 0 and date >= '2025-12-20'
    and code in (select unnest(?::varchar[])) order by code, date""", [codes]).fetchall()
series = defaultdict(list)
for c, d, cl, hi in rows:
    series[c].append((d.isoformat(), float(cl), float(hi)))
last_date = max(r[-1][0] for r in series.values())
print("DB 마지막 날짜", last_date, "종목", len(series))

out, tot_new, tot_excl = [], 0, 0
for i in range(1, len(dates)):
    d, p = dates[i], dates[i - 1]
    new_codes = [c for c in top[d] if c not in top[p]]
    ent, excl = [], 0
    for c in new_codes:
        s = series.get(c, [])
        idx = next((k for k, x in enumerate(s) if x[0] == d), None)
        if idx is None or idx == 0:
            pct_reg = None
        else:
            pct_reg = (s[idx][1] / s[idx - 1][1] - 1) * 100
        if pct_reg is not None and pct_reg < 0:
            excl += 1
            continue
        r = top[d][c]
        e = {"c": c, "n": r["name"], "rk": int(num(r["rank"])), "amt": round(num(r["amount"]) or 0),
             "pct": round(pct_reg, 2) if pct_reg is not None else round(num(r["pct"]) or 0, 2),
             "pct_src": "정규장" if pct_reg is not None else "시트",
             "th": [t.strip() for t in (stock.get(c, {}).get("theme", "") or "").split(",") if t.strip()][:4],
             "iss": issue.get((d, c), "")}
        if idx is not None:
            p0 = s[idx][1]
            e["p0"], e["pn"] = round(p0, 2), round(s[-1][1], 2)
            e["ret"] = round((s[-1][1] / p0 - 1) * 100, 1)
            hi = max(s[idx:], key=lambda x: x[2])
            e["hi"], e["hid"] = round((hi[2] / p0 - 1) * 100, 1), hi[0]
            for n in (5, 20, 60):
                e[f"r{n}"] = round((s[idx + n][1] / p0 - 1) * 100, 1) if idx + n < len(s) else None
            e["stale"] = s[-1][0] != last_date
        ent.append(e)
    ent.sort(key=lambda e: e.get("ret", -1e9), reverse=True)
    rets = [e["ret"] for e in ent if "ret" in e]
    out.append({"d": d, "prev": p, "n_all": len(new_codes), "excl": excl, "e": ent,
                "up": sum(1 for x in rets if x > 0), "m": len(rets),
                "avg": round(sum(rets) / len(rets), 1) if rets else None,
                "best": max(rets) if rets else None, "worst": min(rets) if rets else None})
    tot_new += len(new_codes)
    tot_excl += excl
json.dump({"last": last_date, "days": out}, open("daily_new.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("일수", len(out), "신규 편입 합계", tot_new, "마이너스로 뺀 수", tot_excl, "남은", tot_new - tot_excl)
print("1/5", [(e["n"], e["pct"], e.get("ret")) for e in out[0]["e"]][:4], "제외", out[0]["excl"])

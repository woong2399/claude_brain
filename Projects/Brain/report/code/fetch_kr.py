import datetime, json, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (data-probe)"}
d = json.load(open("report_data.json", encoding="utf-8"))
day = d["day"]
def chart(sym):
    r = urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=10d&interval=1d", headers=UA), timeout=20)
    j = json.loads(r.read())["chart"]["result"][0]
    ts, q = j["timestamp"], j["indicators"]["quote"][0]
    rows = [(datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d"), q["close"][i], q["volume"][i]) for i, t in enumerate(ts) if q["close"][i]]
    return rows
out = {}
for s in d["stocks"]:
    for suf in (".KS", ".KQ"):
        try:
            rows = chart(s["code"] + suf)
            rows = [x for x in rows if x[0] <= day]
            if len(rows) >= 2 and rows[-1][0] == day:
                out[s["code"]] = {"name": s["name"], "close": rows[-1][1], "pct": round((rows[-1][1] / rows[-2][1] - 1) * 100, 2), "vol": rows[-1][2], "mkt": suf}
                break
        except Exception:
            continue
json.dump(out, open("kr_yahoo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "/", len(d["stocks"]))
for s in d["stocks"][:12]:
    y = out.get(s["code"])
    print(s["rank"], s["name"], "시트", s["pct"], "| 야후", y and y["pct"], y and y["close"])
for k in ("^KS11", "^KQ11"):
    r = chart(k.replace("^", "%5E")); print(k, r[-3:])

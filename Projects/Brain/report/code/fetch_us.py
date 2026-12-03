"""미국 시세 (Yahoo 비공식 주소, 읽기만) -> us.json"""
import datetime
import json
import os
import urllib.request

D = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (data-probe)"}
SYMS = [("다우존스", "%5EDJI"), ("S&P500", "%5EGSPC"), ("나스닥", "%5EIXIC"), ("필라델피아 반도체", "%5ESOX"), ("VIX", "%5EVIX"),
        ("S&P500 선물", "ES%3DF"), ("나스닥100 선물", "NQ%3DF"), ("원/달러", "KRW%3DX"), ("미 10년물 금리", "%5ETNX"),
        ("엔비디아", "NVDA"), ("마이크론", "MU"), ("테슬라", "TSLA"), ("비트코인", "BTC-USD")]
out = {}
for name, sym in SYMS:
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=10d&interval=1d", headers=UA), timeout=20)
        j = json.loads(r.read())["chart"]["result"][0]
        ts, cl = j["timestamp"], j["indicators"]["quote"][0]["close"]
        rows = [(datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d"), c) for t, c in zip(ts, cl) if c]
        out[name] = rows[-5:]
        print(name, rows[-3:])
    except Exception as ex:  # noqa: BLE001
        out[name] = []
        print(name, "실패", type(ex).__name__, str(ex)[:80])
json.dump(out, open(os.path.join(D, "us.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

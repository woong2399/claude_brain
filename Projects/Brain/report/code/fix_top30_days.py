"""종목 탭 top30_days 수식을 '상위 30 횟수만' 세도록 바꾸고(탭에 50위까지 있어도), 거래대금상위 탭을 점검한다."""
import collections
import sys

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import volume_fill as vf  # noqa: E402

sh = A._open_sheet()
ws = sh.worksheet("종목")
sv = ws.get_all_values()
h = {x.strip(): i for i, x in enumerate(sv[0]) if x.strip()}
upd = []
for n, r in enumerate(sv[1:], start=2):
    if len(r) > h["code"] and r[h["code"]]:
        f = vf.stock_formulas(vf._a1(n, h["code"]), vf._a1(n, h["name"]))["top30_days"]
        upd.append({"range": vf._a1(n, h["top30_days"]), "values": [[f]]})
ws.batch_update(upd, value_input_option="USER_ENTERED")
print("top30_days 수식 갱신", len(upd), "줄")

v = sh.worksheet("거래대금상위").get_all_values()
hd = {x.strip(): i for i, x in enumerate(v[0]) if x.strip()}
by = collections.Counter(r[hd["date"]] for r in v[1:] if r and r[hd["date"]])
ds = sorted(by)
print("거래대금상위:", len(v) - 1, "행,", len(ds), "일,", ds[0], "~", ds[-1])
print("하루 행 수 분포", collections.Counter(by.values()))
print("50행 아닌 날", {d: c for d, c in by.items() if c != 50})

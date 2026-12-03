"""종목 탭 복구: 앞자리 0이 빠진 코드를 바로잡고, 같은 종목의 중복 줄을 하나로 합친다. 사용: python repair_stock_tab.py [--write]
- 합치기: 코드를 6자리로 맞춘 값이 같으면 한 종목. 이름·테마·정보·메모는 비어 있지 않은 첫 값을 쓴다(충돌은 따로 출력).
- 수식 칸(top30_days·last_date·pick·diary_days·diary_last)은 새 줄 번호에 맞춰 다시 만든다."""
import csv
import os
import sys
from collections import OrderedDict

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402
import volume_fill as vf  # noqa: E402

write = "--write" in sys.argv
sh = A._open_sheet()
ws = sh.worksheet("종목")
v = ws.get_all_values()
head = [x.strip() for x in v[0]]
h = {x: i for i, x in enumerate(head)}
norm = lambda c: c.zfill(6) if c.isdigit() else c  # noqa: E731

out = r"C:\Users\Jinwo\Documents\assistant\surge\backup_sheets_2026-12-02"
with open(os.path.join(out, "종목_복구전.csv"), "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f).writerows(v)

groups = OrderedDict()
for n, r in enumerate(v[1:], start=2):
    r = (list(r) + [""] * len(head))[:len(head)]
    if r[h["code"]].strip():
        groups.setdefault(norm(r[h["code"]].strip()), []).append((n, r))

DATA = ["name", "theme", "info", "memo"]
rows, conflicts = [], []
for code, items in groups.items():
    best = {}
    for k in DATA:
        vals = [r[h[k]].strip() for _, r in items if r[h[k]].strip()]
        best[k] = vals[0] if vals else ""
        if len(set(vals)) > 1 and k != "name":
            conflicts.append((code, k, vals))
    rows.append((code, best))

print("원래 줄", len(v) - 1, "→ 합친 뒤", len(rows), " (줄인 수", len(v) - 1 - len(rows), ")")
print("값이 서로 다른 칸", len(conflicts), conflicts[:5])

new = []
for i, (code, b) in enumerate(rows, start=2):
    row = [""] * len(head)
    row[h["code"]] = "'" + code  # 앞의 ' 는 글자로 넣으라는 표시(시트에는 보이지 않음). 0 이 사라지는 것을 막는다
    for k in DATA:
        row[h[k]] = b[k]
    for k, f in vf.stock_formulas(vf._a1(i, h["code"]), vf._a1(i, h["name"])).items():
        if k in h:
            row[h[k]] = f
    new.append(row)

if not write:
    print("--write 가 없어 시트는 바꾸지 않았습니다")
    sys.exit(0)
last = len(v)
ws.batch_clear([f"A2:{vf._a1(last, len(head) - 1)}"])
ws.update(values=new, range_name=f"A2:{vf._a1(len(new) + 1, len(head) - 1)}", value_input_option="USER_ENTERED")
print("썼음:", len(new), "줄")

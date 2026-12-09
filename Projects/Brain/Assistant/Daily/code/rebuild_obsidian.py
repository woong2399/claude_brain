"""Jinwoong_daily 를 비우고 12/1~12/8 급등주(정규장 +10%)로 새로 채운다. 차트 없음.
원본: 12월1-8일_급등주.md (## 종목 | 등락률 | 거래대금 / - 이슈). 코드·테마는 시트(amount)에서.
사용: python rebuild_obsidian.py [--write]
"""
import re
import shutil
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import surge_auto as A  # noqa: E402

V = Path(r"C:\Users\Jinwo\Documents\Obsidian\Jinwoong_daily")
SRC = Path(__file__).with_name("12월1-8일_급등주.md")
WRITE = "--write" in sys.argv
WD = "월화수목금토일"
BAD = re.compile(r'[\\/:*?"<>|#^\[\]]')

sh = A._open_sheet()
hist = sh.worksheet("이력").get_all_values()[1:]
st = sh.worksheet("종목").get_all_values()
valid = {r[0].strip() for r in sh.worksheet("테마목록").get_all_values() if r and r[0].strip()}
theme_of, name_code = {}, {}
for r in st[1:]:
    d = dict(zip(st[0], r))
    c = d.get("code", "").strip().lstrip("'").zfill(6)
    theme_of[c] = [t.strip() for t in (d.get("theme") or "").split(",") if t.strip() in valid]
    if d.get("name"):
        name_code.setdefault(d["name"].strip(), c)
day_code = {(r[0], r[2].strip()): r[1].strip().lstrip("'").zfill(6) for r in hist if r[0] >= "2026-12-01"}

days, miss = [], []
for part in re.split(r"(?m)^# ", SRC.read_text(encoding="utf-8-sig"))[1:]:
    m = re.search(r"(\d+)월 (\d+)일", part)
    d = date(2026, int(m[1]), int(m[2]))
    iso = d.isoformat()
    items = []
    for name, pct, amt, iss in re.findall(r"(?m)^## (.+?) \| (.+?) \| (.+)\n- (.+)$", part):
        code = day_code.get((iso, name.strip())) or name_code.get(name.strip())
        if not code:
            miss.append(f"{iso} {name}")
        items.append({"name": name.strip(), "pct": pct.strip(), "amt": amt.strip(), "iss": iss.strip(), "code": code or ""})
    days.append((d, items))

fname, used = {}, {}
for _, items in days:
    for it in items:
        key = it["code"] or "이름:" + it["name"]
        if key not in fname:
            base = BAD.sub("_", it["name"]) or key
            if used.get(base, key) != key:
                base = f"{base}_{it['code']}"
            used[base] = fname[key] = base
        it["file"] = fname[key]

big = lambda a: int(re.sub(r"[^\d]", "", a) or 0) >= 1000  # noqa: E731  거래대금(억) 1000 이상
day_notes, hist_of = {}, defaultdict(list)
for d, items in days:
    title = f"{d:%Y.%m.%d} {WD[d.weekday()]}요일"
    out = []
    for it in items:
        link = f"[[{it['file']}]]" if it["file"] == it["name"] else f"[[{it['file']}|{it['name']}]]"
        row = f"{link} | {it['pct']} | {it['amt']}"
        out += [f"==🔴{row}==" if big(it["amt"]) else row, f"- {it['iss']}", ""]
        hist_of[it["file"]].append((d, title, it))
    day_notes[V / "일지" / f"{d:%Y-%m}" / f"{title}.md"] = "\n".join(out)

stock_notes = {}
for f, lst in hist_of.items():
    lst.sort(key=lambda x: x[0], reverse=True)
    code = lst[0][2]["code"]
    th = theme_of.get(code, [])
    from diary_themes import extract  # 테마·관련주는 일지 이슈 문장에서만
    a, b = [], []
    for _, _, it in lst:
        x, y = extract(it["iss"]); a += x; b += y
    yl = lambda k, v: [f"{k}:"] + [f'  - "{i}"' for i in dict.fromkeys(v)]  # noqa: E731
    out = ["---", f'code: "{code}"', *yl("테마", a), *yl("관련주", b), "---", "", "---", ""]
    for _, title, it in lst:
        out += [f"### {title} | {it['pct']} | {it['amt']}", f"- {it['iss']}", ""]
    stock_notes[V / "종목" / f"{f}.md"] = "\n".join(out)

print("일지", len(day_notes), "종목 블록", sum(len(i) for _, i in days), "종목 노트", len(stock_notes),
      "하이라이트", sum(t.count("==🔴") for t in day_notes.values()), "코드 못 찾음", miss)
k = next(p for p in stock_notes if p.stem == "가온칩스")
print(stock_notes[k])

if WRITE:
    for sub in ("일지", "종목", "첨부파일", ".trash"):
        if (V / sub).exists():
            shutil.rmtree(V / sub)
    for p, t in {**day_notes, **stock_notes}.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8", newline="\n")
    print("완료")





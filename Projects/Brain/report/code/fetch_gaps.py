"""빠진 날(4/6, 5/29, 8/13) 근처만 다시 읽어, 제목이 첫 줄이 아닌 글도 잡아서 tg_2026.json 에 합친다 (읽기 전용 + 그 파일만 씀)."""
import json
import re
import sys
import time
from datetime import datetime

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\daily_data")
import fetch_telegram as ft  # noqa: E402

PATH = sys.argv[1]
GAPS = sys.argv[2:]  # YYYY-MM-DD
j = json.load(open(PATH, encoding="utf-8"))
known = sorted(((int(i), p["when"][:10]) for i, p in j.items()))


def find_header(text):
    """앞 8줄 안에서 제목 줄을 찾아, 그 줄부터의 글을 돌려준다."""
    lines = text.split("\n")
    for k, ln in enumerate(lines[:8]):
        m = ft.HEADER.search(ln)
        if m:
            return int(m.group(1)), "\n".join(lines[k:])
    return None


added = 0
for gap in GAPS:
    start = datetime.fromisoformat(gap).replace(tzinfo=ft.KST)
    nxt = next((i for i, d in known if d > gap), None)
    before, pages, hit = (nxt + 1 if nxt else None), 0, []
    while pages < 40:
        url = f"https://t.me/s/{ft.CHANNEL}" + (f"?before={before}" if before else "")
        msgs = ft.parse_page(ft.get(url))
        pages += 1
        if not msgs:
            break
        for mid, when, text in msgs:
            if when.strftime("%Y-%m-%d") != gap:
                continue
            h = find_header(text)
            if h and str(mid) not in j:
                j[str(mid)] = {"when": when.isoformat(), "day": h[0], "text": h[1]}
                hit.append((mid, when.strftime("%H:%M"), h[0]))
                added += 1
        oldest = min(msgs, key=lambda m: m[0])
        if oldest[1] < start:
            break
        before = oldest[0]
        time.sleep(1.5)
    print(gap, "읽은 쪽", pages, "새로 잡은 글", hit, flush=True)
json.dump(j, open(PATH, "w", encoding="utf-8"), ensure_ascii=False)
print("합계 새 글", added, "/ 전체", len(j))

"""텔레그램 공개 채널을 since 까지 읽어 '상한가 및 급등주' 글을 JSON 으로 저장한다 (읽기 전용, 진행 상황을 로그에 남김).
사용: python fetch_tg_all.py 2026-01-01 out.json"""
import json
import sys
import time
from datetime import datetime

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\daily_data")
import fetch_telegram as ft  # noqa: E402

since = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=ft.KST)
out = sys.argv[2]
found, before, pages, oldest = {}, None, 0, None
while pages < 1500:
    url = f"https://t.me/s/{ft.CHANNEL}" + (f"?before={before}" if before else "")
    try:
        msgs = ft.parse_page(ft.get(url))
    except Exception as e:  # 일시 오류는 잠깐 쉬고 다시
        print("오류", type(e).__name__, str(e)[:80], flush=True)
        time.sleep(10)
        continue
    pages += 1
    if not msgs:
        break
    oldest = min(msgs, key=lambda m: m[0])
    for mid, when, text in msgs:
        if when < since:
            continue
        m = ft.HEADER.search(text.split("\n", 1)[0])
        if m:
            found[mid] = {"when": when.isoformat(), "day": int(m.group(1)), "text": text}
    if pages % 10 == 0:
        print(f"쪽 {pages}  가장 오래된 글 {oldest[1]:%Y-%m-%d}  일지 글 {len(found)}", flush=True)
        json.dump(found, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    if oldest[1] < since:
        break
    before = oldest[0]
    time.sleep(1.5)
json.dump(found, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(f"끝: 쪽 {pages}, 가장 오래된 글 {oldest[1]:%Y-%m-%d %H:%M}" if oldest else "끝: 글을 읽지 못함", f"일지 글 {len(found)}개", flush=True)


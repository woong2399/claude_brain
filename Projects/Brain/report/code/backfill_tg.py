"""텔레그램 일지(2026-01-01~2026-11-01)를 시트 `이력`·`종목` 탭에 채운다.
사용 (Storage .venv 로): python backfill_tg.py tg_2026.json [--dry-run]
  - 텔레그램 글에 나온 종목만 넣는다(10%↑ 급등 종목 중 글에 없는 것은 나중에).
  - 등락률·거래대금은 로컬 DB 에서, 테마는 글의 "OO 테마 상승" 문구에서만 뽑는다.
  - 이미 있는 값은 덮어쓰지 않고, 11-02 이후 날짜는 건드리지 않는다."""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\daily_data")
import fetch_telegram as ft  # noqa: E402
import surge_auto as A  # noqa: E402
import surge_sheet as S  # noqa: E402
from build_daily_json import norm_code  # noqa: E402
import re
# 옛 글은 '원익 (032940)' 한 줄, 새 글은 이름/(코드) 두 줄 — 둘 다 읽는다
BLOCK = re.compile(r"^(?P<name>[^\n]+?)[ \t]*\n?\((?P<code>[0-9A-Za-z]{6})\)[ \t]*\n?\(\s*[+↑]?\s*(?P<pct>[\d.]+)%\s*\)[ \t]*\n(?P<text>[^\n]+)", re.M)

src = Path(sys.argv[1])
dry = "--dry-run" in sys.argv
LAST = "2026-11-01"
posts_raw = json.loads(src.read_text(encoding="utf-8"))

# 날짜별 글 (기존 build_daily_json.fetch_posts 와 같은 규칙: 제목의 일 + 게시 연·월, 새 글부터 읽고 덮어씀)
posts = {}
for mid in sorted(posts_raw, key=int, reverse=True):
    p = posts_raw[mid]
    when = datetime.fromisoformat(p["when"])
    day = f"{when.year}-{when.month:02d}-{p['day']:02d}"
    t = p["text"]
    posts[day] = t.split("\n", 1)[1] if "\n" in t else ""

days = sorted(d for d in posts if "2026-01-01" <= d <= LAST)
print("날짜 수", len(days), days[:1], days[-1:], flush=True)

data_dir = A.DAILY / "data"
rows_all, n_stock, n_theme = [], 0, 0
for day in days:
    stocks = {}
    for m in BLOCK.finditer(posts[day]):
        c = norm_code(m["code"])
        stocks[c] = {"code": c, "name": m["name"].strip(), "pct": float(m["pct"]), "amount_est": None,
                     "source": "telegram", "theme": [], "issue": m["text"].strip(), "news": []}
    if not stocks:
        continue
    rows = sorted(stocks.values(), key=lambda s: -s["pct"])
    path = data_dir / f"{day}.json"
    if not dry:
        path.write_text(json.dumps({"date": day, "stocks": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        tmp = Path(__file__).parent / "dry_json"
        tmp.mkdir(exist_ok=True)
        path = tmp / f"{day}.json"
        path.write_text(json.dumps({"date": day, "stocks": rows}, ensure_ascii=False), encoding="utf-8")
    out, n_tg, locked = S.build_day(path, use_db=True)
    out = [r[:5] + [S.extract_themes((r[6] or "").lstrip("* ")), r[6].lstrip("* "), ""] for r in out]
    n_stock += len(out)
    n_theme += sum(1 for r in out if r[5])
    if locked:
        print(f"{day}: DB 잠김 — 등락률·거래대금은 빈칸으로 둠", flush=True)
    rows_all += out
print(f"행 {len(rows_all)}, 테마가 뽑힌 행 {n_theme}", flush=True)

A.sheet_sync(rows_all, dry)
if not dry:
    A.fill_blank_values(False)
    try:
        import lists_sync
        A.log(lists_sync.run(False))
    except Exception as e:
        A.log(f"목록 동기화 오류: {type(e).__name__}: {str(e)[:300]}")
print("끝", "(dry-run)" if dry else "", flush=True)

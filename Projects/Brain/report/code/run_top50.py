"""2026-01-01~12-02 평일의 거래대금 상위 50을 시트 `거래대금상위` 탭에 채운다. 사용: python run_top50.py [--dry-run]"""
import sys
from datetime import date, timedelta

sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import volume_fill as vf  # noqa: E402

d, end, days = date(2026, 1, 1), date(2026, 12, 2), []
while d <= end:
    if d.weekday() < 5:
        days.append(d.isoformat())
    d += timedelta(days=1)
print("평일 수", len(days), flush=True)
ok = vf.fill(days, dry="--dry-run" in sys.argv)
print("결과", ok, flush=True)

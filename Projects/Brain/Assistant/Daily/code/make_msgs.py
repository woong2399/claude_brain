import re,sys,time,duckdb
from datetime import date
sys.path.insert(0,r"C:\Users\Jinwo\Documents\assistant\surge")
sys.path.insert(0,r"C:\Users\Jinwo\Documents\assistant\daily_data")
import fetch_telegram as ft, surge_auto as A
BLOCK=re.compile(r"^(?P<name>[^\n]+?)[ \t]*\n?\((?P<code>[0-9A-Za-z]{6})\)[ \t]*\n?\(\s*[+↑]?\s*(?P<pct>[\d.]+)%\s*\)[ \t]*\n(?P<text>[^\n]+)",re.M)
DAYS=["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07"]
iss={}
# 1) 시트 이력
for r in A._open_sheet().worksheet("이력").get_all_values()[1:]:
    if r[0] in DAYS and r[6].strip(): iss[(r[0],r[1].zfill(6))]=r[6].lstrip("* ").strip()
# 2) 텔레그램 일지 글
before=None; found={}
for _ in range(40):
    m=ft.parse_page(ft.get("https://t.me/s/tazastock"+(f"?before={before}" if before else "")))
    if not m: break
    for mid,when,text in m:
        h=ft.HEADER.search("\n".join(text.split("\n")[:8]))
        if h:
            d=f"{when.year}-{when.month:02d}-{int(h.group(1)):02d}"
            if d in DAYS:
                found[d]=len(BLOCK.findall(text))
                for b in BLOCK.finditer(text): iss.setdefault((d,b["code"]),b["text"].lstrip("* ").strip())
    old=min(m,key=lambda x:x[0]); before=old[0]
    if old[1].date()<date(2026,12,1): break
    time.sleep(1.5)
print("텔레그램 글",sorted(found.items()))
con=duckdb.connect(r"C:\Users\Jinwo\Documents\storage\data\storage.duckdb",read_only=True)
msgs=[];total=0
for d in DAYS:
    rows=con.execute("""with x as (select code,date,close,amount_est,lag(close) over(partition by code order by date) prev
      from daily_bar where venue='KRX_REG' and adjusted and close>0 and date<=?)
      select x.code,s.name,(x.close*1.0/x.prev-1)*100,x.amount_est from x join stocks s using(code)
      where x.date=? and x.prev>0 and x.close*1.0/x.prev-1>=0.10 order by 3 desc""",[d,d]).fetchall()
    total+=len(rows)
    m,dd=int(d[5:7]),int(d[8:])
    head=f"📅 {m}월 {dd}일 · 정규장 +10% 이상 {len(rows)}종목"
    cur=head; k=0
    for c,n,p,a in rows:
        amt="-" if a is None else f"{a/100:,.0f}억"
        t=iss.get((d,c))
        k+=bool(t)
        b=f"## {n} | +{p:.2f}% | {amt}\n- {t or '일지 이슈 없음'}"
        if len(cur)+len(b)+2>3900:
            msgs.append(cur); cur=f"📅 {m}월 {dd}일 (이어서)"
        cur+="\n\n"+b
    msgs.append(cur)
    print(d,len(rows),"이슈 있음",k,"거래대금 없음",sum(1 for r in rows if r[3] is None))
import json
json.dump(msgs,open("surge_msgs.json","w",encoding="utf-8"),ensure_ascii=False)
print("합계",total,"메시지",len(msgs),"최대길이",max(map(len,msgs)))
print(msgs[0][:900])

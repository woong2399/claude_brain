"""마감 브리핑 12-02 (저녁 6시 기준: 수급·텔레그램 비어 있음) -> closing_1202.html"""
import html
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import gen_daily as gd  # noqa: E402  (JSON 은 12-02 로 갱신된 상태)
import re  # noqa: E402

EXTRA = re.search(r'EXTRA = """(.*?)"""', open(os.path.join(D, "gen_two.py"), encoding="utf-8").read(), re.S).group(1)
HEAD = '<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;600;700;900&display=swap">\n'


def sect(n, title, badge, body):
    return f'<section><h2><span class="no">{n}</span>{title} <span class="badge">{badge}</span></h2>{body}</section>'


e, pct, src, eok = html.escape, gd.pct, gd.src, gd.eok
data = gd.data
Y = json.load(open(os.path.join(D, "kr_yahoo.json"), encoding="utf-8"))
cd = json.load(open(os.path.join(D, "close_data.json"), encoding="utf-8"))["stocks"]
assert data["day"] == "2026-12-02", data["day"]


def py(s):
    y = Y.get(s["code"])
    return (y["pct"], "") if y else (float(s["pct"]), "*")


def pcts(v, mark=""):
    return pct(f"{v:.2f}") + mark


# 그룹별 상위 30 종목 (정규장 시세 기준 등락률)
def group_names(g, k=4):
    xs = [s for s in data["stocks"] if gd.primary(s["themes"]) == g and py(s)[0] >= 0]
    return ", ".join(f'{s["name"]}({s["rank"]}위 {py(s)[0]:+.2f}%{py(s)[1]})' for s in xs[:k])


lead_rows = ""
for g in gd.lead + gd.rise:
    x = gd.g12[g]
    tag = '<i class="tg" style="background:var(--rise);color:var(--risefg)">부상</i>' if g in gd.rise else ""
    lead_rows += f'<tr><td><b>{e(g)}</b>{tag}</td><td class="r">{x["top_n"]}종목 · {eok(x["top_amt"])}</td><td>{e(group_names(g))}</td></tr>'

new_all = [s for s in data["stocks"] if s["new"]]
new = [s for s in new_all if py(s)[0] >= 0]
new_down = [s for s in new_all if py(s)[0] < 0]
new_down_txt = ", ".join(f'{s["name"]} {py(s)[0]:+.2f}%' for s in new_down)
new_rows = "".join(
    f'<tr><td><b>{e(s["name"])}</b></td><td class="r">{s["rank"]}위</td><td class="r">{pcts(*py(s))}</td><td>{e(gd.primary(s["themes"]))}</td><td class="r">{eok(s["amount"])}</td></tr>'
    for s in new)
new_by = {}
for s in new:
    new_by.setdefault(gd.primary(s["themes"]), []).append(s["name"])
pw = new_by.get("전력설비·원전", [])

surge = sorted(((v["name"], float(v["pct_h"])) for v in cd.values() if v.get("pct_h") and float(v["pct_h"]) >= 10), key=lambda x: -x[1])
surge_names = ", ".join(f"{n} {p:+.2f}%" for n, p in surge[:14])
n_up = sum(1 for _, p in surge if p >= 29.9)

GJ = json.load(open(os.path.join(D, "report_groups.json"), encoding="utf-8"))
assert "excluded" in GJ, "report_groups2.py 로 만든 하락 제외 집계가 필요합니다"
prev_pw = GJ["groups"]["전력설비·원전"]["2026-12-01"]
tot_up = sum(v.get("2026-12-02", {}).get("top_amt", 0) for v in GJ["groups"].values())
tot_prev_up = sum(v.get("2026-12-01", {}).get("top_amt", 0) for v in GJ["groups"].values())
cnt_up = sum(v.get("2026-12-02", {}).get("top_n", 0) for v in GJ["groups"].values())
cnt_down = len(GJ["excluded"]["2026-12-02"])
excl_txt = ", ".join(GJ["excluded"]["2026-12-02"])
semi_up = GJ["groups"]["반도체·부품"]["2026-12-02"]["top_amt"]

HEADS = [("[마감시황] 코스피, 외국인 매수에 5거래일 연속 상승…5340선 회복", "뉴스핌", "https://www.newspim.com/news/view/20261202001089"),
         ("코스피, 외국인 9,540억원 순매수에 5거래일 연속 상승 마감", "국제뉴스", "https://www.gukjenews.com/news/articleView.html?idxno=3770107"),
         ("코스피, 외국인 9540억원 순매수에 5340선 상승 마감...반도체·전력설비주 강세", "핀포인트뉴스", "https://www.pinpointnews.co.kr/news/articleView.html?idxno=510486"),
         ("외국인이 밀어올리는 코스피…나흘간 6조 담았다", "네이트뉴스", "https://m.news.nate.com/view/20261202n26369"),
         ("코스닥, 0.48P 오른 732.20 마감(0.07%↑)", "아시아경제", "https://view.asiae.co.kr/article/2026120215350669905"),
         ("[마감분석] KBI메탈 가격제한폭까지 오르며 5090원 마감", "재경일보", "https://news.jkn.co.kr/post/1140229"),
         ("[마감분석] 카페24, 특별한 공시 없이 21.75% 급등 마감", "재경일보", "https://news.jkn.co.kr/post/1140232"),
         ("[서울데이터랩] 코스닥, 장 초반 2% 넘게 상승…반도체주 강세에 746.72", "서울신문", "https://www.seoul.co.kr/news/economy/securities/2026/12/02/20261202500046")]
heads_html = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(t)}</a> <span class="sub">— {e(s)}</span></li>' for t, s, u in HEADS)

S_KR = src(("뉴스핌", "https://www.newspim.com/news/view/20261202001089"), ("국제뉴스", "https://www.gukjenews.com/news/articleView.html?idxno=3770107"),
           ("시사저널e", "https://www.sisajournal-e.com/news/articleView.html?idxno=425490"), ("핀포인트뉴스", "https://www.pinpointnews.co.kr/news/articleView.html?idxno=510486"))
S_KQ = src(("아시아경제", "https://view.asiae.co.kr/article/2026120215350669905"), ("이투데이", "https://www.etoday.co.kr/news/view/2655939"))
S_SUR = src(("재경일보(KBI메탈)", "https://news.jkn.co.kr/post/1140229"), ("재경일보(카페24)", "https://news.jkn.co.kr/post/1140232"))
S_FLOWN = src(("네이트뉴스", "https://m.news.nate.com/view/20261202n26369"), ("네이트뉴스(시황)", "https://m.news.nate.com/view/20261202n26580"))

page = f"""<title>마감 브리핑 12-02</title>
{HEAD}<style>{gd.css}{EXTRA}</style>
<main>
<header><p class="eb">2026-12-02 (수) 마감 · 저녁 6시 기준 (시트 수급·텔레그램은 집계 전)</p><h1>마감 브리핑</h1></header>

<div class="story"><h2>오늘 시장 이야기</h2>
<p>코스피는 <b>5,348.86(+1.22%)로 5거래일 연속 올랐습니다.</b> 장중에는 5,461(+3.3%)까지 치솟았다가 오후에 상승분 일부를 반납했습니다. 코스닥은 732.20(+0.07%)로 거의 제자리였고, 장중에 749.84까지 올랐다가 729.75까지 밀릴 만큼 크게 흔들렸습니다.</p>
<p><b>이번에도 돈과 지수는 외국인과 반도체 대형주였습니다.</b> 외국인이 코스피에서 약 9,540억 원을 순매수했고(집계에 따라 8,056억), 기관은 약 9,951억 원, 개인은 약 8,448억 원을 팔았습니다. 거래대금 상위 30 중 <b>오른 {cnt_up}종목</b>(하락 {cnt_down}종목은 뺐습니다)의 합계는 {eok(tot_up)}로 어제({eok(tot_prev_up)})보다 줄었고, 그중 {semi_up / tot_up:.0%}({eok(semi_up)})가 반도체·부품입니다.</p>
<p><b>어제와 다른 점은 전력·전선입니다.</b> 거래대금 상위에 새로 들어온 {len(new_all)}종목 중 {", ".join(pw)}이 전력설비·원전으로 분류되고, 시트에 테마가 없는 대원전선(상한가 +29.95%, 5위)과 대한전선도 들어왔습니다(이름 기준으로 전선 업체). 전력설비·원전 섹터는 상위 30 종목 수가 어제 {prev_pw["top_n"]}개에서 오늘 {gd.g12["전력설비·원전"]["top_n"]}개로, 거래대금이 {eok(prev_pw["top_amt"])}에서 {eok(gd.g12["전력설비·원전"]["top_amt"])}로 늘었습니다. 판정 기준으로는 이미 이틀 연속 2종목 이상이라 "새로 부상"에서는 빠졌고, 자리를 잡아 가는 중으로 보입니다. 어제 급등하던 로봇·연료전지는 오늘 급등이 각 1종목으로 잠잠했습니다.</p>
<p><b>이유를 알 수 없는 급등이 많았습니다.</b> 10%↑ 급등 {data["surge_n"]}종목 중 {len(data["surge_no_theme"])}종목은 테마가 없고, 상한가에 가까운 종목이 {n_up}개입니다(선도전기, 석경에이티, 대원전선 등). 텔레그램 글이 아직 집계되지 않아 이유를 붙이지 못했습니다.</p>
<p><b>한 줄 요약:</b> 어제처럼 외국인과 반도체 대형주가 지수를 끌었고, 오늘은 거기에 전선·전력설비 쪽 상한가가 새로 더해진 장이었습니다.</p>
<p class="note">위 연결은 시트 숫자와 기사를 이은 제 해석입니다. 전선·전력설비 급등의 이유는 확인하지 못했습니다.</p>
<ul class="tl"><li><b>① 장중</b>코스피 5,461까지(+3.3%), 코스닥 749.84까지</li><li><b>② 오후</b>상승분 반납, 코스닥은 729.75까지 밀림</li><li><b>③ 마감</b>코스피 5,348.86(+1.22%), 외국인 약 9,540억 순매수</li></ul></div>

{sect("1", "오늘 시장을 이끈 주도 테마와 관련주", "시트 + 시세", f'''<table class="tt"><tr><th>주도 테마</th><th class="r">상위 30 안</th><th>관련주(순위, 정규장 등락률)</th></tr>{lead_rows}</table>
<p class="sm2"><b>상위 30 중 등락률이 마이너스인 종목은 집계에서 뺐습니다</b>(오늘 {cnt_down}종목: {e(excl_txt)}). 0%는 포함합니다. 최근 5거래일 기준 판정이라 섹터 이름과 기준은 제가 정했습니다. 등락률은 야후 정규장 종가 기준이고, 별표(*)는 야후에서 못 찾아 시트 값을 쓴 것입니다.</p>
<div class="scroll" style="margin-top:12px">{gd.heat}</div>
<p class="sm2">큰 숫자는 상위 30에 든 종목 수, 빨간 ▲는 10%↑ 급등 수, 진한 색은 거래대금 큼.</p>
<p class="src">출처: 시트 amount의 거래대금상위·이력·종목 탭, 시세 Yahoo Finance(비공식)</p>''')}

{sect("2", "시장에 영향을 준 주요 뉴스", "검색", f'''<ul class="watch">
<li><b>외국인 순매수가 지수를 이끌었습니다.</b> 코스피 외국인 약 9,540억 원 순매수(일부 8,056억), 기관 -9,951억, 개인 -8,448억. "외국인이 나흘간 6조 원을 담았다"는 보도(제목)도 있습니다. 반도체 대형주(삼성전자, SK하이닉스)가 상승을 이끌었다는 분석입니다.</li>
<li><b>반도체 소재·부품·장비와 전력설비·초전도체가 강세였습니다.</b> 심텍, 이오테크닉스, 주성엔지니어링, 리노공업이 반도체 소부장을 이끌었고, 선도전기는 +30.00%(4,095원), 모비스는 상한가(3,215원)로 마감했습니다.</li>
<li><b>코스닥은 지수보다 개별 종목 장이었습니다.</b> 외국인 +1,826억 순매수, 기관 -1,407억·개인 -385억. KBI메탈이 공시 없이 상한가(+29.85%, 5,090원), 카페24가 공시 없이 +21.75%(16,960원).</li></ul>
<h3 style="font-size:14px;margin:14px 0 4px">주요 헤드라인</h3><ul class="watch">{heads_html}</ul>
<p class="gap">확인하지 못함: 선도전기·모비스·대원전선 상한가의 이유(날짜가 맞는 기사가 없었음). 오늘 로봇·연료전지 관련 기사. 외국인 금액은 9,540억과 8,056억으로 집계 기준이 엇갈림. 수치는 마감 직후 잠정 집계.</p>
<p class="src">출처: {S_KR} · {S_KQ} · {S_SUR} · {S_FLOWN}</p>''')}

{sect("3", "프로그램·기관·외인 상위", "시장 합계는 검색 · 종목별은 집계 전", f'''<div class="kv"><div><small>코스피 외국인</small><b>약 +9,540억</b><span class="sub">일부 집계 8,056억</span></div><div><small>코스피 기관</small><b>약 -9,951억</b></div><div><small>코스피 개인</small><b>약 -8,448억</b></div></div>
<p class="gap" style="font-size:14px"><b>종목별 프로그램·기관·외인 상위는 아직 비어 있습니다.</b> 시트의 foreign·inst·program 칸이 12-02 줄에 0건(19:16 확인)이어서, 21시 수집 이후에 확정됩니다. 오늘 밤 최종본이 나오면 채우겠습니다.</p>
<ul class="watch"><li>일부 보도는 외국인 순매수 상위로 SK하이닉스와 삼성전자를 꼽았습니다.</li><li>코스닥은 외국인 +1,826억, 기관 -1,407억, 개인 -385억.</li></ul>
<p class="src">출처: {S_KR} · {S_KQ}</p>''')}

{sect("4", "거래대금 상위에 새로 들어온 종목", "시트 + 시세", f'''<table class="tt"><tr><th>종목</th><th class="r">순위</th><th class="r">등락률</th><th>섹터</th><th class="r">거래대금</th></tr>{new_rows}</table>
<p class="sm2">전 거래일(12-01) 상위 30에 없던 {len(new_all)}종목 중 <b>오른 {len(new)}종목</b>입니다. 하락한 {len(new_down)}종목({e(new_down_txt)})은 뺐습니다. 등락률은 정규장 종가(야후), 거래대금은 시트의 16시 수집 값(잠정)입니다.</p>''')}

{sect("5", "이슈 정리", "집계 전", f'''<p class="gap" style="font-size:14px"><b>12-02 텔레그램 글이 시트에 아직 없습니다</b>(이력 탭 39종목 모두 비어 있음, 19:16 확인). 21시 수집 뒤 채워집니다.</p>
<p style="margin:10px 0 4px"><b>그동안 급등한 종목(10%↑, 이력 탭 등락률, 이유는 확인 전)</b></p>
<p class="sub">{e(surge_names)} …</p>
<p class="sm2">12-01 텔레그램 이슈는 <a href="https://claude.ai/artifact/MpsWqU2xE2NAdoCAvdwANp" target="_blank" rel="noopener">12-01 마감 브리핑</a>에 있습니다.</p>''')}

<section class="notes"><h2>자료와 한계</h2><ul>
<li><b>오늘 저녁 6시 시점의 시트 상태:</b> 순위·거래대금·등락률은 채워져 있고, 수급 칸(foreign·inst·program)과 텔레그램 글은 비어 있습니다. 그래서 3번은 시장 합계만, 5번은 "집계 전"으로 표시했습니다.</li>
<li><b>시트 등락률이 정규장과 다릅니다.</b> 거래대금상위 탭 기준 SK하이닉스 +0.47%, 대원전선 +25.92%이고, 야후 정규장은 +2.46%, +29.95%입니다. 같은 종목의 이력 탭 값(대원전선 +29.95%)은 정규장과 같았습니다. 이 브리핑은 정규장 시세(야후)와 이력 탭 값을 썼고, 거래대금상위 탭의 거래대금은 잠정으로 봅니다. 원인은 확인하지 못했습니다.</li>
<li><b>대원전선, 대한전선, 선도전기 등은 시트에 테마가 없어</b> 섹터 집계에서 "미분류"로 잡혔습니다. 이름은 전선·전력기기 업체로 보이지만 제가 테마를 붙이지는 않았고, 그래서 전력설비·원전 숫자는 실제보다 작게 나옵니다.</li>
<li><b>주도 테마 집계 규칙:</b> 상위 30 중 등락률이 마이너스인 종목은 종목 수와 거래대금에서 뺐습니다(5일 모두 같은 규칙). 등락률은 야후 정규장 종가이고, 야후에서 못 찾은 4건은 시트 값을 썼습니다. 10%↑ 급등 종목은 원래 상승 종목이라 그대로입니다.</li>
<li>시세는 야후의 비공식 일봉 주소로 읽었고 코스피·코스닥 지수는 기사와 일치했습니다.</li>
<li>섹터 이름, 주도·부상 기준, 이야기 문단은 제가 정한 것입니다. 투자 권유가 아닙니다.</li></ul></section>
</main>"""
out = os.path.join(D, "closing_1202.html")
open(out, "w", encoding="utf-8").write(page)
print("saved", len(page), "lead", gd.lead, "rise", gd.rise, "new_by", new_by)

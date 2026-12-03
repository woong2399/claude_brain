"""장전 브리핑 + 마감 브리핑 (스토리 먼저) -> premarket.html, closing.html"""
import html
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import gen_daily as gd  # noqa: E402

e, pct, src, eok = html.escape, gd.pct, gd.src, gd.eok
us = json.load(open(os.path.join(D, "us.json"), encoding="utf-8"))
cd = json.load(open(os.path.join(D, "close_data.json"), encoding="utf-8"))["stocks"]
data = gd.data

EXTRA = """
.story{background:var(--sf);border:1px solid var(--line);border-left:4px solid var(--bar);border-radius:10px;padding:18px 18px 14px}
.story h2{margin-bottom:8px}
.story p{margin:0 0 10px;font-size:16px;line-height:1.75}
.story .note{font-size:12.5px;color:var(--mut);margin:0}
.tl{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.tl li{background:var(--barbg);border-radius:8px;padding:9px 10px;font-size:13.5px;min-width:0}
.tl b{display:block;font-size:12px;color:var(--mut);margin-bottom:2px}
.watch{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:6px;font-size:14.5px}
.tt{width:100%;border-collapse:collapse;font-size:14px}.tt td,.tt th{padding:6px 6px;border-top:1px solid var(--line);text-align:left}
.tt th{font-size:12px;color:var(--mut);font-weight:600;border-top:0}
.tt td.r,.tt th.r{text-align:right}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.sm2{font-size:12.5px;color:var(--mut);margin:6px 0 0}
@media (max-width:600px){.tl{grid-template-columns:1fr}.two{grid-template-columns:1fr}.story p{font-size:15.5px}}
"""
HEAD = '<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;600;700;900&display=swap">\n'


def last2(rows):
    return rows[-1][1], (rows[-1][1] / rows[-2][1] - 1) * 100


def usrow(name, fmt="{:,.2f}", yld=False):
    r = us[name]
    r1 = [x for x in r if x[0] <= "2026-12-01"]
    v, p = last2(r1)
    chg = f'{r1[-2][1]:.2f}% → ' if yld else ""
    return v, p, chg


def tr_us(name, yld=False):
    v, p, _ = usrow(name)
    d = f"{us[name][0][0]}"
    pv = us[[k for k in us if k == name][0]]
    if yld:
        prev = [x for x in pv if x[0] <= "2026-12-01"][-2][1]
        return f'<tr><td>{e(name)}</td><td class="r"><b>{v:.3f}%</b></td><td class="r">전일 {prev:.3f}%</td></tr>'
    return f'<tr><td>{e(name)}</td><td class="r"><b>{v:,.2f}</b></td><td class="r">{pct(f"{p:.2f}")}</td></tr>'


def sect(n, title, badge, body):
    return f'<section><h2><span class="no">{n}</span>{title} <span class="badge">{badge}</span></h2>{body}</section>'


# ============================== 장전 ==============================
us_rows = "".join(tr_us(n) for n in ["다우존스", "S&P500", "나스닥", "필라델피아 반도체", "엔비디아", "마이크론", "테슬라", "VIX", "S&P500 선물", "나스닥100 선물", "원/달러", "비트코인"]) + tr_us("미 10년물 금리", yld=True)
S_US = src(("SBS Biz", "https://biz.sbs.co.kr/article/20000350215"), ("네이트뉴스", "https://m.news.nate.com/view/20261202n02928"), ("뉴스핌", "https://www.newspim.com/news/view/20261201001404"), ("서플", "https://supple.kr/news/cmx5bl15kef0oqv7iy1c19ue6"))
S_AMD = src(("재경일보(AMD)", "https://news.jkn.co.kr/post/1139223"), ("재경일보(브로드컴)", "https://news.jkn.co.kr/post/1139342"), ("인포스탁데일리", "https://kr.investing.com/news/stock-market-news/article-2195562"))
S_NIGHT = src(("손물(야간선물)", "https://sonmul.co.kr/news/2026-12-02"), ("톱스타뉴스", "https://www.topstarnews.net/news/articleView.html?idxno=16291067"))
S_AFTER = src(("와이드경제(세미파이브)", "https://www.widedaily.com/news/articleView.html?idxno=305260"), ("네이트 기업공시 12-01", "https://news.nate.com/view/20261201n26415"), ("서플(마벨 실적 전망)", "https://supple.kr/news/cmx58q0uw94g0qv7iuwil2tpn"), ("아시아투데이(국민성장펀드)", "https://www.asiatoday.co.kr/kn/view.php?key=20261202010000818"))

pre = f"""<title>장전 브리핑</title>
{HEAD}<style>{gd.css}{EXTRA}</style>
<main>
<header><p class="eb">2026-12-02 (수) 장전 · 샘플 (미국 12-01 마감, 한국 야간선물 마감 기준)</p><h1>장전 브리핑</h1></header>

<div class="story"><h2>간밤 이야기</h2>
<p>어제 미국 증시는 <b>AI·반도체 주가 다시 뛰면서</b> 3대 지수가 모두 올랐습니다. 필라델피아 반도체지수가 하루에 <b>+4.7%</b>, 3거래일 연속 올랐고 엔비디아(+2.7%), AMD(+8.4%), 마이크론(+6.0%)이 앞장섰습니다.</p>
<p>기사들이 꼽은 계기는 두 가지입니다. <b>트럼프 대통령이 정부의 엔비디아 지분 인수 방안을 거론했다</b>는 보도와, 젠슨 황 CEO가 하원 의원들에게 비공개로 설명한 일입니다. 부담 요인도 있었습니다. <b>10년물 금리가 4.92%에서 5.05%로 올라 5%를 넘었고</b>, 국제유가(WTI)도 약 4.9% 올랐습니다.</p>
<p>이 분위기가 한국 야간선물에 그대로 이어졌습니다. 코스피200 야간선물은 <b>+2.38%(840.05)</b>로 마감해, 어제 5,284.58에 마감한 코스피는 오늘 <b>올라서 출발할 가능성이 큰</b> 상황입니다.</p>
<p class="note">위 연결(미국 반도체 랠리 → 야간선물 → 오늘 개장)은 기사에서 읽은 배경을 이은 설명이고, 원인이라고 증명된 것은 아닙니다.</p>
<ul class="tl"><li><b>① 미국 마감</b>반도체 +4.7%, 3대 지수 상승, 10년물 5% 위</li><li><b>② 야간선물 마감</b>840.05 (+2.38%)</li><li><b>③ 오늘 한국장</b>갭 상승 출발 가능성</li></ul></div>

<section><h2>오늘 볼 점</h2><ol class="watch">
<li>반도체 랠리가 한국 대형주(삼성전자, SK하이닉스)로 이어지는지, 외국인 순매수가 계속되는지</li>
<li>금리(10년물 5% 위)와 유가 상승이 부담으로 커지는지</li>
<li>미국 정부의 엔비디아 지분 관련 보도와 목요일 상원 청문회(황 CEO)</li>
<li>마벨 테크놀로지 장 마감 후 실적에 AI 반도체 주가가 어떻게 반응하는지</li></ol></section>

{sect("1", "미국 시장의 동태", "시세 Yahoo(비공식) + 기사", f'''<table class="tt"><tr><th>항목</th><th class="r">12-01 종가</th><th class="r">전일 대비</th></tr>{us_rows}</table>
<p class="sm2">한눈에: 반도체(+4.7%)가 가장 강했고 금리와 유가가 올랐습니다. 변동성지수(VIX)는 21.96에서 19.26으로 내려 불안이 줄었습니다. 12-02 장중 값은 마감이 아니라서 뺐습니다.</p>
<p class="src">출처: 시세 Yahoo Finance 일봉(비공식 주소) · 기사 {S_US}</p>''')}

{sect("2", "미국에서 주요 뉴스 3가지", "검색", f'''<ul class="watch">
<li><b>정부의 엔비디아 지분 인수 방안 거론:</b> 인터넷 매체 세마포의 보도로 알려졌고, 같은 날 젠슨 황 CEO가 하원 의원 대상 비공개 브리핑을 했습니다. 엔비디아 +2.7%. 황 CEO의 상원 은행위원회 공개 청문회가 목요일로 예정돼 있다고 합니다.</li>
<li><b>AI 반도체 동반 급등:</b> 필라델피아 반도체 +4.7%. AMD는 웨이모와 다년 공급 계약으로 +8.4%(463.69달러), 브로드컴은 5%대 상승. 마벨은 정규장 마감 후 실적을 발표했습니다(예상 매출 31.5억~32억 달러).</li>
<li><b>금리·유가 부담:</b> 10년물 금리가 5%를 다시 넘었고 WTI는 +4.87%(86.41달러). 일부 보도는 위험자산 선호로 국채가 팔렸다고 해석해 금리 방향 해석이 엇갈립니다.</li></ul>
<p class="gap">확인하지 못함: 연준 관련 발언과 금리 결정. 마벨 실적 결과(검색 시점에 나온 기사가 전망뿐).</p>
<p class="src">출처: {S_US} · {S_AMD}</p>''')}

{sect("3", "한국시장 야간선물 동태", "검색", f'''<table class="tt"><tr><th>항목</th><th class="r">값</th><th class="r">비고</th></tr>
<tr><td>코스피200 야간선물 마감</td><td class="r"><b>840.05</b></td><td class="r">{pct("2.38")}</td></tr>
<tr><td>직전 주간(정규장) 선물 종가</td><td class="r"><b>820.50</b></td><td class="r">{pct("1.52")} (당일)</td></tr>
<tr><td>야간 시가 / 고가 / 저가</td><td class="r">821.75 / 840.75 / 820.30</td><td class="r"></td></tr>
<tr><td>(참고) 03:40 시점</td><td class="r">832.35</td><td class="r">{pct("1.44")}</td></tr></table>
<p class="sm2">흐름: 야간 시가가 직전 종가 부근(821.75)에서 시작해 새벽으로 갈수록 올라 마감 직전 고점에 가깝게 끝났습니다. 03:40에는 +1.44%였는데 마감에는 +2.38%로 더 커졌습니다.</p>
<p class="gap">주의: 야간선물 수치는 손물(시세 정보 사이트) 한 곳과 뉴스 요약 사이트 등에서 일치했지만 공식 거래소 값과 대조하지 못했습니다.</p>
<p class="src">출처: {S_NIGHT}</p>''')}

{sect("4", "장 마감 이후부터 나온 주요 뉴스", "검색", f'''<ul class="watch">
<li><b>미국 정부의 엔비디아 지분 취득 가능성</b>이 부각되며 미국 반도체·AI 주가 저가 매수세와 함께 올랐다는 보도.</li>
<li><b>세미파이브</b>가 데이터센터용 ASIC 설계·개발 287억 원 수주를 공시, <b>아이에스티이</b>가 SK하이닉스와 62억 원 장비 계약, <b>한컴</b>이 200억 원 자사주 소각과 주당 600원 배당 결정.</li>
<li><b>국민성장펀드</b> 정책성 펀드 7.2조 원 조기 결성, 12월 투자 본격화(금융위 12-02 발표). 내년 지원 대상에 우주항공·양자 추가.</li>
<li>여당 의원이 반도체 초과세수를 국민에게 나누자는 "K보너스" 방안을 거론했다는 보도(제목 수준, 세부 확인 못함).</li></ul>
<p class="gap">확인하지 못함: 위 기사들의 정확한 발행 시각. 검색에 "15:30 이후" 필터가 없어, 12-01 마감 이후에 나온 것인지 일부는 장중 공시일 수 있습니다.</p>
<p class="src">출처: {S_AFTER}</p>''')}

<section class="notes"><h2>자료와 한계</h2><ul>
<li>미국 시세는 Yahoo의 비공식 일봉 주소로 읽었고, 지수·종목 값이 기사와 일치함을 확인했습니다. 약관상 보장된 방식은 아닙니다.</li>
<li>야간선물, 뉴스는 모두 웹 검색입니다. 출처 신뢰도는 매체마다 달라 중요한 값은 공식 자료 대조가 필요합니다.</li>
<li>"간밤 이야기"의 인과 연결과 "오늘 볼 점"은 제가 쓴 해석입니다. 투자 권유가 아닙니다.</li></ul></section>
</main>"""
open(os.path.join(D, "premarket.html"), "w", encoding="utf-8").write(pre)

# ============================== 마감 ==============================
def n(x):
    try:
        return float(str(x).replace(",", ""))
    except ValueError:
        return None


L = [{"name": v["name"], "code": c, "f": n(v.get("foreign")), "i": n(v.get("inst")), "p": n(v.get("program")), "pct": v.get("pct")} for c, v in cd.items()]
has = lambda k: [x for x in L if x[k] is not None]


def board(k, label):
    a = sorted(has(k), key=lambda x: -x[k])[:5]
    b = sorted(has(k), key=lambda x: x[k])[:3]
    buy = "".join(f'<tr><td>{e(x["name"])}</td><td class="r"><span class="up">{x[k]:+,.0f}</span></td></tr>' for x in a)
    sell = "".join(f'<tr><td>{e(x["name"])}</td><td class="r"><span class="dn">{x[k]:+,.0f}</span></td></tr>' for x in b)
    return f'<div><h3 style="font-size:14px;margin:0 0 4px">{label} 순매수 상위</h3><table class="tt">{buy}</table><h3 style="font-size:13px;margin:8px 0 4px;color:var(--mut)">순매도 상위</h3><table class="tt">{sell}</table></div>'


flows = f'<div class="two">{board("f", "외국인")}{board("i", "기관")}</div><div style="margin-top:14px">{board("p", "프로그램")}</div>'
f_tot = sum(x["f"] for x in has("f"))
i_tot = sum(x["i"] for x in has("i"))

newst = [s for s in data["stocks"] if s["new"]]
new_rows = "".join(f'<tr><td><b>{e(s["name"])}</b></td><td class="r">{s["rank"]}위</td><td class="r">{pct(s["pct"])}</td><td>{e(gd.primary(s["themes"]))}</td><td class="r">{eok(s["amount"])}</td></tr>' for s in newst)

lead_rows = ""
for g in gd.lead + gd.rise:
    x = gd.g12[g]
    lead_rows += f'<tr><td><b>{e(g)}</b>{"<i class=tg style=background:var(--rise);color:var(--risefg)>부상</i>" if g in gd.rise else ""}</td><td class="r">{x["top_n"]}종목 · {eok(x["top_amt"])}</td><td>{e(", ".join(x["top_names"][:3]))}</td></tr>'
sp = [(g, x) for g, x in gd.g12.items() if x.get("sg_n") and g in gd.spike]
spike_rows = "".join(f'<tr><td><b>{e(g)}</b></td><td class="r">급등 {x["sg_n"]}종목</td><td>{e(", ".join(x["sg_names"][:4]))}</td></tr>' for g, x in sorted(sp, key=lambda kv: -kv[1]["sg_n"])[:4])

S_KR = gd.S_KR
S_FLOW = gd.S_FLOW
S_ROBOT = gd.S_ROBOT
S_FUEL = gd.S_FUEL

clos = f"""<title>마감 브리핑</title>
{HEAD}<style>{gd.css}{EXTRA}</style>
<main>
<header><p class="eb">2026-12-01 (화) 마감 · 샘플 (시트 수집 완료 기준)</p><h1>마감 브리핑</h1></header>

<div class="story"><h2>오늘 시장 이야기</h2>
<p>12월 첫 거래일, 코스피는 <b>5,284.58(+1.21%)로 4거래일 연속 올랐습니다.</b> 미국 반도체 급등과 11월 수출 호조 소식 속에 장중 5,393까지(+3.29%) 올랐다가, 오후에 차익실현 매물이 나오며 상승폭이 줄었습니다.</p>
<p><b>큰돈은 반도체 대형주에 몰렸습니다.</b> 거래대금 상위 30의 78%가 반도체·부품이었고, 외국인은 삼성전자(+6,019)와 SK하이닉스(+1,466)를 샀고, 기관은 SK하이닉스를 5,905 팔았습니다(시트 값, 단위는 억 원으로 추정). 외국인은 코스피에서 약 1조 원을 순매수했습니다.</p>
<p><b>코스닥은 -0.66%로 내렸는데 개별 종목은 폭발했습니다.</b> 급등 재료는 크게 셋입니다. ① 스페이스X 우주 데이터센터에 블룸에너지 연료전지 공급 소식에 <b>연료전지(SOFC)</b> 종목이 상한가·급등, ② "중국 로봇 수출 통제 반사이익 기대"(텔레그램 문구)와 삼성전자 휴머노이드 기대에 <b>로봇</b> 종목 급등, ③ 거래소의 <b>상장폐지 요건(시가총액 미달) 완화 결정</b>이 언급된 소형주 8종목(텔레그램 기준). 직전 이틀(11-27, 11-30)에 24~25종목씩 나오던 반도체 쪽 급등은 오늘 2종목으로 줄었습니다.</p>
<p><b>한 줄 요약:</b> 큰돈은 반도체 대형주와 외국인이 끌었고, 소형주는 테마와 제도 재료로 따로 움직인 장이었습니다.</p>
<p class="note">위 연결은 시트 숫자와 기사·텔레그램 문구를 이은 제 해석입니다. "중국 로봇 수출 통제"와 "상장폐지 요건 완화"는 이번에 기사로 확인하지 못했고 텔레그램 문구 기준입니다.</p>
<ul class="tl"><li><b>① 개장~장중</b>미국 반도체 급등 영향으로 5,393까지 상승(+3.29%)</li><li><b>② 오후</b>차익실현으로 상승폭 축소. 코스닥은 -0.66%</li><li><b>③ 마감</b>코스피 5,284.58(+1.21%), 외국인 약 1조 순매수</li></ul></div>

{sect("1", "오늘 시장을 이끈 주도 테마와 관련주", "시트", f'''<table class="tt"><tr><th>주도 테마</th><th class="r">상위 30 안</th><th>관련주(순위)</th></tr>{lead_rows}</table>
<p class="sm2">최근 5거래일 기준 주도(5일 중 4일 이상 상위 30에 2종목↑·급등 3일↑·거래대금 5천억↑ 3일)와 부상 판정입니다. 섹터 이름과 기준은 제가 정했습니다.</p>
<h3 style="font-size:14px;margin:14px 0 4px">급등은 많았지만 돈은 약했던 테마</h3><table class="tt">{spike_rows}</table>
<div class="scroll" style="margin-top:12px">{gd.heat}</div>
<p class="sm2">큰 숫자는 상위 30에 든 종목 수, 빨간 ▲는 10%↑ 급등 수, 진한 색은 거래대금 큼.</p>
<p class="src">출처: 시트 amount의 거래대금상위·이력·종목 탭</p>''')}

{sect("2", "시장에 영향을 준 주요 뉴스", "검색", f'''<ul class="watch">
<li><b>외국인 약 1조 원 순매수, 반도체 대형주 강세</b>가 지수를 끌었습니다. 증권가는 AI 밸류체인 전반으로 매수가 들어왔다고 설명했고, 11월 수출이 역대 최대 수준이었다는 점이 배경으로 언급됐습니다. 코스닥은 외국인이 1,435억 원 샀는데도 기관·개인 매도로 -0.66%.</li>
<li><b>스페이스X 연료전지 추진 소식:</b> AI 데이터센터 전력원으로 연료전지를 쓴다는 소식에 비나텍 +24.05%, 티앤이코리아 +17.87%.</li>
<li><b>삼성전자 휴머노이드 기대감</b>에 로봇주 급등(아이로보틱스 상한가, 에이엘로봇 +12.79%). 공시 없는 급등이라 과열을 경계하라는 의견도 있었습니다.</li>
<li><b>삼성중공업 LNG운반선 3,326억 원 수주 공시</b>로 조선 관련주가 올랐습니다.</li></ul>
<p class="gap">확인하지 못함: 거래소 상장폐지 요건 완화 기사, "중국 로봇 수출 통제" 소식(7월 미국의 중국산 로봇 규제 기사만 나옴).</p>
<p class="src">출처: {S_KR} · {S_ROBOT} · {S_FUEL}</p>''')}

{sect("3", "프로그램·기관·외인 상위", "시트", f'''{flows}
<p class="sm2">범위: 거래대금 상위 30과 10%↑ 급등 종목을 합친 {len(L)}종목 안에서의 순위입니다. <b>시장 전체 상위가 아닙니다.</b> 시트 단위는 억 원으로 보이지만 확인하지 못했습니다. 이 {len(has("f"))}종목 합계는 외국인 {f_tot:+,.0f}, 기관 {i_tot:+,.0f}입니다.</p>
<p class="src">출처: 시트 거래대금상위·이력 탭의 foreign·inst·program 칸 · 코스피 전체 수급 기사 {S_FLOW}</p>''')}

{sect("4", "거래대금 상위에 새로 들어온 종목", "시트", f'''<table class="tt"><tr><th>종목</th><th class="r">순위</th><th class="r">등락률</th><th>섹터</th><th class="r">거래대금</th></tr>{new_rows}</table>
<p class="sm2">전 거래일({data["prev"][5:]}) 상위 30에 없던 {len(newst)}종목. 전력설비(LS ELECTRIC, HD현대일렉트릭)와 조선(삼성중공업, 삼성E&amp;A)이 눈에 띕니다.</p>''')}

{sect("5", "텔레그램 이슈 정리", "시트", '''<ul class="watch">
<li><b>연료전지·우주 전력:</b> 미국 블룸에너지(+18.03%)와 스페이스X 우주 데이터센터 전력 공급 소식. 아모센스 상한가, 비나텍·티앤이코리아·두산퓨얼셀(480억 원 유지보수계약) 급등.</li>
<li><b>로봇:</b> "중국 로봇 수출 통제 속 한국 로봇기업 반사이익 기대"(기사 미확인). 아이로보틱스 상한가, 에이엘로봇·해성에어로보틱스 급등, 대성하이텍은 휴머노이드 로봇손 부품 주목.</li>
<li><b>상장폐지 요건 완화:</b> "시가총액 미달 상장폐지 요건 완화 결정 모멘텀"이 언급된 소형주 8종목 상한가·급등(프롬바이오, 더코디, 유니온머티리얼, 세림B&amp;G, SG글로벌, 앱튼, 에이전트AI, 유니온). 기사 미확인.</li>
<li><b>우주항공:</b> 하나에어로 상한가(대만 에버그린항공우주로부터 보잉 차세대 여객기 생산 장비 수주), 한컴 200억 원 자사주 소각.</li>
<li><b>AI 데이터센터:</b> 엠젠솔루션 1.25조 원 폐광산 지하 AI 데이터센터 MOU, 자이에스앤디 GS그룹·앤트로픽 동해 데이터센터 협의 소식, 옵토닉스 HVDC용 광섬유 전류센서 시제품.</li>
<li><b>전력설비·조선:</b> 산일전기는 11월 수출 호조와 미국 송전망 법안 표결 기대, 에스엔시스는 삼성중공업 등 공급계약과 MASGA 협력 기대.</li>
<li><b>기타:</b> 보안주는 연이은 해킹 사태(아우토크립트), 남북경협은 김정은 중국 방문과 북미 정상회담 가능성(인디에프).</li></ul>
<p class="gap">텔레그램 문구는 제가 간추린 것이고, 글이 없는 종목은 뺐습니다(80종목 중 41종목에 글 있음). 기사로 교차 확인한 것은 연료전지(스페이스X)와 로봇(삼성 휴머노이드) 일부뿐입니다.</p>
<p class="src">출처: 시트 이력 탭 telegram 칸</p>''')}

<section class="notes"><h2>자료와 한계</h2><ul>
<li>숫자는 시트(amount), 설명은 웹 검색과 시트의 텔레그램 글입니다. 시트는 읽기만 했습니다.</li>
<li>"오늘 시장 이야기"의 인과 연결, 섹터 이름, 주도·부상 기준은 제가 정한 것입니다. 투자 권유가 아닙니다.</li>
<li>수급 상위는 상위 30과 급등 종목 안에서의 순위입니다. 시장 전체 순매수·프로그램 상위는 키움 조회(ka10131, ka90009)로 시험이 필요합니다.</li></ul></section>
</main>"""
open(os.path.join(D, "closing.html"), "w", encoding="utf-8").write(clos)
print("saved", len(pre), len(clos))

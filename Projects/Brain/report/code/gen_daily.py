"""고정 목차 일일 브리핑: report_data.json + report_groups.json + 검색 결과 -> market_theme_map.html (같은 URL 갱신)"""
import datetime
import html
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(D, "report_data.json"), encoding="utf-8"))
grp5 = json.load(open(os.path.join(D, "report_groups.json"), encoding="utf-8"))
day, days, G = data["day"], grp5["days"], grp5["groups"]
e = html.escape

RULES = [("반도체·부품", ["반도체", "HBM", "MLCC"]), ("로봇·피지컬AI", ["로봇", "피지컬"]),
         ("2차전지·ESS", ["2차전지", "ESS", "전력저장"]), ("수소·연료전지", ["수소", "연료전지", "SOFC"]),
         ("전력설비·원전", ["전력", "변압기", "원자력", "SMR", "풍력"]), ("보안·양자", ["보안", "양자"]),
         ("AI·데이터센터", ["데이터센터", "인공지능"]), ("우주항공", ["우주항공"]),
         ("제약·바이오", ["제약", "바이오", "CDMO", "의료기기"]), ("금융", ["은행", "금융", "스테이블", "Low PBR"]),
         ("자동차", ["자동차", "전기차", "자율주행"]), ("조선·플랜트", ["조선", "플랜트", "해양", "MASGA"]),
         ("소비재", ["화장품", "패션"])]


def primary(themes):
    for t in themes:
        for g, keys in RULES:
            if any(k in t for k in keys):
                return g
    return "미분류" if not themes else "기타"


def eok(v):
    return f"{v/10000:.2f}조" if v >= 10000 else f"{v:,.0f}억"


def pct(p):
    p = float(p)
    return f'<span class="{"up" if p > 0 else "dn" if p < 0 else ""}">{p:+.2f}%</span>'


def src(*pairs):
    return " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in pairs)


total = data["total"]
g12 = {g: v.get(day, {}) for g, v in G.items()}
mon = {g: x.get("top_amt", 0) for g, x in g12.items()}
semi = mon["반도체·부품"]
others = sorted(((g, a) for g, a in mon.items() if g not in ("반도체·부품", "미분류", "기타") and a > 0), key=lambda kv: -kv[1])
rest_total = sum(a for _, a in others)


def label(g):
    s = G[g]
    top = [s.get(d, {}).get("top_n", 0) for d in days]
    amt = [s.get(d, {}).get("top_amt", 0) for d in days]
    sg = [s.get(d, {}).get("sg_n", 0) for d in days]
    if sum(x >= 2 for x in top) >= 4 and sum(x >= 1 for x in sg) >= 3 and sum(a >= 5000 for a in amt) >= 3:
        return "주도"
    if top[-1] >= 2 and amt[-1] >= 4000 and sum(x >= 2 for x in top[:-1]) <= 1:
        return "부상"
    if sum(x >= 1 for x in sg) >= 4:
        return "급등 위주"
    return ""


names_order = [g for g in sorted(G, key=lambda g: -G[g].get(day, {}).get("top_amt", 0)) if g != "기타"]
names_order = [g for g in names_order if g != "미분류"] + ["미분류"]
labels = {g: label(g) for g in names_order if g != "미분류"}
lead = [g for g, l in labels.items() if l == "주도"]
rise = [g for g, l in labels.items() if l == "부상"]
spike = [g for g, l in labels.items() if l == "급등 위주"]

# ---- 출처 ----
S_US = src(("뉴스핌", "https://www.newspim.com/news/view/20261201000015"), ("국제뉴스", "https://www.gukjenews.com/news/articleView.html?idxno=3769387"),
           ("네이트뉴스", "https://m.news.nate.com/view/20261202n04131"), ("Beloud", "https://www.beloud.com/news/150286005"),
           ("이코노미블록", "https://economybloc.com/article/129627/"), ("마켓잉크", "https://www.market-ink.co.kr/news/articleView.html?idxno=16264"))
S_FUT = src(("톱스타뉴스", "https://www.topstarnews.net/news/articleView.html?idxno=16291067"), ("시사저널e", "https://www.sisajournal-e.com/news/articleView.html?idxno=425466"))
S_KR = src(("브릿지경제", "https://www.viva100.com/article/20261201501137"), ("시사저널e", "https://www.sisajournal-e.com/news/articleView.html?idxno=425460"), ("국제뉴스", "https://www.gukjenews.com/news/articleView.html?idxno=3768911"))
S_FLOW = src(("네이트뉴스", "https://m.news.nate.com/view/20261201n26794"), ("더나은미래", "https://futurechosun.com/archives/168389"), ("네이트뉴스(마감시황)", "https://m.news.nate.com/view/20261201n26998"))
S_FUND = src(("아시아투데이", "https://www.asiatoday.co.kr/kn/view.php?key=20261202010000818"), ("SBS Biz", "https://biz.sbs.co.kr/article/20000350191"), ("티에프뉴스", "https://news.tf.co.kr/read/economy/2272864.htm"))
S_CAL = src(("미쓰이 계열 FX 뉴스", "https://fx.minkabu.jp/news/385984"), ("Varianzz 경제지표 달력", "https://varianzz.com/insights/us-economic-calendar-2026-12"))
S_ROBOT = src(("시사매거진", "https://www.sisamagazine.co.kr/article/1000000001250"), ("재경일보", "https://news.jkn.co.kr/post/1137625"))
S_FUEL = src(("재경일보", "https://news.jkn.co.kr/post/1138474"),)


# ---- 시트 기반 조각 ----
def bar_rows(items, base):
    out = []
    for g, a in items:
        x = g12[g]
        nm = ", ".join(x["top_names"][:4])
        more = len(x["top_names"]) - 4
        out.append(f'<div class="row"><div class="rh"><span class="gname">{e(g)}</span><span class="val">{eok(a)}</span></div>'
                   f'<div class="track"><i style="width:{max(a / base * 100, 1.5):.1f}%"></i></div>'
                   f'<p class="sub">{x["top_n"]}종목 · 합계 대비 {a / total:.1%} · {e(nm)}{f" 외 {more}" if more > 0 else ""}</p></div>')
    return "".join(out)


def lvl(a):
    return 0 if a <= 0 else 1 if a < 2000 else 2 if a < 5000 else 3 if a < 20000 else 4


rows = []
for g in names_order:
    cells = []
    for d in days:
        x = G[g].get(d, {})
        tn, sn, am = x.get("top_n", 0), x.get("sg_n", 0), x.get("top_amt", 0)
        cells.append(f'<td class="l{lvl(am)}"><b>{tn or "·"}</b><small>{f"▲{sn}" if sn else ""}</small></td>')
    lb = labels.get(g, "")
    tag = f'<em class="tg {"t-lead" if lb == "주도" else "t-rise" if lb == "부상" else "t-spk"}">{lb}</em>' if lb else ""
    rows.append(f'<tr><th scope="row">{e(g)}{tag}</th>{"".join(cells)}</tr>')
heat = f'<table class="heat"><thead><tr><th></th>{"".join(f"<th>{d[5:]}</th>" for d in days)}</tr></thead><tbody>{"".join(rows)}</tbody></table>'

new = [s for s in data["stocks"] if s["new"]]
newh = "".join(f'<li><span class="nm">{e(s["name"])}</span><span class="rk">{s["rank"]}위</span>{pct(s["pct"])}'
               f'<span class="gt">{e(primary(s["themes"]))}</span><span class="am">{eok(s["amount"])}</span></li>' for s in new)

# 급등: 시트 숫자 + 검색 이유
REASON = {"아이로보틱스": ("29.76", "공시 없이 상한가. 로봇 테마 부각 (보도)"),
          "에이엘로봇": ("12.88", "삼성전자 휴머노이드 기대감, 공시 없는 급등이라 과열 경고 (보도)"),
          "비나텍": ("24.05", "스페이스X가 AI 데이터센터 전력원으로 연료전지를 추진한다는 소식 (보도)"),
          "아이씨티케이": ("21.55", None), "산일전기": ("12.30", None), "엘리스": ("18.65", None),
          "두산퓨얼셀": ("11.90", None), "한빛레이저": ("15.16", None), "미래에셋생명": ("30.00", None)}
sg_html = "".join(
    f'<li><div class="ih"><b>{e(n)}</b> {pct(p)}</div><p>{e(r) if r else "12-01 기준 이유를 검색으로 확인하지 못함"}</p></li>' for n, (p, r) in REASON.items())
nt = data["surge_no_theme"]
unc = data["unclassified"]
biggest = sorted(nt, key=lambda x: -(x["amt"] or 0))[:4]
unc_html = (f'시트 기준 테마가 없는 종목: 상위 30에서 {", ".join(unc["names"])} ({eok(unc["amt"])}), 10%↑ 급등 {len(nt)}종목 '
            f'(거래대금 큰 순 {", ".join(f"{e(x["name"])} {x["pct"]}%" for x in biggest)}).')

css = """
:root{--bg:#f4f6f9;--sf:#ffffff;--ink:#121c2b;--mut:#5a687a;--line:#dce2ea;--bar:#2d4b78;--barbg:#e6ebf2;--up:#d1362c;--dn:#2563c9;
--hot:#d1362c;--lead:#2d4b78;--leadfg:#ffffff;--rise:#f2b84b;--risefg:#3a2a00;--spk:#fbe3e0;--spkfg:#8c1f17;
--h0:#f4f6f9;--h1:#dfe7f3;--h2:#bccbe3;--h3:#7f9ac4;--h4:#2d4b78;--h3t:#0d1a2e;--h4t:#ffffff;--warn:#8a5a00}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0e141d;--sf:#161e2a;--ink:#e8edf5;--mut:#98a5b8;--line:#2a3547;--bar:#6f93c9;--barbg:#202b3b;--up:#ff6b60;--dn:#6ea2ff;
--hot:#ff6b60;--lead:#6f93c9;--leadfg:#0b1320;--rise:#e0a93a;--risefg:#1c1400;--spk:#3a1d1b;--spkfg:#ffb3ab;
--h0:#0e141d;--h1:#1b2738;--h2:#273a56;--h3:#42618f;--h4:#6f93c9;--h3t:#e8edf5;--h4t:#0b1320;--warn:#e0a93a;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0e141d;--sf:#161e2a;--ink:#e8edf5;--mut:#98a5b8;--line:#2a3547;--bar:#6f93c9;--barbg:#202b3b;--up:#ff6b60;--dn:#6ea2ff;
--hot:#ff6b60;--lead:#6f93c9;--leadfg:#0b1320;--rise:#e0a93a;--risefg:#1c1400;--spk:#3a1d1b;--spkfg:#ffb3ab;
--h0:#0e141d;--h1:#1b2738;--h2:#273a56;--h3:#42618f;--h4:#6f93c9;--h3t:#e8edf5;--h4t:#0b1320;--warn:#e0a93a;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:15px/1.65 "Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",system-ui,sans-serif;padding-inline:max(16px,env(safe-area-inset-left,0px)) max(16px,env(safe-area-inset-right,0px));padding-block:28px 56px;font-variant-numeric:tabular-nums}
main{max-width:760px;margin:0 auto;display:flex;flex-direction:column;gap:22px}
header .eb{font-size:13px;color:var(--mut);letter-spacing:.04em;margin:0 0 6px}
h1{font-size:32px;line-height:1.2;margin:0;font-weight:900;text-wrap:balance}
h2{font-size:18px;margin:0 0 4px;font-weight:700;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
h2 .no{color:var(--bar);font-weight:900}
.lead2{color:var(--mut);font-size:13.5px;margin:0 0 12px}
section{background:var(--sf);border:1px solid var(--line);border-radius:10px;padding:18px;min-width:0}
.badge{font-size:11px;font-weight:600;border-radius:4px;padding:1px 6px;background:var(--barbg);color:var(--mut)}
.sum{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.sum li{padding-left:14px;border-left:3px solid var(--bar);font-size:15px}
.kv{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}
.kv div{background:var(--barbg);border-radius:8px;padding:10px;min-width:0}
.kv small{display:block;color:var(--mut);font-size:12px}.kv b{font-size:16px;display:block}
.row{padding:10px 0;border-top:1px solid var(--line)}.row:first-of-type{border-top:0}
.rh{display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap}
.gname{font-weight:700}.val{font-weight:600}
.track{height:10px;background:var(--barbg);border-radius:5px;overflow:hidden;margin:6px 0}
.track i{display:block;height:100%;background:var(--bar);border-radius:5px}
.sub{margin:0;color:var(--mut);font-size:13px;overflow-wrap:anywhere}
.up{color:var(--up);font-weight:600}.dn{color:var(--dn);font-weight:600}
.scroll{overflow-x:auto}
table.heat{border-collapse:separate;border-spacing:3px;width:100%;min-width:340px}
.heat th{font-weight:600;font-size:12px;color:var(--mut);text-align:center;padding:2px}
.heat th[scope=row]{text-align:left;color:var(--ink);font-size:13px;white-space:nowrap;padding-right:6px}
.heat td{text-align:center;border-radius:5px;padding:5px 2px;min-width:44px;line-height:1.2}
.heat td b{display:block;font-size:15px}.heat td small{display:block;font-size:11px;color:var(--up);height:13px;font-weight:600}
.l0{background:var(--h0);color:var(--mut)}.l1{background:var(--h1)}.l2{background:var(--h2)}
.l3{background:var(--h3);color:var(--h3t)}.l3 small{color:var(--h3t)}.l4{background:var(--h4);color:var(--h4t)}.l4 small{color:var(--h4t)}
.tg{font-style:normal;font-size:11px;font-weight:700;border-radius:4px;padding:1px 5px;margin-left:6px}
.t-lead{background:var(--lead);color:var(--leadfg)}.t-rise{background:var(--rise);color:var(--risefg)}.t-spk{background:var(--spk);color:var(--spkfg)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;color:var(--mut);margin:10px 0 0;align-items:center}
.legend span.sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:4px}
ul.new{list-style:none;margin:0;padding:0}
ul.new li{display:grid;grid-template-columns:1fr auto auto;gap:2px 10px;padding:9px 0;border-top:1px solid var(--line);align-items:baseline}
ul.new li:first-child{border-top:0}
.nm{font-weight:700}.rk{color:var(--mut);font-size:13px;text-align:right}.gt{color:var(--mut);font-size:12.5px;grid-column:1}.am{color:var(--mut);font-size:12.5px;grid-column:2/4;text-align:right}
ul.iss{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:12px}
ul.iss p{margin:2px 0 0;color:var(--mut);font-size:14px}
ul.pts{margin:0 0 10px;padding-left:18px;display:flex;flex-direction:column;gap:6px;font-size:14.5px}
.gap{color:var(--warn);font-size:13px;margin:8px 0 0}
.src{font-size:12.5px;color:var(--mut);margin:10px 0 0;overflow-wrap:anywhere}
a{color:var(--dn)}
.memo{border:1px dashed var(--line);border-radius:8px;padding:12px;color:var(--mut);font-size:14px;margin-top:8px}
.cal{width:100%;border-collapse:collapse;font-size:14px}.cal td{padding:6px 4px;border-top:1px solid var(--line);vertical-align:top}.cal td:first-child{white-space:nowrap;color:var(--mut);padding-right:10px}
.notes{font-size:13px;color:var(--mut)}.notes ul{margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:5px}
@media (max-width:480px){h1{font-size:27px}section{padding:15px 13px}.kv{grid-template-columns:1fr}}
"""

wd = "월화수목금토일"[datetime.date(2026, 12, 2).weekday()]
page = f"""<title>시장 브리핑</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;600;700;900&display=swap">
<style>{css}</style>
<main>
<header><p class="eb">2026-12-02 ({wd}) 아침 · 한국 {day} 마감 · 미국 12-01 마감 반영</p><h1>시장 브리핑</h1></header>

<section><h2>한눈에 보기</h2><ul class="sum">
<li><b>미국:</b> 3대 지수가 모두 올랐습니다. 나스닥 +1.31%, S&amp;P500 +0.81%. AI 기술주로 매수세가 돌아왔습니다.</li>
<li><b>개장:</b> 코스피200 야간선물 +1.44%, 코스피는 5,383.17(+1.87%)로 출발했습니다.</li>
<li><b>어제 한국장:</b> 코스피 5,284.58(+1.21%), 외국인 약 1조 순매수, 상위 30 거래대금의 {semi/total:.0%}가 반도체·부품입니다.</li>
<li><b>주도 테마:</b> {", ".join(lead)} · <b>부상:</b> {", ".join(rise) or "없음"}</li>
</ul></section>

<section><h2><span class="no">1</span>미국시장 브리핑 <span class="badge">검색</span></h2>
<div class="kv"><div><small>다우존스</small><b>50,935.33</b>{pct("0.22")}</div><div><small>S&amp;P500</small><b>7,404.20</b>{pct("0.81")}</div><div><small>나스닥</small><b>24,800.05</b>{pct("1.31")}</div></div>
<ul class="pts"><li>12월 첫 거래일에 AI 관련 기술주로 매수세가 돌아오며 3대 지수가 동반 상승했습니다.</li>
<li>엔비디아는 +2.5~2.7%. 젠슨 황 CEO가 하원 의원 대상 비공개 브리핑을 한 날이었습니다. 10-06 고점 대비 하락폭은 약 34%로 줄었다는 보도가 있습니다.</li>
<li>기사 제목 기준으로 반도체와 코인 관련주가 강세였고 비트코인이 6만 달러를 회복했다는 보도가 있습니다.</li></ul>
<p class="gap">확인하지 못함: 금리·달러·유가, 업종별 등락. 나스닥 상승률은 1.31%와 1.45%로 보도가 엇갈립니다. 한 매체 제목에는 "금리 인상 우려"가 있었지만 내용은 확인하지 못했습니다.</p>
<p class="src">출처: {S_US}</p></section>

<section><h2><span class="no">2</span>선물시장 브리핑 <span class="badge">검색</span></h2>
<div class="kv"><div><small>코스피200 야간선물</small><b>832.35</b>{pct("1.44")}</div><div><small>코스피 개장(12-02)</small><b>5,383.17</b>{pct("1.87")}</div><div><small>어제 종가</small><b>5,284.58</b>{pct("1.21")}</div></div>
<ul class="pts"><li>야간선물은 12-02 03:40 기준 832.35이고 장중 837.00까지 올랐습니다. 이 상승률을 어제 종가에 단순 적용하면 5,360 안팎입니다(기사 계산).</li>
<li>기사 의견: 단기 급등에 따른 차익실현 매물이 부담이고, 5,400선 재도전은 외국인 수급에 달렸다고 봤습니다.</li></ul>
<p class="gap">확인하지 못함: 미국 선물 지수(찾은 시세 페이지에 날짜 표시가 없었음), 개장 이후 흐름.</p>
<p class="src">출처: {S_FUT}</p></section>

<section><h2><span class="no">3</span>현재 주식시장의 주도 테마 <span class="badge">시트 숫자</span></h2>
<p class="lead2">최근 5거래일({days[0][5:]}~{days[-1][5:]}). 칸의 큰 숫자는 상위 30에 든 종목 수, 빨간 ▲는 그날 10%↑ 급등 종목 수, 진한 색일수록 상위 30 거래대금이 큽니다.</p>
<div class="scroll">{heat}</div>
<div class="legend"><span><i class="sw" style="background:var(--h1)"></i>2천억 미만</span><span><i class="sw" style="background:var(--h2)"></i>2천~5천억</span><span><i class="sw" style="background:var(--h3)"></i>5천억~2조</span><span><i class="sw" style="background:var(--h4)"></i>2조 이상</span></div>
<p class="sub" style="margin-top:12px"><b>주도</b> = 5일 중 4일 이상 상위 30에 2종목↑, 3일 이상 급등 발생, 3일 이상 거래대금 5천억↑. <b>부상</b> = 어제 2종목↑·4천억↑이고 앞선 4일 중 2종목↑이 하루 이하. <b>급등 위주</b> = 5일 중 4일 이상 급등이 나왔지만 주도 조건이 아닌 섹터. 섹터 이름은 테마 이름의 낱말로 제가 묶은 것입니다.</p></section>

<section><h2><span class="no">3-1</span>새로 테마가 될 만한 이슈 <span class="badge">시트 + 검색</span></h2>
<p class="lead2">결론: 어제 새로 생긴 테마로 확정할 만한 이슈는 없습니다. 이미 움직이던 테마에 재료가 더해진 경우만 있었습니다.</p>
<ul class="pts">
<li><b>정책 재료(우주항공·양자):</b> 금융위가 12-02에 국민성장펀드 정책성 펀드 7.2조 원 조기 결성과 12월 투자 본격화를 발표했고, 내년 지원 대상에 우주항공·양자가 추가됩니다. 시트에서는 두 테마 모두 12-01에 이미 급등이 나온 상태입니다. 펀드 발표가 12-02라 12-01 상승의 원인은 아닙니다.</li>
<li><b>휴머노이드 로봇:</b> 삼성전자 공개 기대감이 거론됐지만 로봇은 이미 5일 주도 테마입니다.</li>
<li><b>코인·가상자산(점검 후보):</b> 미국장에서 코인 관련주가 강세였다는 보도가 있습니다. 시트에서는 스테이블코인이 상위 30(KB금융 1종목)에 있을 뿐이고, 이 보도만으로 국내 테마가 된다고 볼 근거는 없습니다.</li>
<li><b>시트의 새 이름:</b> 5일 안에 처음 나온 이름은 "전력기기·변압기" 하나이고, 기존 전력설비와 이름만 다릅니다.</li></ul>
<p class="src">출처: {S_FUND} · 로봇 {S_ROBOT} · 코인 {src(("이코노미블록", "https://economybloc.com/article/129627/"))}</p></section>

<section><h2><span class="no">4</span>수급 <span class="badge">검색</span></h2>
<div class="kv"><div><small>코스피 외국인</small><b>약 +1조</b><span class="sub">9,331억~1조966억</span></div><div><small>코스피 기관</small><b>-7,587억</b><span class="sub">연기금 +4,774억</span></div><div><small>코스피 개인</small><b>-1조1,904억</b></div></div>
<ul class="pts"><li>외국인은 코스닥에서도 1,435억 원 순매수했고, 코스닥 기관·개인은 순매도했습니다.</li>
<li>외국인 순매수 상위로 삼성전자우, 삼성전기, KB금융, 로보티즈가 언급됐습니다(블로그형 요약 사이트라 원자료 확인 필요).</li>
<li>반도체 대형주 중심 매수가 지수를 끌어올렸다는 점은 여러 기사가 공통으로 말합니다.</li></ul>
<p class="gap">외국인 금액은 유가증권시장만 보면 9,331억, 거래소와 넥스트레이드 합산이면 1조966억이라 매체마다 다릅니다. 업종별 순매수 표는 찾지 못했습니다. 시트의 foreign·inst·program 칸은 이번에 읽지 않았습니다.</p>
<p class="src">출처: {S_FLOW}</p></section>

<section><h2><span class="no">5</span>돈이 몰린 섹터와 상위 30 변화 <span class="badge">시트 숫자</span></h2>
<p class="lead2">상위 30({len(data["stocks"])}종목, 30위 동률) 합계 {eok(total)}. 종목의 첫 번째 테마 기준 섹터로 묶어 합계가 맞습니다.</p>
{bar_rows([("반도체·부품", semi)] + others, total)}
<p class="lead2" style="margin-top:14px"><b>반도체를 뺀 비중</b> ({eok(rest_total)})</p>{bar_rows(others, rest_total)}
<p class="lead2" style="margin-top:16px"><b>새로 상위 30에 든 {len(new)}종목</b> (전 거래일 {data["prev"][5:]}에 없던 종목)</p><ul class="new">{newh}</ul></section>

<section><h2><span class="no">6</span>급등 종목과 이슈 <span class="badge">시트 숫자 + 검색</span></h2>
<p class="lead2">10%↑ 급등 {data["surge_n"]}종목 중 거래대금이 큰 순으로 골랐습니다. 등락률은 시트, 이유는 뉴스 검색입니다.</p>
<ul class="iss">{sg_html}</ul>
<p class="gap">이유를 확인하지 못한 종목이 더 많습니다. 12-01 날짜의 개별 기사가 검색되지 않았습니다. {unc_html}</p>
<p class="src">출처: {S_ROBOT} · {S_FUEL}</p></section>

<section><h2><span class="no">7</span>오늘 볼 일정 <span class="badge">검색</span></h2>
<table class="cal"><tr><td>12-02 (수)</td><td>한국 소비자물가 08:10, 호주 GDP 09:40, 미국 MBA 주택담보대출 신청지수 21:00</td></tr>
<tr><td>12-04 (금)</td><td>미국 고용보고서</td></tr><tr><td>12-08~09</td><td>FOMC (결과는 한국시간 12-10 새벽 예상)</td></tr>
<tr><td>12-10 (목)</td><td>미국 CPI</td></tr><tr><td>12-15 (화)</td><td>미국 PPI</td></tr></table>
<p class="gap">달력 사이트마다 FOMC 날짜 표기가 다르고 게시 시점도 달라 공식 일정과 대조가 필요합니다. 한국 상장사 실적 발표 일정은 찾지 못했습니다.</p>
<p class="src">출처: {S_CAL}</p></section>

<section><h2><span class="no">8</span>한 줄 정리와 내 메모</h2>
<ul class="pts"><li>간밤 미국은 AI주 중심으로 올랐고 야간선물과 개장도 강하게 시작했습니다.</li>
<li>어제는 외국인 수급과 반도체 대형주가 지수를 끌었고, 코스닥에서는 로봇·연료전지 개별 종목이 움직였습니다.</li>
<li>주도 테마는 {", ".join(lead)}이고 {", ".join(rise)}이 부상했습니다.</li></ul>
<div class="memo">내 판단: ____________________<br>오늘 볼 테마: ____________________<br>차트·메모: ____________________</div></section>

<section class="notes"><h2><span class="no">9</span>자료와 한계</h2><ul>
<li>시트 숫자: amount 시트의 거래대금상위·이력·종목 탭, 기준일 {day}. 읽기만 했고 아무것도 바꾸지 않았습니다. 시트 news 칸은 비어 있어 쓰지 않았습니다.</li>
<li>숫자가 아닌 내용(미국·선물·수급·이슈·일정)은 모두 웹 검색 결과이고, 각 칸 아래에 출처를 달았습니다. 텔레그램 글은 이번에 쓰지 않았습니다.</li>
<li>섹터 이름과 주도·부상 기준은 제가 정한 것이고 시트에는 없습니다.</li>
<li>시트의 테마는 텔레그램 문구가 있을 때만 붙어, 테마 없는 급등 {len(nt)}종목은 섹터 집계에서 빠졌습니다.</li>
<li>같은 종목의 등락률이 탭마다 다릅니다. 에이엘로봇은 이력 탭 +12.88%, 거래대금상위 탭 +16.01%, 뉴스 +12.79%입니다.</li>
</ul></section>
</main>
"""
out = os.path.join(D, "market_theme_map.html")
open(out, "w", encoding="utf-8").write(page)
print("saved", len(page), "lead", lead, "rise", rise)

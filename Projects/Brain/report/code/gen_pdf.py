"""한 장 PDF 브리핑: HTML(A4) 생성 -> Edge 로 PDF/PNG 변환"""
import html
import os
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.path.insert(0, r"C:\Users\Jinwo\Documents\assistant\surge")
import gen_daily as gd  # noqa: E402  (JSON 읽기, 기존 html 재생성은 무해)
import surge_auto as A  # noqa: E402

e = html.escape
eok, pct = gd.eok, gd.pct

# ---- 시트 수급 (읽기만) ----
sh = A._open_sheet()
v = sh.worksheet("거래대금상위").get_all_values()
h = v[0]
rows = [dict(zip(h, r)) for r in v[1:] if r[h.index("date")] == "2026-12-01" and r[h.index("rank")]]


def num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


fl = [(r["name"], num(r["foreign"]), num(r["inst"])) for r in rows if num(r["foreign"]) is not None]
fb = sorted(fl, key=lambda x: -x[1])[:3]
fs = sorted(fl, key=lambda x: x[1])[:2]
ib = sorted(fl, key=lambda x: -x[2])[:2]
isl = sorted(fl, key=lambda x: x[2])[:2]
f_sum, i_sum = sum(x[1] for x in fl), sum(x[2] for x in fl)
fmt = lambda x: f"{x:+,.0f}"
join = lambda L, k: ", ".join(f"{n} {fmt(x[k])}" for x in L for n in [x[0]])

# ---- 조각 ----
days, G = gd.days, gd.G
top6 = [g for g in gd.names_order if g != "미분류"][:6]
heat = "".join(
    f'<tr><th>{e(g)}{"<i class=t>" + gd.labels[g] + "</i>" if gd.labels.get(g) else ""}</th>' +
    "".join(f'<td class="l{gd.lvl(G[g].get(d, {}).get("top_amt", 0))}">{G[g].get(d, {}).get("top_n", 0) or "·"}'
            f'<small>{"▲" + str(G[g][d]["sg_n"]) if G[g].get(d, {}).get("sg_n") else ""}</small></td>' for d in days) + "</tr>"
    for g in top6)
heat_h = "<tr><th></th>" + "".join(f"<th>{d[5:]}</th>" for d in days) + "</tr>"

bars = "".join(
    f'<div class=b><span>{e(g)}</span><div class=tr><i style="width:{max(a / gd.total * 100, 1.5):.1f}%"></i></div><b>{eok(a)} · {a / gd.total:.0%}</b></div>'
    for g, a in [("반도체·부품", gd.semi)] + gd.others[:4])

iss = [("아이로보틱스", "29.76", "공시 없이 상한가. 거래대금 225억 [6]"),
       ("비나텍", "24.05", "스페이스X 연료전지 추진 소식. 거래대금 2,376억. 일부 기사 +30% 표기는 오류 ⚠ [6]"),
       ("에이엘로봇", "12.79", "삼성전자 휴머노이드 기대. 공시 없는 급등이라 과열 경고 [6]"),
       ("두산퓨얼셀", "11.90", "스페이스X 연료전지 소식과 동반 급등 [6]"),
       ("산일전기", "12.30", "이유 확인하지 못함")]
iss_h = "".join(f"<tr><td><b>{n}</b></td><td>{pct(p)}</td><td>{e(t)}</td></tr>" for n, p, t in iss)

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{width:210mm;height:296mm;overflow:hidden;padding:8mm 9mm;font:7.6pt/1.4 "Malgun Gothic","Noto Sans KR",sans-serif;color:#121c2b;background:#fff}
h1{font-size:15pt;margin:0;font-weight:800}
.eb{font-size:7pt;color:#5a687a;margin:0 0 1mm}
h2{font-size:8.6pt;margin:0 0 1mm;padding-bottom:.6mm;border-bottom:1.2px solid #2d4b78;color:#2d4b78}
h2 em{font-style:normal;font-size:6.2pt;background:#e6ebf2;color:#5a687a;padding:0 3px;border-radius:2px;margin-left:3px;font-weight:600}
.g{display:grid;grid-template-columns:1fr 1fr;gap:3.2mm;margin-top:3mm}
.full{grid-column:1/3}
ul{margin:0;padding-left:3.4mm}li{margin:0 0 .5mm}
table{border-collapse:collapse;width:100%}
td,th{padding:1px 3px;text-align:left;vertical-align:top}
.sm td,.sm th{border-top:1px solid #e1e6ee}
.up{color:#d1362c;font-weight:700}.dn{color:#2563c9;font-weight:700}
.heat{border-collapse:separate;border-spacing:1.5px}
.heat th{font-weight:600;font-size:6.6pt;white-space:nowrap}
.heat td{text-align:center;border-radius:2px;font-weight:700;padding:1px 0;min-width:9mm}
.heat small{display:block;font-size:5.6pt;color:#d1362c;height:6px;line-height:6px}
.l0{background:#f4f6f9;color:#9aa7b8}.l1{background:#dfe7f3}.l2{background:#bccbe3}.l3{background:#7f9ac4;color:#0d1a2e}.l3 small,.l4 small{color:#0d1a2e}.l4{background:#2d4b78;color:#fff}.l4 small{color:#fff}
i.t{font-style:normal;font-size:5.6pt;background:#2d4b78;color:#fff;padding:0 3px;border-radius:2px;margin-left:3px}
.b{display:grid;grid-template-columns:24mm 1fr 27mm;gap:2mm;align-items:center;margin-bottom:.8mm}
.tr{height:6px;background:#e6ebf2;border-radius:3px;overflow:hidden}.tr i{display:block;height:100%;background:#2d4b78}
.b b{font-size:6.8pt;text-align:right}
.box{background:#f4f6f9;border-radius:3px;padding:1.6mm 2.2mm}
.gap{color:#8a5a00;font-size:6.6pt;margin-top:.8mm}
.memo{border:1px dashed #b9c3d1;border-radius:3px;padding:1.6mm 2.2mm;color:#5a687a;line-height:1.9}
.foot{margin-top:2.6mm;padding-top:1.4mm;border-top:1px solid #dce2ea;font-size:6pt;color:#5a687a;line-height:1.35}
.foot a{color:#2563c9;text-decoration:none}
"""

page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>시장 브리핑 2026-12-02</title><style>{CSS}</style></head><body>
<p class=eb>2026-12-02 (수) 아침 · 한국 12-01 마감 · 미국 12-01 마감 반영</p><h1>시장 브리핑 <span style="font-size:8pt;font-weight:400;color:#5a687a">한 장 요약</span></h1>

<div class="box" style="margin-top:2mm"><ul>
<li><b>미국</b> 3대 지수 상승, 나스닥 +1.31%. AI 기술주로 매수세 복귀. 10년물 금리는 4.92%→5.05%로 상승.</li>
<li><b>개장</b> 야간선물 +1.44%, 코스피 5,383.17(+1.87%) 출발.</li>
<li><b>어제 한국장</b> 코스피 5,284.58(+1.21%), 코스닥 731.72(-0.66%). 외국인 약 1조 순매수. 상위 30 거래대금의 {gd.semi / gd.total:.0%}가 반도체·부품.</li>
<li><b>주도 테마</b> {", ".join(gd.lead)} · <b>부상</b> {", ".join(gd.rise)}</li></ul></div>

<div class=g>
<div><h2>1·2 미국·선물 <em>시세 [2]</em></h2><table class=sm>
<tr><td>다우존스</td><td><b>50,935.33</b></td><td>{pct("0.22")}</td></tr>
<tr><td>S&amp;P500</td><td><b>7,404.20</b></td><td>{pct("0.81")}</td></tr>
<tr><td>나스닥</td><td><b>24,800.05</b></td><td>{pct("1.31")}</td></tr>
<tr><td>S&amp;P 선물(12-01)</td><td><b>7,415.25</b></td><td></td></tr>
<tr><td>원/달러</td><td><b>1,323.98</b></td><td></td></tr>
<tr><td>미 10년물 금리</td><td><b>5.05%</b></td><td>전일 4.92%</td></tr>
<tr><td>코스피200 야간선물 [3]</td><td><b>832.35</b></td><td>{pct("1.44")}</td></tr></table>
<p class=gap>미국 선물 12-02 값은 장중 값이라 제외. 야간선물은 12-02 03:40 기사 기준.</p></div>

<div><h2>3 주도 테마 5일 흐름 <em>시트 [5]</em></h2><table class=heat>{heat_h}{heat}</table>
<p style="font-size:6.2pt;color:#5a687a;margin:.8mm 0 0">큰 숫자: 상위 30 종목 수 · 빨간 ▲: 10%↑ 급등 수 · 진한 색: 거래대금 큼. 판정 기준과 섹터 이름은 제가 정함.</p></div>

<div><h2>5 돈이 몰린 곳 <em>시트 [5]</em></h2>{bars}
<p style="font-size:6.2pt;color:#5a687a;margin:.6mm 0 0">상위 30 합계 {eok(gd.total)} 중. 반도체 제외 {eok(gd.rest_total)} 안 비중은 웹판 참고.</p></div>

<div><h2>4 수급 <em>시트 [5] · 기사 [4]</em></h2><ul>
<li>코스피 외국인 약 +1조, 기관 -7,587억(연기금 +4,774억), 개인 -1조1,904억 [4]</li>
<li>시트 상위 30 외국인 순매수: {e(join(fb, 1))}</li>
<li>시트 기관 순매도: {e(join(isl, 2))}</li></ul>
<p class=gap>외국인 금액은 9,331억~1조966억으로 집계마다 다름. 시트 단위는 억 원으로 보이나 미확인.</p></div>

<div class=full><h2>6 급등 이슈 <em>등락률 시세 [2] · 이유 기사 [6]</em></h2><table class=sm>{iss_h}</table>
<p class=gap>10%↑ 급등 43종목 중 이유를 찾은 것은 위 4종목뿐. 아이씨티케이, 엘리스, 한빛레이저, 미래에셋생명 등은 12-01 기사를 찾지 못함.</p></div>

<div><h2>3-1 새 테마 후보 <em>기사 [7][8]</em></h2><ul>
<li>핵융합에너지: 12-01 테마 1위(평균 +12.27%). 이전 흐름은 미확인</li>
<li>우주항공·양자: 국민성장펀드 내년 지원 대상에 추가(12-02 발표, 12-01 원인 아님)</li>
<li>확정할 새 테마는 없음</li></ul></div>

<div><h2>7 일정 <em>[9]</em></h2><ul>
<li>12-02 한국 소비자물가 08:10</li><li>12-04 미국 고용보고서</li><li>12-08~09 FOMC(결과 12-10 새벽 예상)</li><li>12-10 미국 CPI · 12-15 PPI</li></ul>
<p class=gap>달력 사이트마다 날짜가 달라 공식 일정 대조 필요.</p></div>

<div class=full><h2>8 내 메모</h2><div class=memo>내 판단: ________________________________________________ &nbsp; 오늘 볼 테마: ____________________________<br>차트·메모: _______________________________________________________________________________________________</div></div>
</div>

<div class=foot><b>출처</b> [1] 뉴스핌 등 미국 마감 [2] Yahoo Finance 시세(비공식 주소, 지수·선물·환율·금리·종목) [3] 톱스타뉴스, 시사저널e [4] 네이트뉴스, 더나은미래 [5] 내 시트 amount(키움 API 수집) [6] 재경일보, 시사매거진, 데일리머니 [7] 아시아투데이, SBS Biz [8] 인포스탁데일리, 주달, 와이드경제 [9] Varianzz, 미쓰이 계열 FX 뉴스.<br>
<b>한계</b> 섹터 이름·주도/부상 기준·요약 문장은 제가 정한 것이며 출처가 없음. 미국 선물·업종별 수급 미확인. 시트 대형주 등락률은 정규장과 달라 이 장에서는 쓰지 않음. 자세한 내용과 링크: 웹판 보고서.</div>
</body></html>"""
src_html = os.path.join(D, "brief_onepage.html")
open(src_html, "w", encoding="utf-8").write(page)
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not os.path.exists(edge):
    edge = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
pdf = os.path.join(D, "시장브리핑_2026-12-02.pdf")
png = os.path.join(D, "brief_onepage.png")
uri = "file:///" + src_html.replace("\\", "/")
subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", uri], check=False, timeout=90)
subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=794,1123", f"--screenshot={png}", uri], check=False, timeout=90)
import re
data = open(pdf, "rb").read() if os.path.exists(pdf) else b""
print("pdf", len(data), "pages", len(re.findall(rb"/Type\s*/Page[^s]", data)))

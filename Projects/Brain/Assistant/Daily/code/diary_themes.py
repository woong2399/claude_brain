"""일지 이슈 문장에서 테마·관련주를 뽑는다 (시트·내 판단 없이 문장에 적힌 이름만).
규칙
- 'A/ B 및 C 테마 상승(강세)' : 테마 목록. 항목 구분은 '/ '(슬래시+공백), ' 및 ', ', '. 슬래시 뒤 공백이 없으면 한 이름(예: 양자암호/양자컴퓨팅).
  목록 앞 원인 구절은 마지막 '에 ' 또는 '속 ' 까지 잘라 버린다.
- 목록 안 'X 관련주' 항목과, 문장 속 'X 관련주 상승(강세)' 는 관련주. '관련주 급등 영향'(해외 등 원인 설명)은 넣지 않는다.
"""
import re

CUT = re.compile(r".*(?:에|속)\s")
BAD = ("소식", "기대감", "발표", "전망", "영향", "모멘텀", "지속", "발언")


def _items(clause: str) -> list[str]:
    segs = clause.split(", ")
    keep = []
    for s in reversed(segs):
        m = CUT.match(s)
        if m:
            keep.append(s[m.end():])
            break
        keep.append(s)
    out = []
    for s in reversed(keep):
        s = s.replace("전쟁 및 테러", "전쟁＆테러")
        for x in re.split(r"/ | 및 ", s):
            x = x.replace("전쟁＆테러", "전쟁 및 테러")
            x = x.strip().removeprefix("일부 ").strip()
            while x.count(")") > x.count("("):
                x = x[:-1]
            if x and len(x) <= 30 and not any(b in x for b in BAD):
                out.append(x)
    return out


def extract(text: str) -> tuple[list[str], list[str]]:
    themes, rel = [], []
    for m in re.finditer(r"(.*?)\s*테마\s*(?:상승|강세)", text):
        for x in _items(m[1]):
            (rel if x.endswith(" 관련주") else themes).append(x.removesuffix(" 관련주").strip())
    for m in re.finditer(r"(.*?)\s*관련주\s*(?:상승|강세)", text):
        for x in _items(m[1]):
            rel.append(x)
    uniq = lambda xs: list(dict.fromkeys(xs))  # noqa: E731
    return uniq(themes), uniq(rel)


if __name__ == "__main__":
    from collections import Counter
    src = open("12월1-8일_급등주.md", encoding="utf-8-sig").read()
    th, rl, none = Counter(), Counter(), 0
    for name, t in re.findall(r"(?m)^## (.+?) \|.*\n- (.+)$", src):
        a, b = extract(t)
        th.update(a); rl.update(b)
        none += t != "일지 이슈 없음" and not a and not b
    print("테마", len(th), th.most_common())
    print("관련주", len(rl), rl.most_common())
    print("이슈는 있는데 테마·관련주 없는 건", none)


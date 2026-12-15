#!/usr/bin/env python3
"""
GitHub README용 '누적 지원금 · 상금' LED 전광판 SVG 생성기
사용법: 아래 설정값을 바꾸고  python3 make_billboard.py  →  money-billboard.svg 생성
"""
import random

# ===================== 설정 =====================
AMOUNT = 23_000_000            # 누적 금액 (원)
TITLE = "누적 지원금 · 상금"
SUBTITLE = "TOTAL GRANTS & PRIZES"
TICKER = [                     # 하단에 흐르는 수상/선정 이력 (이모지는 LED에서 깨지니 텍스트만)
    "대상 · 2026 빌드 투게더 AI 해커톤 [안부] 100만원",
    "모두의 창업 1R 진출 [Cano] 200만원",
    "모두의 창업 2R 진출 [Cano] 2,000만원",
]
OUT = "money-billboard.svg"
# ================================================

W, H = 820, 280
BX, BY, BW, BH = 22, 22, W - 44, H - 44     # 전광판 내부 영역
CYCLE = 10.0                                  # 숫자 롤링 반복 주기(초)
random.seed(7)

digits = f"{AMOUNT:,}"
ROW = 84          # 숫자 한 칸 높이
CW = 50           # 숫자 폭
COMMA_W = 24
FS = 78

# ---- 숫자 영역 너비 계산 후 가운데 정렬
total_w = 58 + sum(COMMA_W if c == "," else CW for c in digits) + 64
x = (W - total_w) / 2
num_top = 108

css = []
num_svg = []

# ₩ 기호
num_svg.append(f'<text class="led amber blink" x="{x+26:.0f}" y="{num_top+66}" font-size="{FS}" text-anchor="middle">₩</text>')
x += 58

di = 0
n_digits = sum(c.isdigit() for c in digits)
for c in digits:
    if c == ",":
        num_svg.append(f'<text class="led amber" x="{x+COMMA_W/2:.0f}" y="{num_top+66}" font-size="{FS}" text-anchor="middle">,</text>')
        x += COMMA_W
        continue
    t = int(c)
    spins = 2 + (n_digits - di) % 2
    seq = [k % 10 for k in range(spins * 10 + t + 1)]
    final = (len(seq) - 1) * ROW
    start = 0.4
    end = 1.6 + di * 0.22
    hold_end = CYCLE - 0.5
    p = lambda s: f"{s / CYCLE * 100:.2f}%"
    css.append(
        f"@keyframes r{di}{{0%,{p(start)}{{transform:translateY(0);animation-timing-function:cubic-bezier(.15,.6,.25,1)}}"
        f"{p(end)}{{transform:translateY(-{final}px)}}"
        f"{p(end+0.08)}{{transform:translateY(-{final-6}px)}}"
        f"{p(end+0.18)},{p(hold_end)}{{transform:translateY(-{final}px);opacity:1}}"
        f"100%{{transform:translateY(-{final}px);opacity:0}}}}"
        f".r{di}{{animation:r{di} {CYCLE}s infinite}}"
    )
    col = "".join(
        f'<text x="{x+CW/2:.0f}" y="{num_top+66+i*ROW}" font-size="{FS}" text-anchor="middle">{d}</text>'
        for i, d in enumerate(seq)
    )
    num_svg.append(
        f'<g clip-path="url(#win)"><g class="led amber r{di}">{col}</g></g>'
    )
    x += CW
    di += 1

num_svg.append(f'<text class="led amber" x="{x+34:.0f}" y="{num_top+62}" font-size="52" text-anchor="middle">원</text>')

# ---- 떨어지는 돈
money = []
for i in range(18):
    mx = random.uniform(BX + 10, BX + BW - 40)
    dur = random.uniform(4.5, 8.5)
    delay = -random.uniform(0, dur)
    rot = random.choice([-1, 1]) * random.randint(180, 540)
    sway = random.choice([-1, 1]) * random.randint(10, 40)
    sc = random.uniform(0.75, 1.25)
    op = random.uniform(0.3, 0.6)
    css.append(
        f"@keyframes f{i}{{0%{{transform:translate(0,-60px) rotate(0)}}"
        f"50%{{transform:translate({sway}px,{BY+BH/2:.0f}px) rotate({rot/2:.0f}deg)}}"
        f"100%{{transform:translate(0,{H+40}px) rotate({rot}deg)}}}}"
        f".f{i}{{animation:f{i} {dur:.2f}s linear {delay:.2f}s infinite}}"
    )
    if i % 3 == 0:  # 동전
        shape = (
            '<circle r="11" fill="#f5c542" stroke="#a87a00" stroke-width="2"/>'
            '<circle r="7" fill="none" stroke="#c99400" stroke-width="1"/>'
            '<text y="4" font-size="11" font-weight="700" fill="#8a6200" text-anchor="middle" font-family="sans-serif">₩</text>'
        )
    else:           # 지폐
        shape = (
            '<rect x="-20" y="-11" width="40" height="22" rx="2" fill="#3fa55b" stroke="#1d6b33" stroke-width="1.5"/>'
            '<rect x="-16" y="-7" width="32" height="14" rx="1" fill="none" stroke="#bfe8c8" stroke-width="1"/>'
            '<circle r="5" fill="#bfe8c8"/>'
            '<text y="3.5" font-size="8" font-weight="700" fill="#1d6b33" text-anchor="middle" font-family="sans-serif">₩</text>'
        )
    money.append(
        f'<g transform="translate({mx:.0f},0) scale({sc:.2f})" opacity="{op:.2f}">'
        f'<g class="money f{i}">{shape}</g></g>'
    )

# ---- 하단 티커
ticker_text = "   ★   ".join(TICKER) + "   ★   "
TL = max(900, int(sum(20 if ord(ch) > 0x3000 else 12 for ch in ticker_text)))
TICK_DUR = TL / 70
css.append(f"@keyframes tick{{from{{transform:translateX(0)}}to{{transform:translateX(-{TL}px)}}}}"
           f".tick{{animation:tick {TICK_DUR:.1f}s linear infinite}}")

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")

ticker = "".join(
    f'<text class="led red" x="{BX + 10 + k*TL}" y="{BY+BH-18}" font-size="20" '
    f'textLength="{TL-20}" lengthAdjust="spacing">{esc(ticker_text)}</text>'
    for k in range(2)
)

# ---- 볼트
bolts = "".join(
    f'<circle cx="{cx}" cy="{cy}" r="4" fill="#3a3a3a" stroke="#555"/>'
    f'<line x1="{cx-2.5}" y1="{cy}" x2="{cx+2.5}" y2="{cy}" stroke="#222" stroke-width="1.2"/>'
    for cx, cy in [(11, 11), (W-11, 11), (11, H-11), (W-11, H-11)]
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{TITLE}: {AMOUNT:,}원">
<defs>
  <pattern id="dots" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="4" fill="#000"/><circle cx="2" cy="2" r="1.55" fill="#fff"/>
  </pattern>
  <mask id="led" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
  </mask>
  <pattern id="offdots" width="4" height="4" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.3" fill="#16110a"/>
  </pattern>
  <clipPath id="board"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="6"/></clipPath>
  <clipPath id="win"><rect x="0" y="{num_top}" width="{W}" height="{ROW}"/></clipPath>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="bezel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#4a4a4a"/><stop offset=".5" stop-color="#1e1e1e"/><stop offset="1" stop-color="#0d0d0d"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".06"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
</defs>
<style>
  .led{{font-family:"Courier New","D2Coding","Nanum Gothic Coding",monospace;font-weight:700}}
  .amber{{fill:#ffb31a}} .green{{fill:#3dff6e}} .red{{fill:#ff4040}}
  .money{{transform-box:fill-box;transform-origin:center}}
  @keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
  .blink{{animation:blink 1.2s steps(2) infinite}}
  @keyframes flicker{{0%,96%,100%{{opacity:1}}97%{{opacity:.75}}98%{{opacity:1}}99%{{opacity:.85}}}}
  .flicker{{animation:flicker 6s infinite}}
  {"".join(css)}
</style>

<!-- 프레임 -->
<rect width="{W}" height="{H}" fill="#000"/>
<rect x="{BX-6}" y="{BY-6}" width="{BW+12}" height="{BH+12}" rx="10" fill="none" stroke="#333" stroke-width="1"/>

<g clip-path="url(#board)">
  <rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="#000"/>
  <rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="url(#offdots)"/>

  <!-- 떨어지는 돈 (뒤쪽) -->
  <g>{"".join(money)}</g>

  <!-- LED 글자 -->
  <g class="flicker" filter="url(#glow)">
    <g mask="url(#led)">
      <text class="led green" x="{W/2}" y="{BY+40}" font-size="26" text-anchor="middle">{esc(TITLE)}</text>
      <text class="led green" x="{W/2}" y="{BY+64}" font-size="14" text-anchor="middle" letter-spacing="6" opacity=".75">{esc(SUBTITLE)}</text>
      {"".join(num_svg)}
      <g class="tick">{ticker}</g>
    </g>
  </g>

  <!-- 구분선 -->
  <line x1="{BX+14}" y1="{BY+BH-44}" x2="{BX+BW-14}" y2="{BY+BH-44}" stroke="#3a2a10" stroke-dasharray="2 3"/>
  <!-- 유리 반사 -->
  <rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="url(#glass)"/>
</g>
</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print("saved", OUT)

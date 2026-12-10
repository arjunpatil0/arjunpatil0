"""Render the contribution calendar as an isometric city (assets/city.svg).

Standard library only. Reads GITHUB_TOKEN and GITHUB_LOGIN from the environment.
"""
import json, math, os, sys, urllib.request, datetime

LOGIN = os.environ.get("GITHUB_LOGIN", "arjunpatil0")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/city.svg"

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
                 "User-Agent": "contribution-city"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

cal = fetch()
weeks = cal["weeks"]
total = cal["totalContributions"]

# palette per contribution level: top, front face, right face
PAL = {
    "FIRST_QUARTILE":  ("#2a6f45", "#1f5535", "#174229"),
    "SECOND_QUARTILE": ("#34a05a", "#277a44", "#1d5e35"),
    "THIRD_QUARTILE":  ("#4cc974", "#38a05a", "#2a7c45"),
    "FOURTH_QUARTILE": ("#7ee787", "#52b865", "#3d9250"),
}
EMPTY = ("#1b2530", "#1b2530", "#1b2530")

A = (13.0, 3.2)    # one week along the skyline
B = (-6.5, 9.0)    # one weekday toward the viewer
S = 0.80           # building footprint, leaves streets between them
MAXH = 78.0
counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
peak = max(counts) if counts and max(counts) > 0 else 1

def height(c):
    if c == 0:
        return 1.5
    return 8 + (MAXH - 8) * (c / peak) ** 0.62

def P(c, r, z=0.0, fx=0.0, fy=0.0):
    x = c * A[0] + r * B[0] + fx * A[0] + fy * B[0]
    y = c * A[1] + r * B[1] + fx * A[1] + fy * B[1] - z
    return x, y

def pts(*p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)

items = []  # (depth, svg, c)
beacons = []
for ci, w in enumerate(weeks):
    for d in w["contributionDays"]:
        ri = d["weekday"]
        cnt = d["contributionCount"]
        h = height(cnt)
        top, front, right = PAL.get(d["contributionLevel"], EMPTY) if cnt else EMPTY
        a = P(ci, ri, h, 0, 0)
        b = P(ci, ri, h, S, 0)
        c_ = P(ci, ri, h, S, S)
        d_ = P(ci, ri, h, 0, S)
        g0 = P(ci, ri, 0, S, 0)
        g1 = P(ci, ri, 0, S, S)
        g2 = P(ci, ri, 0, 0, S)
        if cnt == 0:
            svg = f'<polygon points="{pts(a,b,c_,d_)}" fill="{top}"/>'
        else:
            bx, by = g1
            svg = (f'<g class="r" style="animation-delay:{ci*0.035:.2f}s;transform-origin:{bx:.1f}px {by:.1f}px">'
                   f'<g class="w" style="animation-delay:{ci*0.09:.2f}s;transform-origin:{bx:.1f}px {by:.1f}px">'
                   f'<polygon points="{pts(d_,c_,g1,g2)}" fill="{front}"/>'
                   f'<polygon points="{pts(b,c_,g1,g0)}" fill="{right}"/>'
                   f'<polygon points="{pts(a,b,c_,d_)}" fill="{top}"/></g></g>')
            if d["contributionLevel"] == "FOURTH_QUARTILE":
                beacons.append((h, (a[0] + c_[0]) / 2, (a[1] + c_[1]) / 2 - 4))
        items.append((ci * 100 + ri, svg))
items.sort(key=lambda t: t[0])

month_svg = ""
prev = None
for ci, w in enumerate(weeks):
    m = w["contributionDays"][0]["date"][:7]
    if m != prev and ci not in (0,) or (ci == 0):
        name = datetime.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        x, y = P(ci, 7.6)
        month_svg += f'<text class="mono" x="{x:.1f}" y="{y:.1f}" font-size="9" fill="#7d8590" transform="scale(1)">{name}</text>'
    prev = m
beacons.sort(reverse=True)
beacon_svg = "".join(
    f'<circle class="bk" cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#ff7b72" style="animation-delay:{i*0.7:.1f}s"/>'
    for i, (_, x, y) in enumerate(beacons[:4]))

# fit the city into the card
allx, ally = [], []
for ci in range(len(weeks)):
    for ri in (0, 6):
        allx += [P(ci, ri)[0], P(ci, ri, 0, 1, 1)[0]]
        ally += [P(ci, ri, 0, 1, 1)[1]]
ally += [P(ci, ri, height(max(counts)))[1] for ci in range(len(weeks)) for ri in (0,)]
minx, maxx, miny, maxy = min(allx), max(allx), min(ally), max(ally)
W, PADX, TOP, BOT = 880, 44, 74, 64
scale = (W - 2 * PADX) / (maxx - minx)
H = int((maxy - miny) * scale + TOP + BOT)
tx, ty = PADX - minx * scale, TOP - miny * scale

today = datetime.date.today().isoformat()
active = sum(1 for c in counts if c)
legend = "".join(f'<rect x="{x}" y="{H-30}" width="10" height="10" rx="2" fill="{c}"/>'
                 for x, c in zip((700, 714, 728, 742, 756), ("#18202a",) + tuple(PAL[k][0] for k in
                 ("FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"))[:4]))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Contribution city: {total} contributions over the last year on {active} active days. Each day is a building, taller for more contributions.</title>
  <defs>
    <radialGradient id="g" cx="0.5" cy="0.15" r="0.9"><stop offset="0" stop-color="#2f6f5e" stop-opacity="0.35"/><stop offset="1" stop-color="#2f6f5e" stop-opacity="0"/></radialGradient>
    <style>
      text {{ font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, "SF Mono", Consolas, monospace; }}
      .r {{ animation: rise 1.1s cubic-bezier(.2,.7,.2,1) both; }}
      @keyframes rise {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
      .w {{ animation: wave 12s ease-in-out infinite; animation-delay: 2s; }}
      @keyframes wave {{ 0%,12%,100% {{ transform: scaleY(1); }} 6% {{ transform: scaleY(1.14); }} }}
      .bk {{ animation: blink 2.6s ease-in-out infinite; }}
      @keyframes blink {{ 0%,100% {{ opacity: .15; }} 50% {{ opacity: 1; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="#0b0f14"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#g)"/>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="15.5" fill="none" stroke="#fff" stroke-opacity="0.09"/>
  <text x="44" y="42" class="mono" font-size="12" fill="#7d8590">{total} contributions in the last year, {active} active days</text>
  <g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.4f})">
{chr(10).join(s for _, s in items)}
{beacon_svg}
{month_svg}
  </g>
  <text x="44" y="{H-21}" class="mono" font-size="11" fill="#7d8590">updated {today}</text>
  <text x="690" y="{H-21}" text-anchor="end" font-size="11" fill="#7d8590">fewer</text>
  {legend}
  <text x="776" y="{H-21}" font-size="11" fill="#7d8590">more</text>
</svg>
'''
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w", encoding="utf-8").write(svg)
print(f"wrote {OUT}: {W}x{H}, {total} contributions, {active} active days, {len(svg)//1024} KB")

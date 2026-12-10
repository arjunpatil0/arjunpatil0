"""Render the contribution calendar as an isometric city (assets/city.svg).

Standard library only. Reads GITHUB_TOKEN and GITHUB_LOGIN from the environment.
"""
import json, os, sys, urllib.request, datetime

LOGIN = os.environ.get("GITHUB_LOGIN", "arjunpatil0")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/city.svg"

BG, INK, MUTED = "#0b0d17", "#ffffff", "#8b93ab"
TEAL2, IND = "#2dd4bf", "#6366f1"
EMPTY = "#1a1e30"
# contribution levels 1..4: (top, front, right)
RAMP = {1: ("#0f766e", "#0b5a54", "#083f3b"), 2: ("#14b8a6", "#0f8f82", "#0b6c62"),
        3: ("#2dd4bf", "#1fa896", "#17806f"), 4: ("#99f6e4", "#5eead4", "#2dd4bf")}
LEVEL = {"FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "contribution-city"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

cal = fetch()
weeks, total = cal["weeks"], cal["totalContributions"]

A, B, S, MAXH = (13.0, 3.2), (-6.5, 9.0), 0.80, 78.0
counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
peak = max(counts) if counts and max(counts) > 0 else 1
height = lambda c: 1.5 if c == 0 else 8 + (MAXH - 8) * (c / peak) ** 0.62

def P(c, r, z=0.0, fx=0.0, fy=0.0):
    return (c * A[0] + r * B[0] + fx * A[0] + fy * B[0], c * A[1] + r * B[1] + fx * A[1] + fy * B[1] - z)
pts = lambda *p: " ".join(f"{x:.1f},{y:.1f}" for x, y in p)

items, tops = [], []
for ci, w in enumerate(weeks):
    for d in w["contributionDays"]:
        ri, cnt = d["weekday"], d["contributionCount"]
        h = height(cnt)
        tops.append(P(ci, ri, h)[1])
        a, b, c_, d_ = P(ci, ri, h), P(ci, ri, h, S, 0), P(ci, ri, h, S, S), P(ci, ri, h, 0, S)
        g0, g1, g2 = P(ci, ri, 0, S, 0), P(ci, ri, 0, S, S), P(ci, ri, 0, 0, S)
        if cnt == 0:
            svg = f'<polygon points="{pts(a,b,c_,d_)}" fill="{EMPTY}"/>'
        else:
            top, front, right = RAMP[LEVEL.get(d["contributionLevel"], 1)]
            svg = (f'<g class="r" style="animation-delay:{ci*0.02:.2f}s;transform-origin:{g1[0]:.1f}px {g1[1]:.1f}px">'
                   f'<polygon points="{pts(d_,c_,g1,g2)}" fill="{front}"/><polygon points="{pts(b,c_,g1,g0)}" fill="{right}"/>'
                   f'<polygon points="{pts(a,b,c_,d_)}" fill="{top}"/></g>')
        items.append((ci * 100 + ri, svg))
items.sort(key=lambda t: t[0])

xs, ys = [], []
for ci in range(len(weeks)):
    for ri in (0, 6):
        xs += [P(ci, ri)[0], P(ci, ri, 0, 1, 1)[0]]; ys.append(P(ci, ri, 0, 1, 1)[1])
ys += tops
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
W, PADX, TOP, BOT = 880, 44, 74, 70
scale = (W - 2 * PADX) / (maxx - minx)
H = int((maxy - miny) * scale + TOP + BOT)
tx, ty = PADX - minx * scale, TOP - miny * scale

months, prev = "", None
for ci, w in enumerate(weeks):
    m = w["contributionDays"][0]["date"][:7]
    if m != prev:
        name = datetime.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        x, y = P(ci, 7.7)
        months += f'<text class="mono" x="{x:.1f}" y="{y:.1f}" font-size="{12/scale:.1f}" fill="{MUTED}">{name}</text>'
    prev = m

today = datetime.date.today().isoformat()
active = sum(1 for c in counts if c)
swatch = [EMPTY] + [RAMP[i][0] for i in (1, 2, 3, 4)]
legend = "".join(f'<rect x="{736+i*14}" y="{H-34}" width="10" height="10" rx="2" fill="{c}"/>' for i, c in enumerate(swatch))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Contribution city: {total} contributions in the last year</title>
<desc id="d">Isometric skyline of the last year of GitHub contributions, {total} on {active} active days. Each day is a building, taller for more contributions, with weeks running left to right.</desc>
<defs><filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="46"/></filter>
<clipPath id="cl"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<linearGradient id="hl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".15"/><stop offset=".25" stop-color="#fff" stop-opacity=".02"/></linearGradient>
<style>text{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}.mono{{font-family:ui-monospace,"SF Mono",Consolas,monospace}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
.a1{{animation:a1 24s ease-in-out infinite alternate}}.a2{{animation:a2 28s ease-in-out infinite alternate}}
@keyframes a1{{to{{transform:translate(120px,20px)}}}}@keyframes a2{{to{{transform:translate(-140px,-12px)}}}}
.r{{animation:rise .6s cubic-bezier(.22,1,.36,1) both}}@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>
<g clip-path="url(#cl)"><g filter="url(#bl)"><ellipse class="a1" cx="170" cy="40" rx="240" ry="100" fill="{TEAL2}" fill-opacity=".26"/><ellipse class="a2" cx="740" cy="{H}" rx="270" ry="120" fill="{IND}" fill-opacity=".34"/></g></g>
<rect width="{W}" height="{H}" rx="18" fill="url(#hl)"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="17.5" fill="none" stroke="#fff" stroke-opacity=".14"/>
<text class="mono" x="44" y="42" font-size="12" fill="#aab2c8">{total} contributions in the last year, {active} active days</text>
<g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.4f})">
{chr(10).join(s for _, s in items)}
{months}
</g>
<text class="mono" x="44" y="{H-24}" font-size="12" fill="{MUTED}">updated {today}</text>
<text x="726" y="{H-24}" text-anchor="end" font-size="12" fill="{MUTED}">fewer</text>{legend}<text x="812" y="{H-24}" font-size="12" fill="{MUTED}">more</text>
</svg>
'''
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w", encoding="utf-8").write(svg)
print(f"wrote {OUT}: {W}x{H}, {total} contributions, {active} active days, {len(svg)//1024} KB")

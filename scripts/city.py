"""Render the contribution calendar as an isometric city (assets/city.svg).

Standard library only. Reads GITHUB_TOKEN and GITHUB_LOGIN from the environment.
"""
import json, os, sys, urllib.request, datetime

LOGIN = os.environ.get("GITHUB_LOGIN", "arjunpatil0")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/city.svg"

BG, INK, MUTED = "#0b0712", "#ece7f5", "#9a8cb5"
Y, M, C = "#fcee0a", "#ff2a6d", "#05d9e8"
EMPTY = "#1b1230"
# contribution levels 1..4: (top, front, right)
RAMP = {1: ("#5b2a86", "#431f65", "#2f1648"), 2: ("#ff2a6d", "#c41f55", "#8f1840"),
        3: ("#05d9e8", "#04a8b4", "#037e87"), 4: ("#fcee0a", "#c9bd08", "#968c06")}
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
W, PADX, TOP, BOT = 880, 44, 84, 70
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

cut = 16
chamf = lambda w, h, c, i=0: f"M{i},{i+c} L{i+c},{i} H{w-i} V{h-i-c} L{w-i-c},{h-i} H{i} Z"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" style="--h:{H}px">
<title id="t">Contribution city: {total} contributions in the last year</title>
<desc id="d">Isometric skyline of the last year of GitHub contributions, {total} on {active} active days. Each day is a building, taller for more contributions, with weeks running left to right.</desc>
<defs><clipPath id="cp"><path d="{chamf(W,H,cut)}"/></clipPath><filter id="gw" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<pattern id="sl" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#fff" fill-opacity=".045"/></pattern>
<pattern id="gr" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{C}" stroke-opacity=".06"/></pattern>
<linearGradient id="sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C}" stop-opacity="0"/><stop offset=".5" stop-color="{C}" stop-opacity=".10"/><stop offset="1" stop-color="{C}" stop-opacity="0"/></linearGradient>
<style>text{{font-family:"Bahnschrift","Arial Narrow","Roboto Condensed","Segoe UI",Helvetica,Arial,sans-serif;text-transform:uppercase}}.mono{{font-family:ui-monospace,"SF Mono",Consolas,monospace}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
.r{{animation:rise .6s cubic-bezier(.22,1,.36,1) both}}@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
.scan{{animation:scan 6s linear infinite}}@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY(var(--h))}}}}</style></defs>
<path d="{chamf(W,H,cut)}" fill="{BG}"/>
<g clip-path="url(#cp)"><rect width="{W}" height="{H}" fill="url(#gr)"/>
<ellipse cx="{W-60}" cy="0" rx="300" ry="120" fill="{M}" fill-opacity=".10" filter="url(#gw)"/><ellipse cx="60" cy="{H}" rx="280" ry="100" fill="{C}" fill-opacity=".08" filter="url(#gw)"/>
<text class="mono" x="44" y="58" font-size="12" fill="{C}" letter-spacing="1.5">{total} CONTRIBUTIONS IN THE LAST YEAR // {active} ACTIVE DAYS</text>
<g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.4f})">
{chr(10).join(s for _, s in items)}
{months}
</g>
<text class="mono" x="44" y="{H-24}" font-size="12" fill="{MUTED}">UPDATED {today}</text>
<text x="726" y="{H-24}" text-anchor="end" font-size="12" fill="{MUTED}">FEWER</text>{legend}<text x="812" y="{H-24}" font-size="12" fill="{MUTED}">MORE</text>
<rect width="{W}" height="{H}" fill="url(#sl)"/><rect class="scan" width="{W}" height="40" fill="url(#sb)"/></g>
<path d="{chamf(W,H,cut,1)}" fill="none" stroke="{Y}" stroke-width="2"/><path d="M{W-60},{H-1} H{W-cut-1} L{W-1},{H-cut-1}" fill="none" stroke="{M}" stroke-width="3"/>
<rect x="30" y="1" width="170" height="20" fill="{Y}"/><text class="mono" x="40" y="15" font-size="11.5" font-weight="700" fill="#000" letter-spacing="1.5">// CONTRIB.CITY</text>
</svg>
'''
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w", encoding="utf-8").write(svg)
print(f"wrote {OUT}: {W}x{H}, {total} contributions, {active} active days, {len(svg)//1024} KB")

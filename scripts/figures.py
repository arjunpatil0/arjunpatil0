"""Build the four project figures and the identity card into assets/."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tokens import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)
def save(name, s): open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)

RISE = f'''.rise {{ animation: rise {NORMAL}s {EASE} both; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}'''

# ---------------- identity card ----------------
css = RISE + "".join(f" .d{i} {{ animation-delay: {0.06*i:.2f}s }}" for i in range(1, 9))
body = f'''
  <g class="rise d1"><text x="44" y="60" class="mono" font-size="12" fill="{INK2}">arjunpatil0</text></g>
  <g class="rise d2"><text x="44" y="106" font-size="44" font-weight="700" fill="{INK}" letter-spacing="-1">Arjun</text></g>
  <g class="rise d3"><text x="44" y="136" font-size="15" fill="{INK2}">GPU scheduling and LLM inference.</text>
  <text x="44" y="157" font-size="15" fill="{INK2}">Final-year B.E., AI &amp; ML.</text></g>
  <g class="rise d4"><text x="44" y="190" font-size="12" fill="{INK2}">CUDA  ·  Python  ·  TypeScript  ·  Azure</text></g>
  <line x1="520" y1="40" x2="520" y2="180" stroke="{LINE}"/>
  <g class="rise d4"><rect x="556" y="49" width="9" height="9" rx="2" fill="{S1}"/><text x="573" y="58" class="mono" font-size="12" fill="{INK2}">governor</text></g>
  <g class="rise d5"><text x="554" y="122" font-size="60" font-weight="700" fill="{INK}" letter-spacing="-2">17.5</text>
  <text x="672" y="122" font-size="18" fill="{INK2}">tok/s</text></g>
  <g class="rise d6"><text x="556" y="150" font-size="13" fill="{INK}">Llama-3.2-3B with 4 ms of GPU time</text>
  <text x="556" y="168" font-size="13" fill="{INK}">free per frame. Whole-token gating: 0.</text></g>
  <g class="rise d7"><text x="556" y="190" font-size="12" fill="{INK2}">RTX 4070 Laptop, 60 fps CUDA foreground</text></g>
</svg>
'''
save("profile-card.svg", head(880, 216, "Arjun (arjunpatil0)",
  "GPU scheduling and LLM inference. governor: 17.5 tokens per second with 4 ms of GPU time free per frame, against 0 for whole-token gating.", css) + body)

# ---------------- governor frame timeline ----------------
X0, W = 150, 686
frame = W / 3; ms = frame / 16.667; fg = 12.667 * ms; gap = 4 * ms
T = 7.0
kf, blocks = "", ""
lanes = [("whole-token gate", "0 tok/s", 66, False), ("14-group gate", "17.5 tok/s", 108, True)]
for name, val, y, pieces in lanes:
    blocks += f'<text x="44" y="{y+12}" font-size="12" fill="{INK if pieces else INK2}">{name}</text>'
    blocks += f'<text x="44" y="{y+28}" class="mono" font-size="12" fill="{INK2}">{val}</text>'
    for f in range(3):
        fx = X0 + f * frame
        blocks += f'<rect x="{fx:.1f}" y="{y}" width="{fg-2:.1f}" height="30" rx="4" fill="{MARK_NEUTRAL}"/>'
        gx = fx + fg
        if pieces:
            for j in range(2):
                px = gx + 3 + j * 26
                p = (px + 24 - X0) / W * 100
                n = f"p{f}{j}"
                kf += f"@keyframes {n} {{ 0%,{max(p-0.8,0):.1f}% {{ opacity:.0 }} {p:.1f}%,100% {{ opacity:1 }} }} .{n} {{ animation: {n} {T}s linear infinite; }}\n      "
                blocks += f'<rect class="{n}" x="{px:.1f}" y="{y}" width="24" height="30" rx="4" fill="{S1}"/>'
        else:
            blocks += f'<rect x="{gx+1:.1f}" y="{y}" width="{gap-2:.1f}" height="30" rx="4" fill="none" stroke="{LINE}"/>'
css = kf + f'.head {{ animation: sweep {T}s linear infinite; }} @keyframes sweep {{ from {{ transform: translateX(0); }} to {{ transform: translateX({W}px); }} }}'
body = f'''  <text x="44" y="38" class="mono" font-size="12" fill="{INK2}">governor / three 60 fps frames, 4 ms free in each</text>
{blocks}
  <rect class="head" x="{X0}" y="56" width="2" height="90" fill="{INK2}"/>
  <g font-size="12" fill="{INK2}">
    <rect x="150" y="168" width="10" height="10" rx="2" fill="{MARK_NEUTRAL}"/><text x="166" y="177">app frame</text>
    <rect x="244" y="168" width="10" height="10" rx="2" fill="none" stroke="{LINE}"/><text x="260" y="177">free time, shorter than one token</text>
    <rect x="496" y="168" width="10" height="10" rx="2" fill="{S1}"/><text x="512" y="177">decode piece, about 1.8 ms</text>
    <text x="836" y="195" text-anchor="end">schematic, not to scale</text>
  </g>
</svg>
'''
save("governor.svg", head(880, 204, "Governor: decode pieces fitting into free GPU time",
  "Schematic. With 4 ms free per frame, a whole-token gate cannot fit a token in the gap and generates 0 tokens per second. A 14-group gate fits small decode pieces and generates 17.5 tokens per second.", css) + body)

# ---------------- chunking bars ----------------
bars = [("adaptive", 11823), ("static, matched chunk", 7670), ("inverted adaptive", 4951), ("static, one large batch", 2757)]
BX, BW, BH = 224, 500, 20
rows, css = "", ""
for i, (n, v) in enumerate(bars):
    y = 64 + i * 36
    w = v / 11823 * BW
    r = 4
    path = f"M{BX},{y} h{w-r:.1f} a{r},{r} 0 0 1 {r},{r} v{BH-2*r} a{r},{r} 0 0 1 -{r},{r} h-{w-r:.1f} z"
    css += f".b{i} {{ transform-box: fill-box; transform-origin: left; animation: grow {SLOW}s {EASE} both; animation-delay: {i*0.08:.2f}s; }}\n      .v{i} {{ animation: fade {NORMAL}s ease both; animation-delay: {0.35+i*0.08:.2f}s; }}\n      "
    rows += f'<text x="44" y="{y+14}" font-size="13" fill="{INK}">{n}</text>'
    rows += f'<path class="b{i}" d="{path}" fill="{S1}"/>'
    rows += f'<text class="v{i} mono" x="{BX+w+10:.1f}" y="{y+14}" font-size="12" fill="{INK}">{v:,} ms</text>'
css += "@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } } @keyframes fade { from { opacity: 0; } to { opacity: 1; } }"
body = f'''  <text x="44" y="38" class="mono" font-size="12" fill="{INK2}">total time on the variance-ramp workload, lower is faster</text>
  <line x1="{BX}" y1="56" x2="{BX}" y2="{64+4*36-12}" stroke="{LINE}"/>
{rows}
  <text x="44" y="226" font-size="12" fill="{INK2}">Adaptive took 4.3× as long as one large static batch. 20 repetitions, RTX 4070, p = 0.0001 between arms.</text>
</svg>
'''
save("chunking.svg", head(880, 244, "Total time per chunking strategy",
  "Bar chart. Adaptive chunking 11,823 ms; static with a matched chunk 7,670 ms; inverted adaptive 4,951 ms; one large static batch 2,757 ms. Lower is faster.", css) + body)

# ---------------- pipeline ----------------
nodes = [("simulator", "temperature,", "vibration, RPM"), ("IoT Hub", "ingest", ""), ("Functions", "failure risk, 30 d", "remaining life"),
         ("Cosmos DB", "partitioned", "by device"), ("API + dashboard", "REST, React", "")]
NW, NH, GX = 136, 74, 40
x0 = (880 - (5 * NW + 4 * GX)) // 2; y0 = 60
nb, lines, css = "", "", ""
for i, (a, b, c) in enumerate(nodes):
    x = x0 + i * (NW + GX)
    css += f".n{i} {{ animation: lit 6s ease-in-out infinite; animation-delay: {i*0.7:.1f}s; }}\n      "
    nb += f'<rect class="n{i}" x="{x}" y="{y0}" width="{NW}" height="{NH}" rx="8" fill="{SURFACE2}" stroke="{LINE}"/>'
    nb += f'<text x="{x+NW/2}" y="{y0+30}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">{a}</text>'
    nb += f'<text x="{x+NW/2}" y="{y0+50}" text-anchor="middle" font-size="12" fill="{INK2}">{b}</text>'
    if c: nb += f'<text x="{x+NW/2}" y="{y0+65}" text-anchor="middle" font-size="12" fill="{INK2}">{c}</text>'
    if i < 4:
        ly = y0 + NH / 2
        lines += f'<line class="flow" x1="{x+NW+6}" y1="{ly}" x2="{x+NW+GX-6}" y2="{ly}" stroke="{S1}" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 6"/>'
css += f".flow {{ animation: dash 1.2s linear infinite; }} @keyframes dash {{ to {{ stroke-dashoffset: -18; }} }} @keyframes lit {{ 0%,100% {{ stroke: {LINE}; }} 12% {{ stroke: {S1}; }} 30% {{ stroke: {LINE}; }} }}"
body = f'''  <text x="44" y="38" class="mono" font-size="12" fill="{INK2}">predictive-maintenance-iot / one reading, end to end</text>
{lines}{nb}
  <text x="44" y="178" font-size="12" fill="{INK2}">The data is synthetic, so no accuracy figure is claimed.</text>
</svg>
'''
save("pipeline.svg", head(880, 196, "Predictive maintenance pipeline",
  "Pipeline: a simulator sends readings to IoT Hub, Azure Functions score failure risk over 30 days and remaining useful life, results are stored in Cosmos DB partitioned by device, and a REST API feeds a React dashboard.", css) + body)

# ---------------- bedrock ladder ----------------
rungs = [("Build the tool", None, 0), ("Nobody has built it", "assumption", 1), ("The API stays stable", "prediction", 2), ("People want it", "assumption", 3)]
rb, css = "", ""
for i, (t, tag, lvl) in enumerate(rungs):
    y = 54 + i * 32; x = 44 + lvl * 34
    css += f".r{i} {{ animation: rev {NORMAL}s {EASE} both; animation-delay: {i*0.12:.2f}s; }}\n      "
    rb += f'<g class="r{i}"><rect x="{x}" y="{y}" width="264" height="26" rx="6" fill="{SURFACE2}" stroke="{LINE}"/>'
    rb += f'<text x="{x+12}" y="{y+17}" font-size="13" fill="{INK}">{t}</text>'
    if tag: rb += f'<text x="{x+274}" y="{y+17}" class="mono" font-size="12" fill="{INK2}">{tag}</text>'
    if i: rb += f'<path d="M{x-14} {y-6} v{13+6} h10" fill="none" stroke="{LINE}"/>'
    rb += '</g>'
css += f".res {{ animation: rev {NORMAL}s {EASE} both; animation-delay: 0.6s; }} @keyframes rev {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}"
body = f'''  <text x="44" y="38" class="mono" font-size="12" fill="{INK2}">bedrock / a claim, walked down to what it rests on (example)</text>
{rb}
  <g class="res"><rect x="560" y="118" width="276" height="56" rx="6" fill="{SURFACE2}" stroke="{LINE}"/><rect x="560" y="118" width="3" height="56" fill="{S1}"/>
    <text x="576" y="140" font-size="13" fill="{INK}">Weakest link: “people want it”</text>
    <text x="576" y="160" font-size="12" fill="{INK2}">Cheapest check: ask five likely users</text></g>
</svg>
'''
save("bedrock.svg", head(880, 196, "bedrock: a claim walked down to its assumptions",
  "Example. The claim 'build the tool' rests on three supports: nobody has built it (assumption), the API stays stable (prediction), and people want it (assumption). The weakest is 'people want it', and the cheapest check is to ask five likely users.", css) + body)
print("figures ok")

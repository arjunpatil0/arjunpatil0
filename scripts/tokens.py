"""Design tokens for the profile figures. One place to change the look.

Palette: the validated dataviz reference palette, dark mode.
Rules: marks carry the series colour, text wears text colours; no status
colours (green/amber/red) are used for data; motion is transform and opacity only.
"""
SURFACE = "#191919"      # chart surface
SURFACE2 = "#222222"     # raised tile / track
LINE = "#383838"         # hairlines, grid
MARK_NEUTRAL = "#4a4a4a" # context marks (app frames)
INK = "#efefef"          # primary text
INK2 = "#9c9c9c"         # secondary text (6:1 on SURFACE)
S1 = "#338ced"           # the single series colour

# contribution levels 1..4, ordinal blue ramp (validated: --mode dark --ordinal)
# (top face, front face, right face)
RAMP = {
    1: ("#1757ac", "#0f4a96", "#0e3d7e"),
    2: ("#257de0", "#1b64be", "#1757ac"),
    3: ("#6aabf1", "#338ced", "#2370cd"),
    4: ("#b6d5f8", "#6aabf1", "#338ced"),
}
EMPTY = "#262626"

SANS = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, "SF Mono", Consolas, monospace'

# motion tokens (seconds) and easing
FAST, NORMAL, SLOW = 0.18, 0.35, 0.6
EASE = "cubic-bezier(.22,1,.36,1)"

REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"

def head(w, h, title, desc, css, extra_defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
  <title id="t">{title}</title>
  <desc id="d">{desc}</desc>
  <defs>{extra_defs}
    <style>
      text {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      {REDUCED}
      {css}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="12" fill="{SURFACE}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="11.5" fill="none" stroke="{LINE}"/>
'''

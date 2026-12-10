# Design notes

Direction: a quiet technical portfolio. The visitor is a reviewer scanning for evidence, so the page leads with one identity card, then one figure per project, each next to the paragraph it summarizes. The memorable detail is the contribution city.

Rules the figures follow (from the dataviz, design-system, motion and accessibility guidance):

- One series colour (`#338ced`) on a neutral surface (`#191919`). No status colours (green, amber, red) are used for data.
- The city uses an ordinal blue ramp validated for dark mode with the dataviz validator (`--mode dark --ordinal`).
- Text wears text colours, never the data colour. Bars are at most 24 px, rounded only at the data end.
- Every chart has a table view under it in the README, and every image has descriptive alt text.
- Motion is transform and opacity only, 0.35 to 0.6 s, and exists only where it shows something: the playhead shows time, the dashes show data flow, the rise shows the year building up. It stops under `prefers-reduced-motion`.
- No decorative gradients, glows or loops.

Tokens live in `scripts/tokens.py`. Rebuild the figures with `python scripts/figures.py`. The city redraws nightly from `scripts/city.py`.

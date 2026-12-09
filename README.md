<h1 align="center">Arjun</h1>
<p align="center">
  Final-year B.E. student (AI &amp; ML) working where <b>GPUs, LLM inference and careful measurement</b> meet.
</p>

<p align="center">
  <img src="assets/proof-panel.svg" alt="Proof panel: governor 17.5 tok/s at 4 ms free per frame; adaptive GPU chunking v2 negative result, 20 reps, p = 0.0001; predictive-maintenance-iot with 2 models on 3 Azure services" width="880">
</p>

## The evidence

**[governor](https://github.com/arjunpatil0/governor)**: let a local LLM decode inside the gaps of a 60 fps GPU app.
- With 4 ms free per frame, a 14-group pausable gate produced **17.5 tok/s** where whole-token gating produced **0**, adding +0.28 pp late frames (inside the ±0.3 pp noise band).
- With 9.7 ms free: **48.2 tok/s** against 21.9.
- Verify: README tables are generated from logged data by `tools/readme_numbers.py`, and `--check` fails if they drift. Method: [`docs/V2_SPRINT4_LOW_SLACK.md`](https://github.com/arjunpatil0/governor/blob/master/docs/V2_SPRINT4_LOW_SLACK.md)

**[adaptive GPU chunking v2](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2)**: my hypothesis was wrong, and the study says so.
- Variance-adaptive chunking was **slower** than a static large batch in all three variable workloads (11,823 ms vs 2,757 ms on the variance ramp), 20 reps, p = 0.0001.
- Reversing the policy recovered most of the loss, which points at kernel-launch overhead.
- Verify: pre-registered criteria (p &lt; 0.05 *and* ≥ 5% effect) and raw results in [`experiments/variance_adaptive_v2`](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2/tree/main/experiments/variance_adaptive_v2)

**[predictive-maintenance-iot](https://github.com/arjunpatil0/predictive-maintenance-iot)**: simulated machines → IoT Hub → Azure Functions (failure-probability and remaining-useful-life models) → Cosmos DB → REST API and React dashboard.
- No accuracy figure is claimed, because none has been measured on real data.
- Verify: model code in [`ml-model/`](https://github.com/arjunpatil0/predictive-maintenance-iot/tree/main/ml-model)

**[bedrock](https://github.com/arjunpatil0/bedrock)**: a Claude Code skill that finds what a claim or plan really rests on, tags each support by type, and names the cheapest check. Worked example in [`skills/bedrock/references`](https://github.com/arjunpatil0/bedrock/tree/main/skills/bedrock/references).

> **Stated limits.** governor's results come from one machine (RTX 4070 Laptop, Windows 11), a synthetic CUDA foreground rather than a game, and 2–3 repetitions per cell. Each repo lists its own preconditions, and I'd rather you read those than take a headline on trust.

## How I work

- Fix the success criterion **before** looking at results, then report it either way.
- Generate the tables in a README from the logged data, so the text can't drift from the evidence.
- Treat a null or negative result as a result, and publish it.

## Currently

Pushing governor toward a real game workload (the `real-game` branch) and writing up what pausable decode costs and buys.

<sub>Built with GitHub-native Markdown and one hand-written SVG: no third-party image services, so nothing here can go down.</sub>

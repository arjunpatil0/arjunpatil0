<p align="center">
  <img src="assets/profile-card.svg" alt="Arjun (arjunpatil0). GPU scheduling and LLM inference. governor: 17.5 tokens per second with 4 ms of GPU time free per frame, against 0 for whole-token gating." width="880">
</p>

I'm a final-year engineering student studying AI and ML. Most of what I build sits between a GPU and something that wants to use it: schedulers, inference, and the benchmarks that show whether they worked.

## Featured work

### governor

<img src="assets/governor.svg" alt="Schematic. With 4 ms free per frame, a whole-token gate cannot fit a token in the gap and generates 0 tokens per second. A 14-group gate fits small decode pieces and generates 17.5 tokens per second." width="880">

Shares one laptop GPU between a 60 fps CUDA app and a local LLM by pausing llama.cpp decode between layer groups. When only 4 ms of GPU time is free per frame, a gate that waits for a whole token generates nothing, while the 14-group gate generates 17.5 tok/s on Llama-3.2-3B. The extra late frames it causes (+0.28 pp) are inside the measurement noise. The tables in the README are produced from the logged data by a script that fails when they disagree with it.

This is one machine, a synthetic foreground instead of a game, and 2 to 3 repetitions per cell. The repo lists the other preconditions.

<details>
<summary>Table: throughput by free time per frame</summary>

| Free time per frame | Whole-token gate | 14-group gate | Late frames added by 14-group decode |
|---|---|---|---|
| 9.7 ms | 21.9 tok/s | 48.2 tok/s | +0.00 pp |
| 4.0 ms | 0.0 tok/s | 17.5 tok/s | +0.28 pp |
| 2.0 ms | 0.0 tok/s | 7.2 tok/s | +1.71 pp |

Llama-3.2-3B, RTX 4070 Laptop, 60 fps synthetic CUDA foreground, clock locked at 1800 MHz.
</details>

[governor on GitHub](https://github.com/arjunpatil0/governor) · [Low-slack runs, method and limits](https://github.com/arjunpatil0/governor/blob/master/docs/V2_SPRINT4_LOW_SLACK.md)

### Adaptive GPU chunking

<img src="assets/chunking.svg" alt="Bar chart of total time on the variance-ramp workload. Adaptive chunking 11,823 ms, static matched chunk 7,670 ms, inverted adaptive 4,951 ms, one large static batch 2,757 ms. Lower is faster." width="880">

A test of whether adaptive chunk sizes speed up irregular CUDA workloads. They didn't. On the workload where variance ramps up, the adaptive scheduler took 11,823 ms against 2,757 ms for one large static batch. Each kernel launch has a fixed cost on this setup, and shrinking batches means more launches. Reversing the policy got most of the time back. The pass criteria were written down before the runs, and the adaptive scheduler failed them.

<details>
<summary>Table: total time in ms, all four workloads</summary>

| Workload | Adaptive | Static, matched | Static, large | Inverted adaptive |
|---|---:|---:|---:|---:|
| Uniform cost | 999 | 998 | 999 | 4,764 |
| Variance ramps up | 11,823 | 7,670 | 2,757 | 4,951 |
| Low, high, low, bursty | 9,942 | 6,877 | 2,725 | 4,551 |
| Always bursty | 33,670 | 27,440 | 6,924 | 6,906 |

20 repetitions per experiment. Differences between arms in the three variable workloads: p = 0.0001.
</details>

[Adaptive chunking v2 on GitHub](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2) · [Experiments and raw results](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2/tree/main/experiments/variance_adaptive_v2)

### predictive-maintenance-iot

<img src="assets/pipeline.svg" alt="Pipeline. A simulator sends readings to IoT Hub. Azure Functions score failure risk over 30 days and remaining useful life. Results are stored in Cosmos DB, partitioned by device, and a REST API feeds a React dashboard." width="880">

A small Azure pipeline for machine health. A simulator sends temperature, vibration and RPM readings through IoT Hub. Azure Functions score each reading with a 30-day failure-risk model and a remaining-useful-life model, and the results go to Cosmos DB, where a REST API and a React dashboard read them.

[predictive-maintenance-iot on GitHub](https://github.com/arjunpatil0/predictive-maintenance-iot)

### bedrock

<img src="assets/bedrock.svg" alt="Example. The claim 'build the tool' rests on three supports: nobody has built it (assumption), the API stays stable (prediction), and people want it (assumption). The weakest is 'people want it', and the cheapest check is to ask five likely users." width="880">

A Claude Code skill I wrote. You give it a claim or a decision and it asks what would have to be true, one level at a time, until it reaches something it can't justify further. Then it lists the weakest assumptions and the cheapest way to test each.

[bedrock on GitHub](https://github.com/arjunpatil0/bedrock)

## Activity

<img src="assets/city.svg" alt="An isometric city built from my contribution calendar: each day of the last year is a building, taller for more contributions, with weeks running left to right. Most activity is in the last three months." width="880">

Each building is one day of the last year, and taller means more contributions. It's drawn straight from my GitHub contribution calendar by [a short script](scripts/city.py) in this repo, so it reflects what happened and not a picture I made by hand.

## Currently

Writing up my first paper, on reproducible LLM inference on CPUs. Details after submission.

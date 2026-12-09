<p align="center">
  <img src="assets/profile-card.svg" alt="Arjun (arjunpatil0). GPU scheduling and LLM inference. governor: 17.5 tokens per second with 4 ms of GPU time free per frame." width="880">
</p>

I'm a final-year engineering student studying AI and ML. Most of what I build sits between a GPU and something that wants to use it: schedulers, inference, and the benchmarks that show whether they worked.

## Featured work

### governor

Shares one laptop GPU between a 60 fps CUDA app and a local LLM by pausing llama.cpp decode between layer groups. When only 4 ms of GPU time is free per frame, a gate that waits for a whole token generates nothing, while the 14-group gate generates 17.5 tok/s on Llama-3.2-3B. The extra late frames it causes (+0.28 pp) are inside the measurement noise. The tables in the README are produced from the logged data by a script that fails when they disagree with it.

This is one machine, a synthetic foreground instead of a game, and 2 to 3 repetitions per cell. The repo lists the other preconditions.

[Repo](https://github.com/arjunpatil0/governor) · [Low-slack runs](https://github.com/arjunpatil0/governor/blob/master/docs/V2_SPRINT4_LOW_SLACK.md)

### Adaptive GPU chunking

A test of whether adaptive chunk sizes speed up irregular CUDA workloads. They didn't. On the workload where variance ramps up, the adaptive scheduler took 11,823 ms against 2,757 ms for one large static batch (20 repetitions, p = 0.0001). Each kernel launch has a fixed cost on this setup, and shrinking batches means more launches. Reversing the policy got most of the time back. The pass criteria were written down before the runs, and the adaptive scheduler failed them.

[Repo](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2) · [Experiments](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2/tree/main/experiments/variance_adaptive_v2)

### predictive-maintenance-iot

A small Azure pipeline for machine health. A simulator sends temperature, vibration and RPM readings through IoT Hub. Azure Functions score each reading with a 30-day failure-risk model and a remaining-useful-life model, and the results go to Cosmos DB, where a REST API and a React dashboard read them. The data is synthetic, so I don't report an accuracy figure.

[Repo](https://github.com/arjunpatil0/predictive-maintenance-iot)

### bedrock

A Claude Code skill I wrote. You give it a claim or a decision and it asks what would have to be true, one level at a time, until it reaches something it can't justify further. Then it lists the weakest assumptions and the cheapest way to test each.

[Repo](https://github.com/arjunpatil0/bedrock)

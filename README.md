<p align="center">

  <img src="assets/profile-card.svg" alt="Arjun (arjunpatil0). GPU scheduling and LLM inference. governor: 17.5 tokens per second with 4 ms of GPU time free per frame." width="880">

</p>



I'm a final-year engineering student studying AI and ML. I build software that helps AI models run well on the hardware people actually have, mostly by sharing a graphics card (GPU) fairly between jobs, and I measure carefully whether each idea worked.



## Featured work



### governor



<img src="assets/governor.svg" alt="Schematic: a whole-token gate cannot fit a token in the free gap, while a 14-group gate fits small decode pieces into it." width="880">



**The problem:** a local AI model and a game (or any app that redraws the screen 60 times a second) both want the same laptop GPU. The app needs it in short bursts, and the AI model normally needs one long uninterrupted stretch, so either the app stutters or the model never gets a turn.

**What I built:** a way to pause the AI model in small steps, so it can use the short gaps between the app's frames.

**Result:** when only 4 ms of each 16.7 ms frame was free, the standard approach produced no text at all. Mine produced 17.5 tokens a second (a token is roughly a short word). The app missed slightly more frames (+0.28 percentage points), which is within the measurement noise. Every number in the repo's README is generated from the saved experiment logs by a script that fails if they disagree.

**Limits:** one laptop, a test program standing in for a real game, and 2 to 3 runs per setting.

<details>
<summary>Numbers behind the figure</summary>

| Free GPU time per frame | Standard approach (tokens/s) | Mine, paused in small steps (tokens/s) | Extra missed frames (percentage points) |
|---|---|---|---|
| 9.7 ms | 21.9 | 48.2 | +0.00 |
| 4.0 ms | 0.0 | 17.5 | +0.28 |
| 2.0 ms | 0.0 | 7.2 | +1.71 |

Model: Llama-3.2-3B. GPU: RTX 4070 Laptop, with a 60 frames-per-second test app running. From the generated tables in the governor README.

</details>

[Repo](https://github.com/arjunpatil0/governor) · [Low-slack runs](https://github.com/arjunpatil0/governor/blob/master/docs/V2_SPRINT4_LOW_SLACK.md)



### Reproducible LLM inference on CPUs

<img src="assets/inference.svg" alt="Schematic: the same prompt run with 1, 4 and 16 threads. The usual approach can give different outputs, while the reproducible engine gives identical outputs." width="880">

The goal: the same prompt gives the same answer on a CPU, however many threads it runs on. I'm writing this up as a paper, so the details will follow after submission.

### BovineGuard

<img src="assets/bovine.svg" alt="Schematic: camera video goes through detecting each cow, following it, telling cows apart, and flagging distress." width="880">

A computer-vision research prototype that watches a barn camera, follows individual cows and flags signs of distress.

### Adaptive GPU chunking



<img src="assets/chunking.svg" alt="Bar chart: adaptive chunking took 11,823 ms, static matched 7,670 ms, inverted adaptive 4,951 ms, one large static batch 2,757 ms." width="880">



I tested whether splitting GPU work into smaller, adaptive pieces would speed up work that gets more uneven over time. It didn't. The adaptive version took 11,823 ms, against 2,757 ms for one large batch (about 4.3 times slower), because every extra GPU call carries a fixed cost on this setup. I wrote the pass criteria down before running it, and it failed them, so I published it as a negative result.

<details>
<summary>Numbers behind the chart</summary>

| Strategy | Total time, work that gets more uneven |
|---|---|
| adaptive batches (mine) | 11,823 ms |
| fixed batch size, matched | 7,670 ms |
| adaptive, reversed | 4,951 ms |
| one large batch | 2,757 ms |

20 repetitions per experiment, RTX 4070, p = 0.0001 between arms.

</details>

[Repo](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2) · [Experiments](https://github.com/arjunpatil0/variance-aware-adaptive-gpu-chunking-v2/tree/main/experiments/variance_adaptive_v2)



### predictive-maintenance-iot



<img src="assets/pipeline.svg" alt="Pipeline: simulator, IoT Hub, Azure Functions with failure-risk and remaining-life models, Cosmos DB, then a REST API and a web dashboard." width="880">



A small cloud system on Azure that watches machine sensors and predicts which machines are about to fail. Simulated sensors send temperature, vibration and speed readings to Azure. For each reading, a model estimates the 30-day failure risk and another estimates how much useful life remains. The results are stored in a database and shown on a web dashboard. The data is synthetic, so I make no accuracy claim.

[Repo](https://github.com/arjunpatil0/predictive-maintenance-iot)



### bedrock



<img src="assets/bedrock.svg" alt="Example: bedrock walks 'build the tool' down to three assumptions and flags 'people want it' as the weakest, with a cheap check." width="880">



A tool I wrote for Claude Code, an AI coding assistant. You give it a belief or a plan, such as "I should build X". It lists what would have to be true for that to hold, flags the weakest assumptions, and suggests the cheapest way to check each one.

[Repo](https://github.com/arjunpatil0/bedrock)



## Activity



<img src="assets/city.svg" alt="An isometric city built from my contribution calendar: each day of the last year is a building, taller for more contributions." width="880">



Each building is one day of the last year, and taller means more contributions. It's drawn straight from my GitHub contribution calendar by [a short script](scripts/city.py) in this repo, so it reflects what happened and not a picture I made by hand.


## Currently

Writing up my first paper, on reproducible LLM inference on CPUs. Details after submission.

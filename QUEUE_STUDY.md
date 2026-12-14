# Synthetic queue and bot policy study

This separate simulation studies a **policy trade-off**, not the accuracy of Elo or any TrueSkill variant. Each player has a synthetic true skill and a noisy fixed estimated skill, belongs to one of two regions, arrives once and is matched once. The queue processes the oldest waiting player first, selects the closest eligible estimated skill from the same region, and uses a bot after 30 seconds when no human match exists. No explicit ping or latency model is implemented: same-region is a coarse proxy only. Bot skill is assumed equal to the estimate and its true gap is not measured.

Ten seeds use identical arrivals per policy, 600 seconds and up to one arrival per second. Strict accepts an estimated-skill gap ≤0.25; relaxed ≤0.75. Approximate normal intervals describe seed-to-seed variation and are not a guarantee for real game traffic.

| Policy | Mean wait | Bot share | Mean true skill gap, human matches |
|---|---:|---:|---:|
| Strict | 10.16 s | 18.0% | 0.390 |
| Relaxed | 4.44 s | 3.3% | 0.490 |

These numbers depend on simulation assumptions. Bot percentages are per arriving player, gaps are averaged across human-matched players, and waits include both human and bot matches. Gap comparisons condition on human matches, a different selected set under each policy. This is not evidence of player satisfaction or an actual policy improvement. See `queue_results.json` for approximate intervals.

Run `python queue_simulation.py --seeds 10` and `python -m unittest discover -s tests -v`. Four additional tests cover regional matching, gap and timeout, reproducibility and invalid parameters. No external dependencies are required by this module.

Not implemented: real network latency, explicit draw outcomes, rating updates, time-varying skill, repeated matches, abandonment, validation tuning, a reference TrueSkill implementation, full TrueSkill 2, and evaluation with real data. These remain future work. An actual matchmaking change requires operational monitoring and a carefully designed experiment with interference-aware allocation and guardrails for latency, queue abandonment, bot use and match quality.

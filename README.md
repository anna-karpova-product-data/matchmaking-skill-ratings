# Player skill ratings and matchmaking in a 1v1 football game

An educational, reproducible simulation of cold-start skill estimation and ranking-based matching. **All matches, abilities and telemetry are synthetic.** No real football product or company data is used.

## Question

Can we estimate a new player's skill quickly enough to pair them with appropriate opponents? We compare Elo, a Gaussian Bayesian paired-comparison model using the classic TrueSkill 1v1 update assumptions, and a simplified extension using an additional noisy performance signal.

**The third model is inspired by TrueSkill 2, not an implementation of TrueSkill 2.** Microsoft's model includes multiple additional factors, temporal dynamics and inference details not reproduced here. Both classic TrueSkill and TrueSkill 2 are Bayesian. This case is 1v1 only, does not model draws or teams, and is not a production-ready matchmaking service.

## Method

`experiment.py` generates fixed latent player abilities and a common random stream of 1v1 matches. For each match, models produce a predicted win probability **before** observing the outcome and any performance signal. They update only after the match. Evaluation compares the first five matches against subsequent matches with Brier score, log loss and accuracy; lower is better for the first two. The extra synthetic telemetry is created from the true simulated skill plus known noise, which favors the extended model and is not evidence of real-world improvement. Parameters are illustrative, not tuned or validated on held-out real data.

`matchmaking.py` runs a separate toy pairing simulation. Each period players are sorted by estimated skill and paired with their closest neighbor. It reports latent-skill gaps and the share above a threshold of 1 simulated skill unit. This requires the simulated oracle; true skill is unavailable in a real game. Each policy changes match history and receives different random draws, so results are illustrative and not a paired causal comparison. All players are available simultaneously; no queue time, region, latency, bots, team chemistry or incomplete observations are modeled.

## Example results

One run with 500 players, 40 matches each, seed 42:

| Rating | Brier: first five matches | Brier: later matches |
|---|---:|---:|
| Elo | 0.242 | 0.202 |
| Gaussian Bayesian 1v1 | 0.232 | 0.191 |
| Telemetry extension | 0.213 | 0.182 |

In the separate 25-period pairing simulation, mean oracle skill gaps were 0.648, 0.606 and 0.439 respectively. The synthetic feature is informative by construction; these figures depend heavily on the model and random seed. No statistical uncertainty is reported, so do not generalize the ranking to real players.

## Run

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python experiment.py --seed 42
python matchmaking.py --seed 42
```

Outputs: `results/summary.csv` and `results/matchmaking.csv`. To investigate unreliable telemetry, rerun `experiment.py --telemetry-sd 3`. The same value is used both to generate and weight the synthetic measurement; in practice, weighting and drift must be calibrated using held-out data.

## Limitations and next steps

Use real event definitions and temporally separated training, validation and test periods; tune every model comparably; measure calibration, uncertainty by player cohort and performance across random seeds and sessions; investigate changing skill and behavioral differences; simulate queues, draws, teams and latency; then validate interventions in an appropriately designed experiment. The analytical Gaussian update is approximate because it drops posterior correlation between players. There is no production serving, observability, security or operational validation.

## Sources

- Microsoft Research, [TrueSkill: A Bayesian Skill Rating System](https://www.microsoft.com/en-us/research/publication/trueskilltm-a-bayesian-skill-rating-system-2/).
- Minka, Cleven and Zaykov, [TrueSkill 2: An improved Bayesian skill rating system](https://www.microsoft.com/en-us/research/publication/trueskill-2-improved-bayesian-skill-rating-system/).
\n\n## Queue and bot policy simulation\n\nSee [QUEUE_STUDY.md](QUEUE_STUDY.md) for a separate synthetic study of wait time, bot usage and regional matching. It does not validate the rating algorithms.\n
---
license: cc-by-4.0
language:
- en
- es
pretty_name: Football predictions sealed before kick-off (PronosLab)
size_categories:
- 1K<n<10K
task_categories:
- tabular-classification
tags:
- football
- soccer
- sports
- forecasting
- calibration
- probabilities
- laliga
- premier-league
configs:
- config_name: predictions
  data_files: data/predictions.csv
  default: true
- config_name: seals
  data_files: data/seals.jsonl
---

# Football predictions sealed before kick-off

Match probabilities for European football, published before kick-off, with every result, including the ones we got wrong. By [PronosLab](https://pronoslab.com/en). Source repository with a daily update: [github.com/pronoslab/football-predictions](https://github.com/pronoslab/football-predictions).

## Track record

<!-- figures -->
Matches from 2026-11-06 to 2026-12-26. Only predictions sealed before kick-off count.

| Measure | Value |
| --- | --- |
| Predictions sealed and settled | 1,032 |
| Correct (home, draw or away) | 520 (50.4%, 95% interval 47.3–53.4%) |
| Wrong | 512 |
| Always picking the home team | 42.4% |
| Brier score (lower is better; equal thirds = 0.667) | 0.594 |
| Competitions | 22 |
| Seals in the chain | 1,598 |

![Predicted and observed hit rate](https://huggingface.co/datasets/pronoslab/football-predictions/resolve/main/assets/calibration.svg)

| Probability of the favourite | Matches | Predicted | Observed | 95% interval |
| --- | --- | --- | --- | --- |
| under 40% | 138 | 38.0% | 29.7% | 22.7–37.8% |
| 40-50% | 394 | 44.7% | 41.9% | 37.1–46.8% |
| 50-60% | 244 | 54.6% | 56.1% | 49.9–62.2% |
| 60-70% | 133 | 64.6% | 60.9% | 52.4–68.8% |
| 70% or more | 123 | 77.4% | 78.0% | 69.9–84.5% |
<!-- /figures -->

## Quick start

```python
import pandas as pd

df = pd.read_csv("https://huggingface.co/datasets/pronoslab/football-predictions/resolve/main/data/predictions.csv")
sealed = df[df["seal_hash"].notna() & (df["sealed_at_utc"] < df["kickoff_utc"])]
print(len(sealed), sealed["hit_1x2"].mean())
```

## Files

| File | Content |
| --- | --- |
| [`data/predictions.csv`](data/predictions.csv) | One row per settled match: probabilities, pick, score, result and seal |
| [`data/seals.jsonl`](data/seals.jsonl) | The full chain of seals. The content is `null` until the match ends |
| [`data/summary.json`](data/summary.json) | Track record, calibration and results by competition |
| [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) | Every column explained |

## Check it yourself

Each prediction gets a SHA-256 fingerprint before kick-off. Every fingerprint includes the previous one, so changing an old prediction would break all the ones after it.

```bash
python scripts/verify.py                    # recomputes the chain and compares every row with its seal
python scripts/evaluate.py --to 2026-12-22  # recomputes the track record up to a date
```

Both scripts need only Python 3.9 or later. They prove that the data has not changed since it was sealed. The date of the seals has its own proof: the last fingerprint of each day is recorded in Bitcoin with OpenTimestamps. The proofs are on the [verification page](https://pronoslab.com/en/verification).

## How the probabilities are made

The published figure can combine three sources: an analysis by AI agents, our own statistical model (Poisson and Elo) and the market probabilities. See the [methodology](https://pronoslab.com/en/methodology).

## Limits

- **The market is one of the inputs.** These figures do not measure what the AI would do on its own.
- **We do not claim to beat the market.** In a study of 967 sealed matches up to 22 December 2026, we got 50.9% right and the market favourite 51.9%.
- **We always pick the most likely result.** That has never been the draw so far, so every draw has counted as a miss.
- **Close matches are our weak spot.** Below 40% for the favourite, we have promised more than we delivered.
- **The history is short.** It starts in November 2026. Results by competition have very wide margins.
- Market data is not included. Player names and images are not included either.

## Licence

CC BY 4.0. Credit PronosLab with a link to [pronoslab.com](https://pronoslab.com/en/open-data). These are estimates for understanding football, not betting advice.

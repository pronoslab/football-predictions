# PronosLab: football predictions sealed before kick-off

[![Daily update](https://github.com/pronoslab/football-predictions/actions/workflows/update.yml/badge.svg)](https://github.com/pronoslab/football-predictions/actions/workflows/update.yml)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-1A1A1A)](LICENSE)
[![Code: MIT](https://img.shields.io/badge/code-MIT-1A1A1A)](LICENSE-CODE)

Match probabilities for European football, published before kick-off, with every result, including the ones we got wrong. CSV and JSON Lines, updated daily, free to use with credit.

[Website](https://pronoslab.com/en) · [Open data page](https://pronoslab.com/en/open-data) · [Track record](https://pronoslab.com/en/track-record) · [En español](#en-español)

## Track record

<!-- figures -->
Matches from 2026-11-06 to 2026-12-30. Only predictions sealed before kick-off count.

| Measure | Value |
| --- | --- |
| Predictions sealed and settled | 1,077 |
| Correct (home, draw or away) | 540 (50.1%, 95% interval 47.2–53.1%) |
| Wrong | 537 |
| Always picking the home team | 42.0% |
| Brier score (lower is better; equal thirds = 0.667) | 0.595 |
| Competitions | 22 |
| Seals in the chain | 1,646 |

![Predicted and observed hit rate](assets/calibration.svg)

| Probability of the favourite | Matches | Predicted | Observed | 95% interval |
| --- | --- | --- | --- | --- |
| under 40% | 144 | 37.9% | 29.2% | 22.4–37.1% |
| 40-50% | 412 | 44.6% | 41.7% | 37.1–46.6% |
| 50-60% | 256 | 54.6% | 56.2% | 50.1–62.2% |
| 60-70% | 141 | 64.6% | 60.3% | 52.0–68.0% |
| 70% or more | 124 | 77.4% | 78.2% | 70.2–84.6% |
<!-- /figures -->

## Quick start

```python
import pandas as pd

df = pd.read_csv("https://raw.githubusercontent.com/pronoslab/football-predictions/main/data/predictions.csv")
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

## Licence and credit

Data under [CC BY 4.0](LICENSE): use it, copy it and publish it, commercially too, with credit to PronosLab and a link to [pronoslab.com](https://pronoslab.com/en/open-data). Code under [MIT](LICENSE-CODE).

These are estimates for understanding football, not betting advice.

Found a mistake? Open an issue or write to hola@pronoslab.com.

## En español

Probabilidades de partidos de fútbol europeo publicadas antes del inicio, con todos los resultados, también los fallos. Incluye LaLiga, Segunda División y Copa del Rey.

- **Descarga:** [`predictions.csv`](data/predictions.csv), una fila por partido, con actualización diaria.
- **Comprobación:** `python scripts/verify.py` recalcula la cadena de sellos y compara cada fila con lo que se selló antes del partido.
- **Límites:** el mercado es una de nuestras fuentes y no decimos que acertemos más que él.
- **Licencia:** CC BY 4.0, citando a PronosLab con un enlace a [pronoslab.com](https://pronoslab.com/es/datos-abiertos).

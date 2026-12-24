# Data dictionary

All times are UTC. Probabilities are percentages from 0 to 100.

## data/predictions.csv

| Column | Meaning |
| --- | --- |
| `fixture_id` | Match identifier at PronosLab |
| `kickoff_utc` | Kick-off time, ISO 8601 |
| `competition` | Competition name |
| `home`, `away` | Teams |
| `prob_home`, `prob_draw`, `prob_away` | Probability of each result |
| `prob_over25` | Probability of more than 2.5 goals |
| `prob_btts` | Probability that both teams score |
| `confidence` | `low`, `medium` or `high` |
| `pick_1x2` | Most likely result: `1` home, `X` draw, `2` away |
| `home_score`, `away_score` | Score used to settle the prediction |
| `result_1x2` | Actual result: `1`, `X` or `2` |
| `hit_1x2` | `1` if the pick was right, `0` if not |
| `hit_ou25`, `hit_btts` | Same for over/under 2.5 goals and both teams to score. May be empty |
| `published_at_utc` | When the prediction was published |
| `seal_hash` | SHA-256 fingerprint of the seal. Empty in a few early matches without a seal |
| `sealed_at_utc` | When it was sealed |

When a prediction was revised before the match, the row holds the last version. All versions are in the chain of seals.

## data/seals.jsonl

One JSON object per line, in the order of the chain.

| Field | Meaning |
| --- | --- |
| `id` | Seal number. Numbers may skip; the chain is given by the fingerprints |
| `fixture_id`, `version` | Match and version of the prediction |
| `sealed_at`, `kickoff_at` | Seal time and the kick-off time known at that moment |
| `hash` | `sha256(prev_hash + payload)` |
| `prev_hash` | Fingerprint of the previous seal. The first one is 64 zeros |
| `revealed` | `true` once the match has ended |
| `payload` | The exact text that was sealed. `null` until the match ends |

The payload includes a random `nonce`, so nobody can guess the content from the fingerprint before the match ends.

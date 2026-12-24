"""Recompute the track record from data/predictions.csv. Usage: python scripts/evaluate.py [--to YYYY-MM-DD]"""
import argparse
import json
from collections import Counter, defaultdict

from common import brier, is_sealed, read_predictions, wilson

BANDS = [("under 40%", 0, 40), ("40-50%", 40, 50), ("50-60%", 50, 60), ("60-70%", 60, 70), ("70% or more", 70, 101)]


def evaluate(rows):
    sealed = [r for r in rows if is_sealed(r)]
    n = len(sealed)
    if n == 0:
        raise SystemExit("No sealed predictions to evaluate.")
    hits = sum(r["pick_1x2"] == r["result_1x2"] for r in sealed)
    results = Counter(r["result_1x2"] for r in sealed)
    lo, hi = wilson(hits, n)
    bands, comps = [], defaultdict(lambda: [0, 0])
    for name, a, b in BANDS:
        g = [r for r in sealed if a <= max(float(r[c]) for c in ("prob_home", "prob_draw", "prob_away")) < b]
        if g:
            h = sum(r["pick_1x2"] == r["result_1x2"] for r in g)
            said = sum(max(float(r[c]) for c in ("prob_home", "prob_draw", "prob_away")) for r in g) / len(g)
            bl, bh = wilson(h, len(g))
            bands.append({"favourite_probability": name, "matches": len(g), "predicted_pct": round(said, 1),
                          "observed_pct": round(h * 100 / len(g), 1), "ci95_low": bl, "ci95_high": bh})
    for r in sealed:
        comps[r["competition"]][0] += 1
        comps[r["competition"]][1] += r["pick_1x2"] == r["result_1x2"]
    return {
        "from": min(r["kickoff_utc"] for r in sealed)[:10], "to": max(r["kickoff_utc"] for r in sealed)[:10],
        "settled": len(rows), "sealed_before_kickoff": n, "excluded_without_valid_seal": len(rows) - n,
        "hits_1x2": hits, "misses_1x2": n - hits, "hit_rate_pct": round(hits * 100 / n, 1), "ci95_low": lo, "ci95_high": hi,
        "always_home_pct": round(results["1"] * 100 / n, 1), "draws_pct": round(results["X"] * 100 / n, 1),
        "draws_picked": sum(r["pick_1x2"] == "X" for r in sealed),
        "brier": round(sum(brier(r) for r in sealed) / n, 4), "brier_equal_thirds": 0.6667,
        "calibration": bands,
        "competitions": [{"competition": c, "matches": m, "hits": h, "hit_rate_pct": round(h * 100 / m, 1),
                          "ci95_low": wilson(h, m)[0], "ci95_high": wilson(h, m)[1]}
                         for c, (m, h) in sorted(comps.items(), key=lambda x: (-x[1][0], x[0]))],
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--to", help="only matches up to this UTC date (included)")
    a = ap.parse_args()
    rows = [r for r in read_predictions() if not a.to or r["kickoff_utc"][:10] <= a.to]
    print(json.dumps(evaluate(rows), indent=2, ensure_ascii=False))

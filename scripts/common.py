"""Shared helpers. Standard library only."""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GENESIS = "0" * 64
COLUMNS = ["fixture_id", "kickoff_utc", "competition", "home", "away", "prob_home", "prob_draw", "prob_away",
           "prob_over25", "prob_btts", "confidence", "pick_1x2", "home_score", "away_score", "result_1x2",
           "hit_1x2", "hit_ou25", "hit_btts", "published_at_utc", "seal_hash", "sealed_at_utc"]


def read_predictions(path=None):
    with open(path or DATA / "predictions.csv", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def read_seals(path=None):
    with open(path or DATA / "seals.jsonl", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def is_sealed(row):
    """True when the prediction was sealed before kick-off."""
    return bool(row["seal_hash"]) and bool(row["sealed_at_utc"]) and row["sealed_at_utc"] < row["kickoff_utc"]


def check_chain(seals):
    """Recompute the hash chain. Returns (revealed, problems)."""
    prev, revealed, problems = GENESIS, 0, []
    for s in seals:
        if s["prev_hash"] != prev:
            problems.append(f"seal {s['id']}: does not follow the previous seal")
        if s["payload"] is not None:
            revealed += 1
            if hashlib.sha256((s["prev_hash"] + s["payload"]).encode("utf-8")).hexdigest() != s["hash"]:
                problems.append(f"seal {s['id']}: content does not match its fingerprint")
        prev = s["hash"]
    return revealed, problems


def check_rows(rows, seals):
    """Compare each published row with the content sealed before the match."""
    by_hash = {s["hash"]: s for s in seals}
    checked, problems = 0, []
    for r in rows:
        if not r["seal_hash"]:
            continue
        s = by_hash.get(r["seal_hash"])
        if s is None:
            problems.append(f"match {r['fixture_id']}: its seal is not in the chain")
            continue
        if s["payload"] is None:
            continue
        p = json.loads(s["payload"])
        checked += 1
        if p["fixture_id"] != int(r["fixture_id"]) or p["pick_1x2"] != r["pick_1x2"]:
            problems.append(f"match {r['fixture_id']}: match or pick differs from the seal")
        for k in ("prob_home", "prob_draw", "prob_away"):
            if abs(float(p[k]) - float(r[k])) > 0.051:
                problems.append(f"match {r['fixture_id']}: {k} is {r[k]} but {p[k]} was sealed")
    return checked, problems


def wilson(hits, n, z=1.96):
    """95% confidence interval for a hit rate, in %."""
    if n == 0:
        return None, None
    p = hits / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round((mid - half) * 100, 1), round((mid + half) * 100, 1)


def brier(row):
    return sum((float(row[c]) / 100 - (row["result_1x2"] == k)) ** 2
               for c, k in (("prob_home", "1"), ("prob_draw", "X"), ("prob_away", "2")))

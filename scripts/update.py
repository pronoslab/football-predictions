"""Download the public data from pronoslab.com, check it and rebuild the summary, the chart and the README figures.

Usage: python scripts/update.py            (daily, from the website)
       python scripts/update.py --local D  (from a folder with predictions.csv and seals.json)
Nothing is written if a check fails.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from common import COLUMNS, DATA, ROOT, check_chain, check_rows, read_predictions, read_seals
from evaluate import evaluate

BASE = os.environ.get("PRONOSLAB_BASE", "https://pronoslab.com")
PAUSE = float(os.environ.get("PRONOSLAB_PAUSE", "0.5"))
API_LIMIT = 200  # seals per day that the API returns


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "pronoslab-open-data/1.0 (+https://pronoslab.com/en/open-data)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except OSError as e:
            if attempt == 3:
                raise SystemExit(f"Could not download {url}: {e}")
            time.sleep(5 * (attempt + 1))


def fetch_seals(known):
    """Ask only for new days and for days with content still hidden."""
    merged = {s["id"]: s for s in known}
    today = date.today() + timedelta(days=1)
    start = date.fromisoformat(known[-1]["sealed_at"][:10]) if known else date(2026, 11, 5)
    days = {s["sealed_at"][:10] for s in known if s["payload"] is None}
    while start <= today:
        days.add(start.isoformat())
        start += timedelta(days=1)
    for d in sorted(days):
        got = json.loads(get(f"{BASE}/api/v1/seals?date={d}"))["data"]
        if len(got) >= API_LIMIT:
            raise SystemExit(f"{d}: {len(got)} seals, the API may have cut the list")
        merged.update({s["id"]: s for s in got})
        time.sleep(PAUSE)
    return [merged[i] for i in sorted(merged)]


def chart(calibration):
    """Calibration chart: predicted against observed, with 95% intervals."""
    w, h, left, top, pw, ph = 760, 470, 70, 76, 660, 316
    y = lambda v: top + ph - v / 100 * ph
    slot = pw / len(calibration)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t" font-family="Arial, Helvetica, sans-serif">',
         '<title id="t">Predicted and observed hit rate by probability of the favourite</title>',
         f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
         '<text x="24" y="32" font-size="19" font-weight="700" fill="#1A1A1A">When we say 60%, does it happen 60% of the time?</text>',
         '<rect x="24" y="47" width="13" height="13" fill="#B8BCC2"/><text x="43" y="58" font-size="14" fill="#1A1A1A">Predicted</text>',
         '<rect x="124" y="47" width="13" height="13" fill="#1F7A3D"/><text x="143" y="58" font-size="14" fill="#1A1A1A">Observed, with 95% interval</text>']
    for v in range(0, 101, 20):
        o.append(f'<line x1="{left}" x2="{left + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#E3E5E8"/>'
                 f'<text x="{left - 10}" y="{y(v) + 5:.1f}" font-size="13" text-anchor="end" fill="#55595F">{v}%</text>')
    for i, b in enumerate(calibration):
        cx = left + slot * (i + .5)
        for dx, v, c in ((-39, b["predicted_pct"], "#B8BCC2"), (3, b["observed_pct"], "#1F7A3D")):
            o.append(f'<rect x="{cx + dx:.1f}" y="{y(v):.1f}" width="36" height="{v / 100 * ph:.1f}" fill="{c}"/>')
        ex = cx + 21
        o.append(f'<path d="M{ex:.1f} {y(b["ci95_low"]):.1f}V{y(b["ci95_high"]):.1f}M{ex - 5:.1f} {y(b["ci95_low"]):.1f}h10M{ex - 5:.1f} {y(b["ci95_high"]):.1f}h10" stroke="#1A1A1A" stroke-width="1.6" fill="none"/>')
        o.append(f'<text x="{cx - 21:.1f}" y="{y(b["predicted_pct"]) - 7:.1f}" font-size="12" text-anchor="middle" fill="#55595F">{b["predicted_pct"]:.0f}</text>')
        o.append(f'<text x="{ex:.1f}" y="{y(b["ci95_high"]) - 7:.1f}" font-size="13" font-weight="700" text-anchor="middle" fill="#1A1A1A">{b["observed_pct"]:.0f}</text>')
        o.append(f'<text x="{cx:.1f}" y="{top + ph + 21}" font-size="13" text-anchor="middle" fill="#1A1A1A">{b["favourite_probability"]}</text>')
        o.append(f'<text x="{cx:.1f}" y="{top + ph + 38}" font-size="12" text-anchor="middle" fill="#55595F">{b["matches"]} matches</text>')
    o.append(f'<text x="{left + pw / 2}" y="{h - 14}" font-size="13" text-anchor="middle" fill="#55595F">Probability given to the favourite. Source: PronosLab, CC BY 4.0</text></svg>')
    return "\n".join(o) + "\n"


def figures(s, seals):
    rows = "\n".join(f"| {b['favourite_probability']} | {b['matches']:,} | {b['predicted_pct']}% | {b['observed_pct']}% | {b['ci95_low']}–{b['ci95_high']}% |" for b in s["calibration"])
    return f"""Matches from {s['from']} to {s['to']}. Only predictions sealed before kick-off count.

| Measure | Value |
| --- | --- |
| Predictions sealed and settled | {s['sealed_before_kickoff']:,} |
| Correct (home, draw or away) | {s['hits_1x2']:,} ({s['hit_rate_pct']}%, 95% interval {s['ci95_low']}–{s['ci95_high']}%) |
| Wrong | {s['misses_1x2']:,} |
| Always picking the home team | {s['always_home_pct']}% |
| Brier score (lower is better; equal thirds = 0.667) | {s['brier']:.3f} |
| Competitions | {len(s['competitions'])} |
| Seals in the chain | {len(seals):,} |

![Predicted and observed hit rate](assets/calibration.svg)

| Probability of the favourite | Matches | Predicted | Observed | 95% interval |
| --- | --- | --- | --- | --- |
{rows}"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--local", type=Path)
    a = ap.parse_args()
    known = read_seals() if (DATA / "seals.jsonl").exists() else []
    old = len(read_predictions()) if (DATA / "predictions.csv").exists() else 0
    if a.local:
        text = (a.local / "predictions.csv").read_text(encoding="utf-8")
        seals = json.loads((a.local / "seals.json").read_text(encoding="utf-8"))["data"]
    else:
        text = get(f"{BASE}/data/pronoslab-predictions.csv")
        seals = fetch_seals(known)
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != COLUMNS:
        raise SystemExit(f"Unexpected columns: {reader.fieldnames}")
    rows = sorted(reader, key=lambda r: (r["kickoff_utc"], int(r["fixture_id"])))
    if len(rows) < old:
        raise SystemExit(f"Fewer rows than before ({len(rows)} < {old}): nothing was written")
    if len({r["fixture_id"] for r in rows}) != len(rows):
        raise SystemExit("Repeated matches")
    problems = check_chain(seals)[1] + check_rows(rows, seals)[1]
    old_hashes = {s["id"]: s["hash"] for s in known}
    problems += [f"seal {s['id']} changed since the last copy" for s in seals if old_hashes.get(s["id"], s["hash"]) != s["hash"]]
    if problems:
        sys.exit("Checks failed:\n" + "\n".join(problems[:20]))
    s = evaluate(rows)
    DATA.mkdir(exist_ok=True)
    with open(DATA / "predictions.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(DATA / "seals.jsonl", "w", encoding="utf-8") as fh:
        fh.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in seals)
    (DATA / "summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "assets" / "calibration.svg").write_text(chart(s["calibration"]), encoding="utf-8")
    for name in ("README.md", "HUGGINGFACE.md"):
        p = ROOT / name
        if p.exists():
            t = re.sub(r"(<!-- figures -->\n).*?(<!-- /figures -->)", lambda m: m[1] + figures(s, seals) + "\n" + m[2], p.read_text(encoding="utf-8"), flags=re.S)
            if name == "HUGGINGFACE.md":
                t = t.replace("](assets/", "](https://huggingface.co/datasets/pronoslab/football-predictions/resolve/main/assets/")
            p.write_text(t, encoding="utf-8")
    print(f"{len(rows)} rows, {len(seals)} seals, hit rate {s['hit_rate_pct']}%")


if __name__ == "__main__":
    main()

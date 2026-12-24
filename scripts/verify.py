"""Check that no prediction was changed after it was sealed. Usage: python scripts/verify.py"""
import sys

from common import check_chain, check_rows, read_predictions, read_seals

rows, seals = read_predictions(), read_seals()
revealed, chain = check_chain(seals)
checked, content = check_rows(rows, seals)
print(f"Chain: {len(seals)} seals, {revealed} with their content revealed.")
print(f"Rows: {checked} published predictions compared with what was sealed.")
if seals:
    print(f"Last fingerprint: {seals[-1]['hash']}")
problems = chain + content
for p in problems[:20]:
    print("PROBLEM", p)
print("FAILED" if problems else "OK: every seal matches.")
sys.exit(1 if problems else 0)

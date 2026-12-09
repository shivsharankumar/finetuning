import json, sys
from collections import Counter

rows = [json.loads(l) for l in open(sys.argv[1])]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3          # phrase length
grams = Counter()
for r in rows:
    w = r["text"].lower().split()
    grams.update({" ".join(w[i:i+n]) for i in range(len(w) - n + 1)})

print(f"{len(rows)} rows. Top {n}-word phrases (>= 10% rows):")
for g, c in grams.most_common(25):
    if c / len(rows) >= 0.10: print(f"  {c:3}x ({c/len(rows):.0%})  {g}")
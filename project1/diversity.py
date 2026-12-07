import json, sys
from collections import Counter

rows = [json.loads(l) for l in open(sys.argv[1])]
grams = Counter()
for r in rows:
    w = r["text"].lower().split()
    grams.update({" ".join(w[i:i+3]) for i in range(len(w) - 2)})   # har row mein ek baar gino

print(f"{len(rows)} rows. Sabse zyada repeat hone wale 3-word phrases:")
for g, n in grams.most_common(15):
    if n >= 3: print(f"  {n:3}x ({n/len(rows):.0%})  {g}")
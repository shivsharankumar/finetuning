import json, random, csv, sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1])]
per_group = int(sys.argv[2]) if len(sys.argv) > 2 else 5
random.seed(0)

groups = defaultdict(list)
for r in rows:
    groups[r["attrs"]["language"]].append(r)          # language ke hisaab se group

sample = []
for lang, items in groups.items():
    sample += random.sample(items, min(per_group, len(items)))

with open("project1/data/audit_sheet.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["text", "language", "judge_kept", "judge_reason", "MY_VERDICT (ok/bad)", "MY_NOTE"])
    for r in sample:
        v = r.get("judge", {})
        kept = bool(v.get("is_adverse_reaction") and v.get("coherent") and not v.get("red_flags"))
        w.writerow([r["text"], r["attrs"]["language"], kept, v.get("reason", ""), "", ""])

print(f"{len(sample)} rows → project1/data/audit_sheet.csv")
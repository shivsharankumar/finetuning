import json, random, re, hashlib
from pathlib import Path
from collections import Counter, defaultdict

random.seed(42)
D = Path("project1/data")
OUT = D / "final"; OUT.mkdir(parents=True, exist_ok=True)
LABELS = ["Adverse Reaction", "Order Status", "Refund/Return", "Cancellation",
          "Payment/COD", "Product Query", "Pre-sales/Shipping", "Other"]
SYSTEM = ("You are GlowNest's support ticket classifier. Read the customer message and reply "
          'with JSON only: {"intent": "<one of: ' + ", ".join(LABELS) + '>"}')

def load(p): return [json.loads(l) for l in open(p)]
def norm(t): return re.sub(r"\s+", " ", t.lower()).strip()

# --- 1. Bitext (pehle se split hai) ---
bitext = {s: load(D / "interim" / f"{s}.jsonl") for s in ["train", "valid", "test"]}

# --- 2. Synthetic + ambiguity filter ---
adverse = load(D / "synthetic" / "adverse_clean.jsonl")
pq = load(D / "synthetic" / "pq_clean.jsonl")
OTHER_BRAND = re.compile(r"dusre|doosre|kisi aur|other brand|another brand|दूसरे|किसी और")
before = len(pq)
pq = [r for r in pq if "ANOTHER brand" not in r["attrs"]["qtype"] or OTHER_BRAND.search(r["text"].lower())]
print(f"PQ ambiguity filter: dropped {before - len(pq)}")

for r in adverse + pq:
    r["lang"] = r["attrs"]["language"].split()[0].lower()   # casual/simple/hindi/broken

# --- 3. Synthetic ka stratified split (label ke hisaab se) ---
synth = {"train": [], "valid": [], "test": []}
for items in (adverse, pq):
    random.shuffle(items)
    n = len(items); a, b = int(n * 0.8), int(n * 0.9)
    synth["train"] += items[:a]; synth["valid"] += items[a:b]; synth["test"] += items[b:]

# --- 4. Jodo + poore data pe dedup (test pehle, taaki test ki row train se hate) ---
seen, final, dups = set(), {}, 0
for split in ["test", "valid", "train"]:
    rows = []
    for r in bitext[split] + synth[split]:
        k = norm(r["text"])
        if k in seen: dups += 1; continue
        seen.add(k); rows.append(r)
    random.shuffle(rows); final[split] = rows
print(f"Cross-split duplicates removed: {dups}")

# --- 5. Chat format (MLX) + metadata (eval ke liye) ---
for split, rows in final.items():
    with open(OUT / f"{split}.jsonl", "w") as f, open(OUT / f"{split}_meta.jsonl", "w") as fm:
        for r in rows:
            assert r["label"] in LABELS, r["label"]
            f.write(json.dumps({"messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": r["text"]},
                {"role": "assistant", "content": json.dumps({"intent": r["label"]}, ensure_ascii=False)},
            ]}, ensure_ascii=False) + "\n")
            fm.write(json.dumps({"text": r["text"], "label": r["label"], "source": r.get("source", "bitext"),
                                 "lang": r.get("lang", "en"), "hard_negative": r.get("hard_negative", False)},
                                ensure_ascii=False) + "\n")

# --- 6. Naya test seal + report ---
h = hashlib.sha256((OUT / "test.jsonl").read_bytes()).hexdigest()[:16]
(OUT / "TEST_SEALED.txt").write_text(f"sha256:{h}\nFinal test set. Project end tak mat kholna.\n")

print(f"\n{'Category':22} {'train':>6} {'valid':>6} {'test':>6}")
for lab in LABELS:
    c = [sum(r["label"] == lab for r in final[s]) for s in ["train", "valid", "test"]]
    print(f"{lab:22} {c[0]:>6} {c[1]:>6} {c[2]:>6}")
print("Train language mix:", Counter(r.get("lang", "en") for r in final["train"]).most_common())
print("Test sealed:", h)
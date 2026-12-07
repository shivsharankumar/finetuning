import json, random, re, hashlib
from collections import Counter, defaultdict
from pathlib import Path
from datasets import load_dataset

random.seed(42)
OUT = Path("project1/data/interim"); OUT.mkdir(parents=True, exist_ok=True)

# --- 1. Bitext intents → GlowNest ki 8 categories ---
MAP = {
    "track_order": "Order Status", "delivery_period": "Order Status",
    "get_refund": "Refund/Return", "track_refund": "Refund/Return",
    "check_refund_policy": "Refund/Return",
    "cancel_order": "Cancellation", "check_cancellation_fee": "Cancellation",
    "payment_issue": "Payment/COD", "check_payment_methods": "Payment/COD",
    "delivery_options": "Pre-sales/Shipping",
    # TODO (homework): baaki intents tum decide karo
}
DROP = {"create_account", "delete_account", "edit_account", "switch_account",
        "newsletter_subscription", "recover_password", "registration_problems"}

# --- 2. Placeholders ko realistic values se bharo ---
def fill(m):
    k = m.group(1).lower()
    if "order number" in k: return f"GN{random.randint(100000, 999999)}"
    if "company" in k:      return "GlowNest"
    if "amount" in k:       return f"Rs {random.randint(199, 2999)}"
    return "support page"

ds = load_dataset("bitext/Bitext-customer-support-llm-chatbot-training-dataset", split="train")

seen, rows, unmapped = set(), [], Counter()
stats = Counter()
for r in ds:
    intent = r["intent"]
    if intent in DROP: stats["dropped_irrelevant"] += 1; continue
    if intent not in MAP: unmapped[intent] += 1; continue

    text = re.sub(r"\{\{(.*?)\}\}", fill, r["instruction"]).strip()
    key = re.sub(r"\s+", " ", text.lower())          # normalize for dedup
    if key in seen: stats["dropped_duplicate"] += 1; continue
    if not (5 <= len(text) <= 500): stats["dropped_length"] += 1; continue
    seen.add(key)
    rows.append({"text": text, "label": MAP[intent], "lang": "en", "source": "bitext"})

print("Cleaning stats:", dict(stats))
print("Unmapped (homework):", dict(unmapped))

# --- 3. Balance: har category max 600 ---
by_label = defaultdict(list)
for r in rows: by_label[r["label"]].append(r)
for lab in by_label:
    random.shuffle(by_label[lab])
    by_label[lab] = by_label[lab][:600]

# --- 4. Stratified split 80/10/10 (har category se same ratio) ---
splits = {"train": [], "valid": [], "test": []}
for lab, items in by_label.items():
    n = len(items); a, b = int(n * 0.8), int(n * 0.9)
    splits["train"] += items[:a]; splits["valid"] += items[a:b]; splits["test"] += items[b:]

for name, items in splits.items():
    random.shuffle(items)
    with open(OUT / f"{name}.jsonl", "w") as f:
        for r in items: f.write(json.dumps(r, ensure_ascii=False) + "\n")

# --- 5. Test set seal karo ---
digest = hashlib.sha256((OUT / "test.jsonl").read_bytes()).hexdigest()[:16]
(OUT / "TEST_SEALED.txt").write_text(f"sha256:{digest}\nIs file ko project ke end tak mat kholna.\n")

# --- 6. Report ---
print(f"\n{'Category':22} {'train':>6} {'valid':>6} {'test':>6}")
for lab in sorted(by_label):
    c = [sum(r["label"] == lab for r in splits[s]) for s in splits]
    print(f"{lab:22} {c[0]:>6} {c[1]:>6} {c[2]:>6}")
print("Test sealed:", digest)
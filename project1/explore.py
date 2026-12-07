from datasets import load_dataset
from collections import Counter
import re

ds = load_dataset("bitext/Bitext-customer-support-llm-chatbot-training-dataset", split="train")
print("Rows:", len(ds), "| Columns:", ds.column_names)

# 1. Har intent kitni baar aaya
counts = Counter(ds["intent"])
print(f"\n{len(counts)} intents:")
for intent, n in counts.most_common():
    print(f"  {intent:28} {n}")

# 2. Kuch asli examples padho (sabse important step!)
for intent in ["track_order", "get_refund", "complaint", "payment_issue"]:
    rows = [r for r in ds if r["intent"] == intent][:3]
    print(f"\n--- {intent} ---")
    for r in rows:
        print("  ", r["instruction"])

# 3. Placeholders kitne hain
ph = Counter(m for t in ds["instruction"] for m in re.findall(r"\{\{(.*?)\}\}", t))
print("\nTop placeholders:", ph.most_common(8))

# 4. Exact duplicates kitne hain
texts = [t.strip().lower() for t in ds["instruction"]]
print("Exact duplicates:", len(texts) - len(set(texts)))
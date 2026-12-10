import json, sys
from mlx_lm import load, generate

ADAPTER = sys.argv[1] if len(sys.argv) > 1 else None          # None = base model
model, tok = load("mlx-community/Qwen3-0.6B-4bit", adapter_path=ADAPTER)
SYSTEM = json.loads(open("project1/data/final/train.jsonl").readline())["messages"][0]["content"]

PROBES = [  # (message, sahi answer)
    ("mera order kab aayega 5 din ho gaye", "Order Status"),
    ("मेरा पैसा वापस करो", "Refund/Return"),
    ("order cancel kar do please", "Cancellation"),
    ("COD available hai kya pincode 110092 pe", "Payment/COD"),
    ("serum lagane ke baad face pe daane aa gaye", "Adverse Reaction"),
    ("my lips got swollen after using the lip balm", "Adverse Reaction"),
    ("kya ye sunscreen oily skin ke liye theek hai?", "Product Query"),
    ("meri skin sensitive hai aur aapke serum se jal gayi", "Adverse Reaction"),
]

correct = 0
for text, truth in PROBES:
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    out = generate(model, tok, prompt=prompt, max_tokens=30).strip()
    ok = truth in out; correct += ok
    print(f"{'✅' if ok else '❌'} want={truth:18} got={out[:45]:45} | {text}")
print(f"\n{correct}/{len(PROBES)} correct")
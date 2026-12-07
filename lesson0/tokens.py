from mlx_lm import load
model, tok = load("mlx-community/Qwen3-0.6B-4bit")

for s in ["Where is my order? I want a refund.",
          "Mera order kahan hai? Mujhe refund chahiye.",
          "मेरा ऑर्डर कहाँ है? मुझे रिफंड चाहिए।"]:
    ids = tok.encode(s)
    print(len(ids), "tokens |", [tok.decode([i]) for i in ids])
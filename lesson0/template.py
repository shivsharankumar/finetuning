from mlx_lm import load
_, tok = load("mlx-community/Qwen3-0.6B-4bit")
msgs = [{"role": "system", "content": "You are a support agent."},
        {"role": "user", "content": "Refund kab milega?"}]
print(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True))
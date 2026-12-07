import mlx.core as mx, mlx.nn as nn
from mlx_lm import load
model, tok = load("mlx-community/Qwen3-0.6B-4bit")

def loss_of(text):
    ids = mx.array([tok.encode(text)])
    logits = model(ids[:, :-1])                       # har position pe agla token guess
    loss = nn.losses.cross_entropy(logits, ids[:, 1:]).mean()
    return loss.item(), mx.exp(loss).item()           # (loss, perplexity)

print("1",loss_of("The customer wants a refund for the damaged product."))
print("2",loss_of("product damaged the refund customer a for wants The."))
print("3",loss_of("Customer ko damaged product ka refund chahiye."))
# text = "The customer wants a refund"
text = "1, 2, 3, 4, 5, 6, 7, 8, 9, 10"
# ya: "The capital of France is Paris."
print("encoded",tok.encode(text))
ids = mx.array([tok.encode(text)])
# print("ids",ids,ids[:,:-1],ids[:,1:])
logits = model(ids[:, :-1])
print("logits",logits,logits.shape)
probs = mx.softmax(logits, axis=-1)[0]
print("probs\n",probs,probs.shape,enumerate(ids[0, 1:].tolist()))
for i, t in enumerate(ids[0, 1:].tolist()):
    p = probs[i, t].item()
    top = mx.argmax(probs[i]).item() == t
    print(f"{tok.decode([t])!r:12} p={p:.2f}  argmax_sahi={top}  loss={-mx.log(probs[i,t]).item():.2f}")    
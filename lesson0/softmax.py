import math
scores = {"2": 20.0, "1": 2.0, "a": 1.0, "x": -3.0}   # model ke raw scores
total = sum(math.exp(s) for s in scores.values())
for tok, s in scores.items():
    p = math.exp(s) / total
    print(f"{tok!r}: p={p:.4f}  loss={-math.log(p):.2e}")


    
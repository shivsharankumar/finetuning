import os, json, random
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
MODEL = os.environ["TEACHER_MODEL"]
random.seed(7)

PRODUCTS  = ["face serum", "sunscreen", "face wash", "moisturizer", "lip balm",
             "toner", "night cream", "under-eye cream", "body lotion", "hair oil"]
SYMPTOMS  = ["redness and stinging", "small bumps / breakouts", "swelling of lips or eyelids",
             "eyes watering and irritation", "skin peeling", "itchy hives on neck",
             "dark patches after use", "burning feeling on cheeks"]
SEVERITY  = ["mild, just worried", "moderate, stopped using it",
             "severe, went to a doctor / thinking of going"]
MOOD      = ["calm and polite", "worried", "angry", "sarcastic"]
LANGUAGE  = ["casual Hinglish (Roman script)", "simple Indian English",
             "Hindi in Devanagari script", "broken English mixed with Hindi words"]
LENGTH    = ["very short, one line, under 12 words", "2-3 short lines", "a longer message, 4-5 lines"]
STYLE     = ["all lowercase, no punctuation", "has 1-2 spelling mistakes",
             "uses an emoji or two", "normal WhatsApp style"]
EXTRA     = ["nothing else", "also wants a refund", "also asks about ingredients",
             "also wants to cancel another order"]
COMPAT = {
    "lip balm":        ["swelling of lips or eyelids", "dark patches after use", "redness and stinging"],
    "under-eye cream": ["swelling of lips or eyelids", "eyes watering and irritation", "dark patches after use"],
    "hair oil":        ["itchy hives on neck", "small bumps / breakouts", "eyes watering and irritation", "redness and stinging"],
}
PROMPT = """You are writing ONE realistic customer support message for an Indian skincare D2C brand.
The customer had a bad skin reaction after using a product.

Product: {product}
What happened (describe it in the customer's OWN everyday words, do NOT copy this phrase): {symptom}
Severity: {severity}
Mood: {mood}
Language: {language}
Length: {length}
Writing style: {style}
Also: {extra}

Write only the message text. No quotes, no explanation."""

out = Path("project1/data/synthetic"); out.mkdir(parents=True, exist_ok=True)
N = int(os.environ.get("N", 20))
with open(out / "adverse_raw.jsonl", "w") as f:
    for i in range(N):
        # har ticket ke liye naya random combination
        product  = random.choice(PRODUCTS)
        symptom  = random.choice(COMPAT.get(product, SYMPTOMS))
        language = random.choice(LANGUAGE)
        style    = random.choice([s for s in STYLE
                                  if not (language.startswith("Hindi") and "lowercase" in s)])

        attrs = dict(product=product, symptom=symptom,
                     severity=random.choice(SEVERITY), mood=random.choice(MOOD),
                     language=language, length=random.choice(LENGTH),
                     style=style, extra=random.choice(EXTRA))

        resp = client.chat.completions.create(
            model=MODEL, temperature=1.0,
            messages=[{"role": "user", "content": PROMPT.format(**attrs)}])
        text = resp.choices[0].message.content.strip()
        f.write(json.dumps({"text": text, "label": "Adverse Reaction",
                            "source": "synthetic", "attrs": attrs}, ensure_ascii=False) + "\n")
        print(f"[{i+1}/{N}] ({attrs['product']}, {attrs['language'][:12]}) {text}\n")
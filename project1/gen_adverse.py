import os, json, random,time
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
    "face serum":      ["redness and stinging", "small bumps / breakouts", "burning feeling on cheeks", "skin peeling", "dark patches after use"],
    "sunscreen":       ["redness and stinging", "eyes watering and irritation", "small bumps / breakouts", "burning feeling on cheeks"],
    "face wash":       ["redness and stinging", "eyes watering and irritation", "skin peeling", "small bumps / breakouts"],
    "moisturizer":     ["redness and stinging", "small bumps / breakouts", "burning feeling on cheeks", "dark patches after use"],
    "lip balm":        ["swelling of lips or eyelids", "dark patches after use", "redness and stinging"],
    "toner":           ["redness and stinging", "burning feeling on cheeks", "skin peeling"],
    "night cream":     ["redness and stinging", "small bumps / breakouts", "dark patches after use", "itchy hives on neck"],
    "under-eye cream": ["swelling of lips or eyelids", "eyes watering and irritation", "dark patches after use"],
    "body lotion":     ["itchy hives on neck", "small bumps / breakouts", "skin peeling", "redness and stinging"],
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

def call_teacher(prompt, tries=3):
    for t in range(tries):
        try:
            resp = client.chat.completions.create(
                model=MODEL, temperature=1.0, timeout=60,
                messages=[{"role": "user", "content": prompt}])
            content = resp.choices[0].message.content if resp.choices else None
            if content and content.strip():
                return content.strip()
            print(f"   ⚠️ khaali response (try {t+1})")
        except Exception as e:
            print(f"   ⚠️ API error (try {t+1}): {e}")
        time.sleep(2 ** t)          # 1s, 2s, 4s
    return None                     # 3 baar fail → chhod do

out = Path("project1/data/synthetic"); out.mkdir(parents=True, exist_ok=True)
N = int(os.environ.get("N", 20))

path = out / "adverse_raw.jsonl"
done = sum(1 for _ in open(path)) if path.exists() else 0      # pehle se kitni bani hain
print(f"Already done: {done}, target: {N}")
random.seed(7 + done)          # resume pe naye combinations, purane repeat nahi
skipped = 0

with open(path, "a") as f:     # "a" = append: purani rows safe
    for i in range(done, N):
        product  = random.choice(PRODUCTS)
        symptom  = random.choice(COMPAT[product])
        language = random.choices(LANGUAGE, weights=[45, 30, 15, 10])[0]
        style    = random.choice([s for s in STYLE
                                  if not (language.startswith("Hindi") and "lowercase" in s)])
        mood     = random.choices(MOOD,  weights=[35, 35, 22, 8])[0]
        extra    = random.choices(EXTRA, weights=[45, 30, 10, 15])[0]
        attrs = dict(product=product, symptom=symptom,
                     severity=random.choice(SEVERITY), mood=mood,
                     language=language, length=random.choice(LENGTH),
                     style=style, extra=extra)

        text = call_teacher(PROMPT.format(**attrs))
        if text is None:
            skipped += 1
            continue

        for a, b in {"—": " - ", "–": "-", "“": '"', "”": '"', "’": "'", "‘": "'"}.items():
            text = text.replace(a, b)

        f.write(json.dumps({"text": text, "label": "Adverse Reaction",
                            "source": "synthetic", "attrs": attrs}, ensure_ascii=False) + "\n")
        f.flush()              # har row turant disk pe, crash pe bhi safe
        print(f"[{i+1}/{N}] ({product}, {language[:12]}, {mood}) {text}\n")

print(f"Done. Skipped (API failed 3x): {skipped}")
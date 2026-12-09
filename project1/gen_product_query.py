import os, json, random, time
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
MODEL = os.environ["TEACHER_MODEL"]

PRODUCTS = ["face serum", "sunscreen", "face wash", "moisturizer", "lip balm",
            "toner", "night cream", "under-eye cream", "body lotion", "hair oil"]

# (question type, weight). Pehle 4 = hard negatives
QTYPES = [
    ("asks if the product is allergy-free or safe for sensitive skin", 15),
    ("asks if the product will cure/reduce pimples, tanning, dark spots or redness they already have", 15),
    ("had a reaction from ANOTHER brand in the past, asks if this one is safe", 10),
    ("a friend or family member had a reaction, asks if they should still try it", 5),
    ("asks if it suits their skin type (oily / dry / combination)", 20),
    ("asks how to use it (how often, morning or night, with which other product)", 15),
    ("asks how long before they see results", 10),
    ("asks the difference between two of the brand's products", 10),
]
MOOD     = ["curious", "confused", "skeptical", "excited"]
LANGUAGE = ["casual Hinglish (Roman script)", "simple Indian English",
            "Hindi in Devanagari script", "broken English mixed with Hindi words"]
LENGTH   = ["very short, one line, under 12 words", "2-3 short lines", "a longer message, 4-5 lines"]
STYLE    = ["all lowercase, no punctuation", "has 1-2 spelling mistakes",
            "uses an emoji or two", "normal WhatsApp style"]

PROMPT = """You are writing ONE realistic customer message to an Indian skincare D2C brand's support.
The customer has NOT had any reaction from this brand's product. They are only asking a question.

Product: {product}
Question type: {qtype}
Mood: {mood}
Language: {language}
Length: {length}
Writing style: {style}

Say it the way a normal Indian person would in {language}. Never use placeholders like [name].
Write only the message text. No quotes, no explanation."""

def call_teacher(prompt, tries=3):
    for t in range(tries):
        try:
            resp = client.chat.completions.create(model=MODEL, temperature=1.0, timeout=60,
                                                  messages=[{"role": "user", "content": prompt}])
            c = resp.choices[0].message.content if resp.choices else None
            if c and c.strip(): return c.strip()
            print(f"   ⚠️ khaali response (try {t+1})")
        except Exception as e:
            print(f"   ⚠️ API error (try {t+1}): {e}")
        time.sleep(2 ** t)
    return None

out = Path("project1/data/synthetic"); out.mkdir(parents=True, exist_ok=True)
path = out / "pq_raw.jsonl"
N = int(os.environ.get("N", 20))
done = sum(1 for _ in open(path)) if path.exists() else 0
random.seed(11 + done)
print(f"Already done: {done}, target: {N}")

with open(path, "a") as f:
    for i in range(done, N):
        qtype    = random.choices([q for q, _ in QTYPES], weights=[w for _, w in QTYPES])[0]
        language = random.choices(LANGUAGE, weights=[45, 30, 15, 10])[0]
        style    = random.choice([s for s in STYLE if not (language.startswith("Hindi") and "lowercase" in s)])
        attrs = dict(product=random.choice(PRODUCTS), qtype=qtype, mood=random.choice(MOOD),
                     language=language, length=random.choice(LENGTH), style=style)

        text = call_teacher(PROMPT.format(**attrs))
        if text is None: continue
        for a, b in {"—": " - ", "–": "-", "“": '"', "”": '"', "’": "'", "‘": "'"}.items():
            text = text.replace(a, b)

        hard = QTYPES.index(next(q for q in QTYPES if q[0] == qtype)) < 4
        f.write(json.dumps({"text": text, "label": "Product Query", "source": "synthetic",
                            "hard_negative": hard, "attrs": attrs}, ensure_ascii=False) + "\n")
        f.flush()
        print(f"[{i+1}/{N}] {'🪤' if hard else '  '} ({attrs['product']}, {language[:12]}) {text}\n")
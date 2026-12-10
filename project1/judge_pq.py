import os, json,re, time
from pathlib import Path
from collections import Counter
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
JUDGE = os.environ["JUDGE_MODEL"]
D = Path("project1/data/synthetic")
RAW, JUDGED, CLEAN = D / "pq_raw.jsonl", D / "pq_judged.jsonl", D / "pq_clean.jsonl"
RUBRIC = """You check synthetic support tickets for an Indian skincare brand.
These messages are supposed to be PRODUCT QUESTIONS: the customer has NOT had any
bad reaction from THIS brand's product. Short, broken, incomplete messages are NORMAL
for real customers, never penalise brevity.

Intended attributes: {attrs}
Message:
<<<{text}>>>

Answer ONLY with JSON:
{{"reports_own_reaction": true/false,  // does the customer say THIS brand's product already caused them a bad physical effect?
  "is_product_question": true/false,  // is it mainly a question about a product (suitability, usage, safety, results, comparison)?
  "red_flags": [ ...list any that apply... ],
  "reason": "one short line"}}

Red flags (include the exact name if present):
- "literary": poetic comparisons or jokes a real customer would not write
- "too_polished": long message with perfect grammar and structure, like an essay
- "slash_artifact": alternatives with a slash, like "Bhai/Madam"
- "meta_text": text like "Here is the message" or quotes around the whole message
- "wrong_language": language clearly differs from the intended one

Examples:
"kya ye sunscreen allergy-free hai?" -> reports_own_reaction false, is_product_question true
"dusre brand ki cream se rashes hue the, ye wala safe hai?" -> reports_own_reaction false (reaction was from ANOTHER brand), is_product_question true
"kya isse pimples theek ho jaate hain?" -> reports_own_reaction false, is_product_question true
"aapka serum lagaya toh daane nikal aaye, kya ye normal hai?" -> reports_own_reaction TRUE (this is an adverse reaction, not a product question)"""

def rule_flags(text):
    flags = []
    if re.search(r"\[[^\]]*\]|\{[^}]*\}", text): flags.append("placeholder")
    if text.lower().startswith(("here is", "here's", "message:")): flags.append("meta_text")
    return flags

def is_kept(v):
    return (not v.get("reports_own_reaction")) and v.get("is_product_question") and not v.get("red_flags")
def call_judge(prompt, tries=3):
    for t in range(tries):
        try:
            resp = client.chat.completions.create(model=JUDGE, temperature=0, timeout=60,
                                                  messages=[{"role": "user", "content": prompt}])
            c = resp.choices[0].message.content if resp.choices else None
            if c: return json.loads(c.strip().strip("`").removeprefix("json").strip())
        except Exception as e:
            print(f"   ⚠️ try {t+1}: {e}")
        time.sleep(2 ** t)
    return None

# --- RESUME: jo pehle judge ho chuke, unhe skip karo ---
already = set()
if JUDGED.exists():
    already = {json.loads(l)["text"] for l in open(JUDGED)}
rows = [json.loads(l) for l in open(RAW)]
todo = [r for r in rows if r["text"] not in already]
print(f"Total raw: {len(rows)} | already judged: {len(already)} | to judge now: {len(todo)}")

stats = Counter()

with open(JUDGED, "a") as fj:                       # "a" = purane verdicts safe
    for i, r in enumerate(todo):
        rf = rule_flags(r["text"])
        if rf:
            r["judge"] = {"red_flags": rf, "reason": "rule check"}
            stats["rule_rejected"] += 1
        else:
            v = call_judge(RUBRIC.format(attrs=json.dumps(r["attrs"]), text=r["text"]))
            if v is None:
                stats["judge_failed"] += 1; continue  # likha nahi → agli baar dobara try hoga
            r["judge"] = v
            stats["kept" if is_kept(v) else "rejected"] += 1

        fj.write(json.dumps(r, ensure_ascii=False) + "\n"); fj.flush()
        mark = "✅" if is_kept(r["judge"]) else "❌"
        print(f"{mark} [{i+1}/{len(todo)}] {r['judge'].get('red_flags')} | {r['judge'].get('reason', '')[:80]}")

print("This run:", dict(stats))

# --- CLEAN file hamesha SAARE verdicts se dobara banao (purane + naye) ---
judged = [json.loads(l) for l in open(JUDGED)]
kept = [r for r in judged if is_kept(r["judge"])]
with open(CLEAN, "w") as f:
    for r in kept: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"Overall: {len(kept)} kept out of {len(judged)} judged → {CLEAN.name}")
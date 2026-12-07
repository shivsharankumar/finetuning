import os, json
from pathlib import Path
from collections import Counter
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
JUDGE = os.environ["JUDGE_MODEL"]
D = Path("project1/data/synthetic")

RUBRIC = """You check synthetic support tickets for an Indian skincare brand.
Every message was SENT TO the brand's support, so it is about the brand's product
even if the product is not named. Short, broken, incomplete messages are NORMAL
for real customers — never penalise brevity.

Intended attributes: {attrs}
Message:
<<<{text}>>>

Answer ONLY with JSON:
{{"is_adverse_reaction": true/false,  // customer reports a bad physical effect on body/skin/eyes/hair after using a product
  "coherent": true/false,             // product + body part make physical sense
  "red_flags": [ ...list any that apply... ],
  "reason": "one short line"}}

Red flags to check (include the exact name if present):
- "literary": poetic comparisons or jokes a real customer would not write (e.g. "permanent fountain")
- "too_polished": long message with perfect grammar and structure, like an essay
- "slash_artifact": alternatives with a slash, like "Bhai/Madam"
- "meta_text": text like "Here is the message" or quotes around the whole message
- "wrong_language": language clearly differs from the intended one

Examples:
"face jal gaya refund do" -> is_adverse_reaction true, red_flags []
"meri aankhon mein sujan ingredients batao" -> is_adverse_reaction true, red_flags []
"kya ye cream sensitive skin pe safe hai?" -> is_adverse_reaction false (a question, no reaction happened)"""

rows = [json.loads(l) for l in open(D / "adverse_raw.jsonl")]
kept, stats = [], Counter()

with open(D / "adverse_judged.jsonl", "w") as fj:
    for i, r in enumerate(rows):
        resp = client.chat.completions.create(
            model=JUDGE, temperature=0,
            messages=[{"role": "user", "content": RUBRIC.format(attrs=json.dumps(r["attrs"]), text=r["text"])}])
        raw = resp.choices[0].message.content.strip().strip("`").removeprefix("json").strip()
        try:
            v = json.loads(raw)
        except json.JSONDecodeError:
            stats["judge_parse_error"] += 1; continue

        r["judge"] = v
        fj.write(json.dumps(r, ensure_ascii=False) + "\n")

        ok = v["is_adverse_reaction"] and v["coherent"] and len(v["red_flags"]) == 0
        stats["kept" if ok else "rejected"] += 1
        if ok: kept.append(r)
        mark = "✅" if ok else "❌"
        print(f"{mark} [{i+1}] coherent={v['coherent']} red_flags={v['red_flags']} | {v['reason']}")
        print(f"     {r['text'][:90]}\n")

with open(D / "adverse_clean.jsonl", "w") as f:
    for r in kept: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(dict(stats))
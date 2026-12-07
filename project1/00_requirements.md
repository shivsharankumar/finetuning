# Project 1 — Requirements (GlowNest ticket triage)

## Problem
Agents 3,000 tickets/day haath se tag karte hain: slow hai, ~18% galat hain,
aur adverse-reaction (allergy) tickets "Complaint" mein kho jaate hain.
Sale week mein traffic 3x hoga, aur ek bhi allergy ticket miss hona = brand risk.

## Users & workflow
- Ticket Freshdesk mein aata hai → humara service 60 sec ke andar tag + priority lagata hai.
- Agent ko ticket khulte hi tag dikhta hai, galat ho toh badal deta hai
  (har badlav log hoga = future training data).
- Adverse Reaction → Slack alert to CX lead (Sneha) + queue ke top pe.
- Model unsure (confidence < threshold) → "Needs review" tag, human tag karega.

## Output spec
{"intent": "<one of list>", "confidence": 0.0-1.0, "model_version": "p1-v1"}
Intents (single label): Adverse Reaction, Order Status, Refund/Return, Cancellation,
Payment/COD, Product Query, Pre-sales/Shipping, Other
Precedence: Adverse Reaction > baaki sab (ticket mein reaction ka zikr = Adverse).
Priority = rule from intent (model nahi):
  Adverse → very_high | Cancellation → high | Refund/Return, Payment/COD → medium | baaki → low

## Success metrics
- Safety-critical: Adverse Reaction recall ≥ 98% on test set
  (precision ≥ 70% chalega: false alarm sasta, miss mehenga)
- Primary: intent accuracy ≥ 88% (human baseline 82% beat karna), har intent ka F1 ≥ 0.80
- Coverage: ≥ 85% tickets auto-tagged above threshold, baaki human queue
- Latency: tag within 60 sec of arrival; model p95 < 1 sec per ticket on CPU
- Cost: infra ≤ ₹25,000/month; build ≤ ₹2,00,000

## Constraints
- Privacy: customer text kisi external API pe nahi (OpenAI, OpenRouter bhi nahi).
  Sirf AWS Mumbai + local Mac.
- Hardware: AWS Mumbai, no GPU → chhota model, CPU inference. Training Mac M4 16 GB pe.
- Timeline: Phase 1 (adverse alert) sale se pehle; Phase 2 (full tagger) 4 weeks.

## Data available
- ~1 lakh Freshdesk tickets (WhatsApp + email).
- Problems: 23 inconsistent tags (agent-wise alag naam), ~30% untagged,
  exact duplicates, system auto-replies, label noise (~18% per audit).
- Language (estimate, verify karna hai): ~55% Hinglish, ~30% English, ~15% Devanagari.
- Adverse ~1% (~1,000 tickets, "Complaint" ke andar mixed) → manually nikaalna padega.
- PII: phone, address, order ID → mask before training.

## Out of scope
Auto-reply drafting, sentiment, multi-label, Freshdesk migration, alag Devanagari model.

## Risks & mitigation
- Adverse miss → keyword rules OR model (dono mein se koi bhi flag kare = alert);
  daily 50-ticket human audit during sale.
- Noisy labels → 1,500-ticket "gold" set manually relabel karna (test + eval ke liye).
- Devanagari weak → per-language accuracy report; weak ho toh human queue.
- Sale-time drift (naye offers/products) → weekly accuracy check from agent overrides.
- Agent trust → confidence dikhao, override 1 click mein.

## Baselines to beat
1. Human agents: 82% (QA audit, 500 tickets)
2. Keyword rules only
3. Base model zero-shot with good prompt (local)
4. (Sirf public/synthetic data pe) bada API model via OpenRouter, as quality ceiling
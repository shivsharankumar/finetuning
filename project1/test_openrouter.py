import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1",
                api_key=os.environ["OPENROUTER_API_KEY"])

resp = client.chat.completions.create(
    model=os.environ["TEACHER_MODEL"],
    messages=[{"role": "user", "content":
        "Ek Indian customer ka WhatsApp message likho (Hinglish mein) jisko face serum "
        "se rashes ho gaye hain. Sirf message likho, kuch aur nahi."}],
    temperature=0.9,
)
print(resp.choices[0].message.content)
print("Tokens used:", resp.usage.total_tokens)
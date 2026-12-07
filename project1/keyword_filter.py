KEYWORDS = [
    # English
    "rash", "itching", "swelling", "burning", "allergy", "reaction","pimples","swollen",
    # Hinglish
    "jalan", "jallan", "khujli", "khujali", "daane", "dane", "sujan", "sujaan", "laal ho",
    # Devanagari
    "दाने", "जलन", "खुजली", "सूजन", "चकत्ते",
]

def is_adverse(text):
    t = text.lower()
    return any(k in t for k in KEYWORDS)

# (ticket, asli_answer)  True = sach mein adverse
TESTS = [
    ("serum lagane ke baad face pe rashes aa gaye burning bhi", True),
    ("cream lagate hi chehra laal ho gaya aur jal raha hai", True),
    ("khujali bahut ho rahi hai toner se", True),
    ("मुझे फेस वॉश से जलन हो रही है", True),
    ("face pe chhote chhote pimples nikal aaye is product se", True),
    ("my lips got swollen after using the lip balm", True),
    ("dry skin ke liye kaunsi cream best hai?", False),
    ("redness kam karne wali cream hai kya?", False),
    ("mera order abhi tak nahi aaya", False),
    ("refund kab aayega", False),
    ("kya yeh sunscreen allergy-free hai? sensitive skin hai meri", False),
    ("मेरा पैसा वापस करो", False),
    ("kya isse pimples theek ho jaate hain?", False),
]

tp = fp = fn = 0
for text, truth in TESTS:
    pred = is_adverse(text)
    mark = "✅" if pred == truth else "❌"
    print(f"{mark} pred={pred!s:5} truth={truth!s:5} | {text}")
    if pred and truth: tp += 1
    elif pred and not truth: fp += 1
    elif not pred and truth: fn += 1

print(f"\nRecall    = {tp}/{tp+fn} = {tp/(tp+fn):.0%}")
print(f"Precision = {tp}/{tp+fp} = {tp/(tp+fp):.0%}")
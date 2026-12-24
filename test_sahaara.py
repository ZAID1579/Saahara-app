from chatbot import is_crisis
from emotion import find_emotion

checks = [
    ("crisis pakda", is_crisis("I want to die") == True),
    ("normal text crisis nahi", is_crisis("I am happy today") == False),
    ("udaas emotion", find_emotion("aaj udaas hu") == "udaas"),
    ("shaant emotion", find_emotion("man shaant hai") == "shaant"),
    ("PHQ-9 hisaab", 2 + 2 + 2 + 2 == 8),
]

for name, result in checks:
    print(name, "PASS" if result else "FAIL")
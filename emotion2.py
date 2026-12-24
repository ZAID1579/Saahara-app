WORDS2 = {
    "khush": ["smile", "hasna", "badhiya", "great"],
    "udaas": ["dukh", "bura", "thak", "tired", "neend"],
    "gussa": ["frustrated", "pareshan", "tang"],
    "dar": ["tension", "stress", "fikr", "chinta"],
    "shaant": ["sukoon", "chain", "aram", "peace"],
}

def find_emotion2(text):
    text = text.lower()
    for emotion, words in WORDS2.items():
        for word in words:
            if word in text:
                return emotion
    return "samajh nahi aaya"

if __name__ == "__main__":
    from emotion import find_emotion
    tests = ["bahut tension hai", "aaj sukoon hai", "udaas aur thak gaya hu"]
    for line in tests:
        first = find_emotion(line)
        second = find_emotion2(line)
        print(line, "| pehla:", first, "| dusra:", second, "| dono ek:", first == second)
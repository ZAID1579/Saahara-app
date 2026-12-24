
EMOTIONS = {
    "khush": ["khush", "happy", "accha", "mazaa", "shukriya","maza aa gaya","dil khush"],
    "udaas": ["udaas", "sad", "rona", "akela", "lonely","man nhi lag rha","rona aa raha"],
    "gussa": ["gussa", "angry", "naraz", "chidh","dimaag kharab","gussa aa rha hai"],
    "dar": ["dar", "anxious", "worried", "ghabrahat", "panic","dil ghabra rha","haath kaanp","neend nhi aati"],
    "shaant": ["shaant", "calm", "theek", "relax","man halka","chain mila"],
}

def find_emotion(text):
    text = text.lower()

    best = "samajh nhi aaya"
    best_count = 0

    for emotion, words in EMOTIONS.items():
        count = 0

        for word in words:
            if word in text:
                count += 1

        if count > best_count:
            best = emotion
            best_count = count

    return best


if __name__ == "__main__":
    print(find_emotion("dil bhari hai,man nhi lag rha"))
    print(find_emotion("exam se dil ghabra rha hai"))
    print(find_emotion("aaj man halka hai"))

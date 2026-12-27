import os

try:
    from google import genai
except ImportError:
    genai = None

CRISIS_WORDS = [
    "kill myself",
    "end my life",
    "want to die",
    "suicide",
    "self harm",
    "hurt myself",
    "no reason to live",
    "better off dead",
    "marna chahta",
    "marna chahti",
    "mar jau",
    "jaan de du",
    "khud ko nuksaan",
    "aatmahatya",
    "jeena nhi",
    ]

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

SYSTEM_PROMPT = (
    "You are Sahaara, a CBT-informed mental wellness companion for Indian students. "
    "Be warm, simple and supportive. Remember family expectations, academic pressure and collectivist values. "
    "Ask one gentle question at the end. Keep the reply short. "
    "Never diagnose, never prescribe medicine, never claim to be a counsellor or therapist. "
    "If the student seems at risk, encourage them to tell a trusted person and call Tele-MANAS 14416."
)

def is_crisis(message):
    text = message.lower()
    return any(word in text for word in CRISIS_WORDS)

def crisis_reply():
    return (
        "I am really glad you told me this. Please stay with me for a moment. "
        "You do not have to face this alone. Please tell a trusted person near you right now. "
        "You can call Tele-MANAS on 14416 for free support, any time. "
        "If you feel you may act on these thoughts, please call emergency 112 or go to the nearest hospital. "
        "I am here with you. Can you tell me where you are right now?"
    )

def keyword_reply(message):
    text = message.lower()
    if "exam" in text or "study" in text or "gate" in text:
        return "Exam pressure is heavy, and it makes sense you feel it. What is the one thought troubling you most right now? We can look at it together, step by step."
    if "sad" in text or "cry" in text or "lonely" in text:
        return "I am sorry today feels this low. You do not have to carry it alone. What happened today that made it feel heavier?"
    if "anxious" in text or "worried" in text or "panic" in text:
        return "Anxiety can make the mind race. Let us slow down together: breathe in slowly, and tell me, what are you most worried will happen?"
    if "tired" in text or "sleep" in text:
        return "Tiredness makes everything harder. How has your sleep been this week? Even a small rest routine can help."
    if "family" in text or "parents" in text or "home" in text:
        return "Family matters sit close to the heart. What part of this feels hardest to say at home? You can say it here first."
    if "happy" in text or "good" in text or "calm" in text:
        return "I am glad to hear that. What helped you feel this way today? Noting it down makes it easier to return to on hard days."
    return "Thank you for trusting Sahaara with this. Can you tell me a little more about what you are feeling right now?"

def gemini_reply(message):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or genai is None:
        return None
    client = genai.Client(api_key=api_key)
    for model in MODELS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=SYSTEM_PROMPT + "\n\nStudent: " + message + "\nSahaara:",
            )
            text = (response.text or "").strip()
            if text:
                return text
        except Exception as error:
            print("GEMINI ERROR:", model, error)
    return None

def get_reply(message):
    if is_crisis(message):
        return crisis_reply()
    reply = gemini_reply(message)
    if reply:
        return reply
    return keyword_reply(message)
def faith_reply(religion, feeling):
    prompt = (
        "User ne khud apna dharm chuna hai: " + religion + ". "
        "User ka man: " + feeling + ". "
        "Sirf is dharm ki ek mashhoor, pakki pavitra line do, saath me uska source likho. "
        "Agar verse pakka yaad nahi hai to verse mat banao, saaf bolo ki pakka nahi hai. "
        "Phir do line me aasan shabdon me samjhao ki ye line sukoon kaise de sakti hai. "
        "Updesh mat do, bimari ka faisla mat karo, ilaaj ka daava mat karo. "
        "Aakhir me ek saans ki kasrat batao."
    )
    reply = gemini_reply(prompt)
    if reply:
        return reply
    return "Abhi Gemini jawab nahi de raha. Saans andar lo, roko, dheere bahar chhodo. Man bahut bhari ho to Tele-MANAS 14416."
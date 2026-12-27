from flask import Flask, render_template, request, session, redirect

from database import (
    init_db,
    save_checkin,
    get_checkins,
    save_message,
    get_messages,
    save_journal,
    get_journal,
    clear_messages,
    save_sleep,
    get_sleep,
    create_user,
    check_user,
)

from chatbot import get_reply, faith_reply
from emotion import find_emotion

app = Flask(__name__)
app.secret_key = "sahaara-secret"
init_db()


@app.route("/learn")
def learn():
    return render_template("learn.html")


@app.route("/")
def home():
    return redirect("/choose-language")


@app.route("/exercises")
def exercises():
    return render_template("exercises.html")


@app.route("/family")
def family():
    return render_template("family.html", signal="")


@app.route("/family/<choice>")
def family_choice(choice):
    if session.get("lang") == "en":
        signal = "Signal saved: I am okay today." if choice == "ok" else "Signal saved: I want to talk."
    else:
        signal = "Ishara save ho gaya: Aaj theek hu." if choice == "ok" else "Ishara save ho gaya: Baat karni hai."
    return render_template("family.html", signal=signal)


@app.route("/choose-language")
def choose_language():
    return render_template("choose_language.html")


@app.route("/language/<lang>")
def language(lang):
    session["lang"] = lang
    return redirect("/login")


@app.route("/welcome")
def welcome():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    if request.method == "POST":
        name = request.form.get("name", "")
        mood = request.form.get("mood", "")
        save_checkin(name, mood, session.get("user_id", 0))
        return render_template("checkin.html", name=name, mood=mood)
    return render_template("checkin.html")


@app.route("/history")
def history():
    rows = get_checkins(session.get("user_id", 0))
    return render_template("history.html", rows=rows)


@app.route("/chat", methods=["GET", "POST"])
def chat():
    if request.method == "POST":
        message = request.form.get("message", "")
        save_message("you", message, session.get("user_id", 0))
        reply = get_reply(message)
        save_message("sahaara", reply, session.get("user_id", 0))
    rows = get_messages(session.get("user_id", 0))
    return render_template("chat.html", rows=rows)


@app.route("/cbt", methods=["GET", "POST"])
def cbt():
    balanced = ""
    if request.method == "POST":
        balanced = request.form.get("balanced", "")
    return render_template("cbt.html", balanced=balanced)


@app.route("/grounding")
def grounding():
    return render_template("grounding.html")


@app.route("/journal", methods=["GET", "POST"])
def journal():
    label = ""
    if request.method == "POST":
        entry = request.form.get("entry", "")
        if entry:
            save_journal(entry, find_emotion(entry), session.get("user_id", 0))
            label = find_emotion(entry)
    rows = get_journal(session.get("user_id", 0))
    return render_template("journal.html", rows=rows, label=label)


@app.route("/dashboard")
def dashboard():
    counts = {}
    for row in get_checkins(session.get("user_id", 0)):
        mood = row[2]
        counts[mood] = counts.get(mood, 0) + 1
    return render_template("dashboard.html", counts=counts)


@app.route("/plan")
def plan():
    rows = get_checkins(session.get("user_id", 0))
    mood = rows[0][2] if rows else "Calm"
    if session.get("lang") == "en":
        plans = {
            "Sad": ("Keep today light.", ["Walk outside for 10 minutes", "Message one friend", "Do breathing on the Grounding page"]),
            "Anxious": ("Slow your mind down.", ["Breathing exercise 2 times", "Write only one task for tomorrow", "Keep phone away for 30 minutes"]),
            "Calm": ("It is a good day, protect it.", ["Write one good thing in diary", "Revise studies a little", "Sleep early"]),
            "Happy": ("Share your happiness.", ["Thank someone close", "Write the reason in diary", "Make tomorrow's plan"]),
        }
    else:
        plans = {
            "Sad": ("Aaj halka din rakho.", ["10 minute bahar chalo", "Ek dost ko message karo", "Grounding page par saans ki kasrat karo"]),
            "Anxious": ("Man ko dheere karo.", ["Saans ki kasrat 2 baar", "Kal ka sirf ek kaam likho", "Phone 30 minute door rakho"]),
            "Calm": ("Achha din hai, ise sambhalo.", ["Diary me aaj ki achhi baat likho", "Thoda padhai ka revision karo", "Jaldi so jao"]),
            "Happy": ("Khushi baanto.", ["Kisi apne ko shukriya bolo", "Diary me wajah likho", "Kal ka plan banao"]),
        }
    message, steps = plans.get(mood, plans["Calm"])
    return render_template("plan.html", message=message, steps=steps)


PHQ9 = ["Kaam me man nahi lagta", "Udaas ya nirash lagta hai", "Neend kharab hai", "Thakan rehti hai", "Bhookh kam ya zyada hai", "Khud ko bura samajhte ho", "Dhyaan nahi lagta", "Bahut dheere ya bahut bechain rehte ho", "Khud ko nuksan ke khayal aate hain"]
GAD7 = ["Ghabrahat rehti hai", "Chinta rukti nahi", "Har baat ki fikr hoti hai", "Aaram nahi milta", "Bechaini rehti hai", "Chidh jaldi hoti hai", "Kuch bura hone ka dar lagta hai"]
WHO5 = ["Man khush raha", "Shaant raha", "Taakat mehsoos hui", "Subah taaza utha", "Roz ke kaam me man laga"]
PHQ9_EN = ["Little interest in work", "Feeling sad or hopeless", "Trouble sleeping", "Feeling tired", "Poor or too much appetite", "Feeling bad about yourself", "Trouble concentrating", "Moving very slowly or feeling restless", "Thoughts of harming yourself"]
GAD7_EN = ["Feeling nervous", "Cannot stop worrying", "Worrying about many things", "Trouble relaxing", "Feeling restless", "Getting irritated easily", "Fear something bad will happen"]
WHO5_EN = ["Felt cheerful", "Felt calm", "Felt energetic", "Woke up fresh", "Felt interested in daily work"]


@app.route("/screening", methods=["GET", "POST"])
def screening():
    score = None
    band = ""
    gad_score = 0
    who_score = 0
    if request.method == "POST":
        score = 0
        for i in range(1, 10):
            score = score + int(request.form.get("q" + str(i), "0"))
        for i in range(1, 8):
            gad_score = gad_score + int(request.form.get("g" + str(i), "0"))
        for i in range(1, 6):
            who_score = who_score + int(request.form.get("w" + str(i), "0"))
        if session.get("lang") == "en":
            if score < 5:
                band = "very mild"
            elif score < 10:
                band = "mild"
            elif score < 15:
                band = "moderate"
            elif score < 20:
                band = "high"
            else:
                band = "very high, please talk to an elder or counsellor"
        else:
            if score < 5:
                band = "bahut halka"
            elif score < 10:
                band = "halka"
            elif score < 15:
                band = "beech ka"
            elif score < 20:
                band = "zyada"
            else:
                band = "bahut zyada, kisi bade ya counsellor se baat karo"
    if session.get("lang") == "en":
        return render_template("screening.html", questions=PHQ9_EN, gad=GAD7_EN, who=WHO5_EN, score=score, band=band, gad_score=gad_score, who_score=who_score)
    return render_template("screening.html", questions=PHQ9, gad=GAD7, who=WHO5, score=score, band=band, gad_score=gad_score, who_score=who_score)


@app.route("/report")
def report():
    journal_rows = get_journal(session.get("user_id", 0))
    counts = {}
    for row in journal_rows:
        emotion = row[3] if len(row) > 3 and row[3] else "samajh nahi aaya"
        counts[emotion] = counts.get(emotion, 0) + 1
    top_emotion = max(counts, key=counts.get) if counts else "abhi diary khaali hai"
    return render_template("report.html", top_emotion=top_emotion, total_journal=len(journal_rows), total_checkin=len(get_checkins(session.get("user_id", 0))))


@app.route("/culture")
def culture():
    return render_template("culture.html")


@app.route("/faith", methods=["GET", "POST"])
def faith():
    reply = ""
    if request.method == "POST":
        religion = request.form.get("religion", "")
        feeling = request.form.get("feeling", "")
        reply = faith_reply(religion, feeling)
    return render_template("faith.html", reply=reply)


@app.route("/safety")
def safety():
    return render_template("safety.html")


@app.route("/clear-chat")
def clear_chat():
    clear_messages(session.get("user_id", 0))
    return redirect("/chat")


@app.route("/sleep", methods=["GET", "POST"])
def sleep():
    if request.method == "POST":
        save_sleep(request.form.get("hours", "0"), session.get("user_id", 0))
    return render_template("sleep.html", rows=get_sleep(session.get("user_id", 0)))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if request.form.get("action") == "register":
            if create_user(username, password):
                session["user_id"] = check_user(username, password)
                session["username"] = username
                return redirect("/welcome")
            return render_template("login.html", message="Ye naam pehle se hai / Name already taken")
        user_id = check_user(username, password)
        if user_id:
            session["user_id"] = user_id
            session["username"] = username
            return redirect("/welcome")
        return render_template("login.html", message="Naam ya password galat / Wrong name or password")
    return render_template("login.html", message="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
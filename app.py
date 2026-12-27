from flask import Flask, render_template, request, session, redirect, jsonify
from datetime import date, timedelta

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
    save_screening,
    latest_screening,
    get_screening_results,
    set_stats_opt_in,
    get_stats_opt_in,
    group_average_phq9,
)

from chatbot import get_reply, faith_reply
from emotion import find_emotion

app = Flask(__name__)
app.secret_key = "sahaara-secret"
init_db()

OPEN_PAGES = {"home", "choose_language", "language", "login", "static"}


@app.before_request
def login_guard():
    if request.endpoint is None or request.endpoint in OPEN_PAGES:
        return None
    if not session.get("user_id"):
        if not session.get("lang"):
            return redirect("/choose-language")
        return redirect("/login")
    return None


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
        item9 = int(request.form.get("q9", "0"))
        save_screening(session.get("user_id", 0), score, gad_score, who_score, item9)
        return redirect("/support")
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



@app.route("/voice")
def voice():
    return render_template("voice.html")


@app.route("/voice-reply", methods=["POST"])
def voice_reply():
    message = request.form.get("message", "").strip()
    if not message:
        return jsonify(reply="Kuch bolo ya likho. / Please say or type something.")
    user_id = session.get("user_id", 0)
    save_message("you", message, user_id)
    reply = get_reply(message)
    save_message("sahaara", reply, user_id)
    return jsonify(reply=reply)


@app.route("/support")
def support():
    row = latest_screening(session.get("user_id", 0))
    if row is None:
        return redirect("/screening")
    score = row[2]
    if score < 5:
        band = "bahut halka / very mild"
        steps = ["Roz check-in aur diary ek line", "Tay samay par sona", "Roz ek khushi wali activity", "2 hafte baad phir jaanch"]
    elif score < 10:
        band = "halka / mild"
        steps = ["Hafte me 3 thought record", "Roz chhoti khushi + kaam wali activity", "Neend ka tay samay, subah dhoop", "Bharose wale insaan se baat", "2 hafte baad phir jaanch"]
    elif score < 15:
        band = "beech ka / moderate"
        steps = ["Bharose wale insaan ko batao, college counsellor se milne ka socho", "Roz thought record", "Roz do chhoti tay activity", "Neend routine", "Score kam na ho to counsellor/doctor se milo"]
    else:
        band = "zyada / high"
        steps = ["Aaj hi bharose wale insaan aur counsellor/doctor se baat, Tele-MANAS 14416", "Din chhota rakho: ek thought record, 10 minute activity, diary ek line", "Tay neend, samay par khana", "Roz ek insaan ke sampark me raho"]
    urgent = score >= 15 or row[5] > 0
    return render_template("support.html", phq9=row[2], gad7=row[3], who5=row[4], band=band, steps=steps, urgent=urgent, created_at=row[6])


@app.route("/graphs", methods=["GET", "POST"])
def graphs():
    user_id = session.get("user_id", 0)
    if request.method == "POST":
        set_stats_opt_in(user_id, 1 if request.form.get("opt_in") else 0)
        return redirect("/graphs")
    mood_value = {"Sad": 1, "Anxious": 2, "Calm": 3, "Happy": 4}
    mood_rows = [{"label": r[3][:10], "mood": r[2], "width": mood_value.get(r[2], 2) * 25} for r in reversed(get_checkins(user_id)[:14])]
    screening_rows = [{"label": r[6][:10], "phq9": r[2], "gad7": r[3], "who5": r[4], "phq_width": round(r[2] * 100 / 27)} for r in get_screening_results(user_id)]
    counts = {}
    for r in get_journal(user_id):
        emotion = r[3] if len(r) > 3 and r[3] else "samajh nahi aaya"
        counts[emotion] = counts.get(emotion, 0) + 1
    biggest = max(counts.values()) if counts else 1
    emotion_rows = [{"emotion": k, "count": v, "width": round(v * 100 / biggest)} for k, v in counts.items()]
    average, group_count = group_average_phq9()
    if not get_stats_opt_in(user_id) or group_count < 3 or average is None:
        average = None
    return render_template("graphs.html", mood_rows=mood_rows, screening_rows=screening_rows, emotion_rows=emotion_rows, opt_in=get_stats_opt_in(user_id), group_average=round(average, 1) if average is not None else None, group_count=group_count)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
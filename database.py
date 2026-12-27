import sqlite3
from datetime import datetime

def get_connection():
    connection = sqlite3.connect("sahaara.db")
    connection.row_factory = sqlite3.Row
    return connection

def _add_column(connection, table, column, kind):
    try:
        connection.execute("ALTER TABLE " + table + " ADD COLUMN " + column + " " + kind)
    except sqlite3.OperationalError:
        pass

def init_db():
    connection = get_connection()
    connection.execute("CREATE TABLE IF NOT EXISTS checkins (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, mood TEXT, created_at TEXT, user_id INTEGER DEFAULT 0)")
    connection.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, sender TEXT, text TEXT, created_at TEXT, user_id INTEGER DEFAULT 0)")
    connection.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, emotion TEXT, user_id INTEGER DEFAULT 0)")
    connection.execute("CREATE TABLE IF NOT EXISTS sleep_log (id INTEGER PRIMARY KEY AUTOINCREMENT, hours REAL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, user_id INTEGER DEFAULT 0)")
    connection.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, stats_opt_in INTEGER DEFAULT 0)")
    connection.execute("CREATE TABLE IF NOT EXISTS screening_results (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER DEFAULT 0, phq9 INTEGER, gad7 INTEGER, who5 INTEGER, item9 INTEGER DEFAULT 0, created_at TEXT)")
    for table in ["checkins","messages","journal_entries","sleep_log"]:
        _add_column(connection, table, "user_id", "INTEGER DEFAULT 0")
    _add_column(connection, "journal_entries", "emotion", "TEXT")
    _add_column(connection, "users", "stats_opt_in", "INTEGER DEFAULT 0")
    connection.commit(); connection.close()

def save_checkin(name, mood, user_id=0):
    c=get_connection(); c.execute("INSERT INTO checkins (name,mood,created_at,user_id) VALUES (?,?,?,?)",(name,mood,datetime.now().strftime("%Y-%m-%d %H:%M"),user_id)); c.commit(); c.close()
def get_checkins(user_id=None):
    c=get_connection(); rows=c.execute("SELECT * FROM checkins WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall() if user_id is not None else c.execute("SELECT * FROM checkins ORDER BY id DESC").fetchall(); c.close(); return rows
def save_message(sender, text, user_id=0):
    c=get_connection(); c.execute("INSERT INTO messages (sender,text,created_at,user_id) VALUES (?,?,?,?)",(sender,text,datetime.now().strftime("%Y-%m-%d %H:%M"),user_id)); c.commit(); c.close()
def get_messages(user_id=None):
    c=get_connection(); rows=c.execute("SELECT * FROM messages WHERE user_id=? ORDER BY id ASC",(user_id,)).fetchall() if user_id is not None else c.execute("SELECT * FROM messages ORDER BY id ASC").fetchall(); c.close(); return rows
def save_journal(text, emotion="", user_id=0):
    c=get_connection(); c.execute("INSERT INTO journal_entries (text,emotion,user_id) VALUES (?,?,?)",(text,emotion,user_id)); c.commit(); c.close()
def get_journal(user_id=None):
    c=get_connection(); rows=c.execute("SELECT * FROM journal_entries WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall() if user_id is not None else c.execute("SELECT * FROM journal_entries ORDER BY id DESC").fetchall(); c.close(); return rows
def clear_messages(user_id=None):
    c=get_connection(); c.execute("DELETE FROM messages WHERE user_id=?",(user_id,)) if user_id is not None else c.execute("DELETE FROM messages"); c.commit(); c.close()
def save_sleep(hours, user_id=0):
    c=get_connection(); c.execute("INSERT INTO sleep_log (hours,user_id) VALUES (?,?)",(hours,user_id)); c.commit(); c.close()
def get_sleep(user_id=None):
    c=get_connection(); rows=c.execute("SELECT * FROM sleep_log WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall() if user_id is not None else c.execute("SELECT * FROM sleep_log ORDER BY id DESC").fetchall(); c.close(); return rows
def create_user(username, password):
    c=get_connection()
    try:
        c.execute("INSERT INTO users (username,password) VALUES (?,?)",(username,password)); c.commit(); result=True
    except sqlite3.IntegrityError:
        result=False
    c.close(); return result
def check_user(username, password):
    c=get_connection(); row=c.execute("SELECT id FROM users WHERE username=? AND password=?",(username,password)).fetchone(); c.close(); return row[0] if row else None
def save_screening(user_id, phq9, gad7, who5, item9):
    c=get_connection(); c.execute("INSERT INTO screening_results (user_id,phq9,gad7,who5,item9,created_at) VALUES (?,?,?,?,?,?)",(user_id,phq9,gad7,who5,item9,datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close()
def get_screening_results(user_id):
    c=get_connection(); rows=c.execute("SELECT * FROM screening_results WHERE user_id=? ORDER BY id ASC",(user_id,)).fetchall(); c.close(); return rows
def latest_screening(user_id):
    c=get_connection(); row=c.execute("SELECT * FROM screening_results WHERE user_id=? ORDER BY id DESC LIMIT 1",(user_id,)).fetchone(); c.close(); return row
def set_stats_opt_in(user_id, value):
    c=get_connection(); c.execute("UPDATE users SET stats_opt_in=? WHERE id=?",(value,user_id)); c.commit(); c.close()
def get_stats_opt_in(user_id):
    c=get_connection(); row=c.execute("SELECT stats_opt_in FROM users WHERE id=?",(user_id,)).fetchone(); c.close(); return row[0] if row and row[0] else 0
def group_average_phq9():
    c=get_connection(); row=c.execute("SELECT AVG(s.phq9), COUNT(DISTINCT s.user_id) FROM screening_results s JOIN users u ON u.id=s.user_id WHERE u.stats_opt_in=1").fetchone(); c.close(); return row[0], row[1]

if __name__ == "__main__":
    init_db(); print("Database ready: sahaara.db")
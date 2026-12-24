import sqlite3
from datetime import datetime


def get_connection():
    connection = sqlite3.connect("sahaara.db")
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mood TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
    
    connection.commit()
    connection.close()


def save_checkin(name, mood):
    connection = get_connection()

    connection.execute(
        "INSERT INTO checkins (name, mood, created_at) VALUES (?, ?, ?)",
        (name, mood, datetime.now().strftime("%Y-%m-%d %H:%M"))
    )

    connection.commit()
    connection.close()


def get_checkins():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM checkins ORDER BY id DESC"
    ).fetchall()

    connection.close()
    return rows
def save_message(sender,text):
    connection = get_connection()

    connection.execute(
        "INSERT INTO messages (sender, text, created_at) VALUES (?, ?, ?)",
        (sender, text, datetime.now().strftime("%Y-%m-%d %H:%M"))
    )

    connection.commit()
    connection.close()

def get_messages():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM messages ORDER BY id ASC"
    ).fetchall()

    connection.close()
    return rows
def save_journal(text, emotion=""):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    try:
        cursor.execute("ALTER TABLE journal_entries ADD COLUMN emotion TEXT")
    except sqlite3.OperationalError:
        pass
    cursor.execute("INSERT INTO journal_entries (text, emotion) VALUES (?, ?)", (text, emotion))
    connection.commit()
    connection.close()
def get_journal():
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cursor.execute("SELECT * FROM journal_entries ORDER BY id DESC")
    rows = cursor.fetchall()
    connection.close()
    return rows
def clear_messages():
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("DELETE FROM messages")
    connection.commit()
    connection.close()
def save_sleep(hours):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS sleep_log (id INTEGER PRIMARY KEY AUTOINCREMENT, hours REAL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cursor.execute("INSERT INTO sleep_log (hours) VALUES (?)", (hours,))
    connection.commit()
    connection.close()

def get_sleep():
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS sleep_log (id INTEGER PRIMARY KEY AUTOINCREMENT, hours REAL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cursor.execute("SELECT * FROM sleep_log ORDER BY id DESC")
    rows = cursor.fetchall()
    connection.close()
    return rows
def create_user(username, password):
    connection = sqlite3.connect("sahaara.db")
    connection.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)")
    try:
        connection.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        connection.commit()
        result = True
    except sqlite3.IntegrityError:
        result = False
    connection.close()
    return result

def check_user(username, password):
    connection = sqlite3.connect("sahaara.db")
    connection.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)")
    row = connection.execute("SELECT id FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
    connection.close()
    return row[0] if row else None
if __name__ == "__main__":
    init_db()
    print("Database ready: sahaara.db")
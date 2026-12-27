import sqlite3
from datetime import datetime


def get_connection():
    connection = sqlite3.connect("sahaara.db")
    connection.row_factory = sqlite3.Row
    return connection


def add_user_column(table):
    connection = sqlite3.connect("sahaara.db")
    try:
        connection.execute("ALTER TABLE " + table + " ADD COLUMN user_id INTEGER DEFAULT 0")
        connection.commit()
    except sqlite3.OperationalError:
        pass
    connection.close()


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


def save_checkin(name, mood, user_id=0):
    add_user_column("checkins")
    connection = get_connection()
    connection.execute(
        "INSERT INTO checkins (name, mood, created_at, user_id) VALUES (?, ?, ?, ?)",
        (name, mood, datetime.now().strftime("%Y-%m-%d %H:%M"), user_id)
    )
    connection.commit()
    connection.close()


def get_checkins(user_id=0):
    add_user_column("checkins")
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM checkins WHERE user_id = ? ORDER BY id DESC", (user_id,)
    ).fetchall()
    connection.close()
    return rows


def save_message(sender, text, user_id=0):
    add_user_column("messages")
    connection = get_connection()
    connection.execute(
        "INSERT INTO messages (sender, text, created_at, user_id) VALUES (?, ?, ?, ?)",
        (sender, text, datetime.now().strftime("%Y-%m-%d %H:%M"), user_id)
    )
    connection.commit()
    connection.close()


def get_messages(user_id=0):
    add_user_column("messages")
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM messages WHERE user_id = ? ORDER BY id ASC", (user_id,)
    ).fetchall()
    connection.close()
    return rows


def save_journal(text, emotion="", user_id=0):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    try:
        cursor.execute("ALTER TABLE journal_entries ADD COLUMN emotion TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute("ALTER TABLE journal_entries ADD COLUMN user_id INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    cursor.execute("INSERT INTO journal_entries (text, emotion, user_id) VALUES (?, ?, ?)", (text, emotion, user_id))
    connection.commit()
    connection.close()


def get_journal(user_id=0):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    try:
        cursor.execute("ALTER TABLE journal_entries ADD COLUMN user_id INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    cursor.execute("SELECT * FROM journal_entries WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    connection.close()
    return rows


def clear_messages(user_id=0):
    add_user_column("messages")
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
    connection.commit()
    connection.close()


def save_sleep(hours, user_id=0):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS sleep_log (id INTEGER PRIMARY KEY AUTOINCREMENT, hours REAL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    try:
        cursor.execute("ALTER TABLE sleep_log ADD COLUMN user_id INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    cursor.execute("INSERT INTO sleep_log (hours, user_id) VALUES (?, ?)", (hours, user_id))
    connection.commit()
    connection.close()


def get_sleep(user_id=0):
    connection = sqlite3.connect("sahaara.db")
    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS sleep_log (id INTEGER PRIMARY KEY AUTOINCREMENT, hours REAL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    try:
        cursor.execute("ALTER TABLE sleep_log ADD COLUMN user_id INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    cursor.execute("SELECT * FROM sleep_log WHERE user_id = ? ORDER BY id DESC", (user_id,))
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
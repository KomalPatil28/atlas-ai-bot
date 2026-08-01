import sqlite3

conn = sqlite3.connect("atlas.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS users (
        telegram_id INTEGER PRIMARY KEY,
        interest TEXT,
        company TEXT,
        briefing_time TEXT
    )
    """
)

conn.commit()

def save_interest(user_id, interest):
    cursor.execute(
        "INSERT OR REPLACE INTO users (telegram_id, interest) VALUES (?, ?)",
        (user_id, interest),
    )
    conn.commit()

def save_company(user_id, company):
    cursor.execute(
        "UPDATE users SET company=? WHERE telegram_id=?",
        (company, user_id),
    )
    conn.commit()

def save_time(user_id, briefing_time):
    cursor.execute(
        "UPDATE users SET briefing_time=? WHERE telegram_id=?",
        (briefing_time, user_id),
    )
    conn.commit()

def get_user(user_id):
    cursor.execute(
        "SELECT interest, company, briefing_time FROM users WHERE telegram_id=?",
        (user_id,),
    )
    return cursor.fetchone()
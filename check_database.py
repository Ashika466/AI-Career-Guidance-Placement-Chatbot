
import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent / "chat_history.db"

with sqlite3.connect(DATABASE_FILE) as connection:
    cursor = connection.execute("""
        SELECT session_id, user_message, bot_reply,
               timestamp, response_time_seconds
        FROM chat_logs
        ORDER BY id DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()

    if rows:
        for row in rows:
            print("\nSession ID:", row[0])
            print("User message:", row[1])
            print("Bot reply:", row[2])
            print("Timestamp:", row[3])
            print("Response time:", row[4], "seconds")
    else:
        print("No chat logs found.")


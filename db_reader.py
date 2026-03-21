import pyodbc

def get_db_name():
    with open("config.txt", "r") as f:
        return f.read().strip()

def get_connection():
    db_name = get_db_name()
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER=localhost;"
        f"DATABASE={db_name};"
        f"Trusted_Connection=yes;"
    )
    return conn

def get_pending_messages():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, phone_number, message_text, attachment_path 
        FROM OutgoingMessages 
        WHERE sent_flag = 0
    """)
    messages = cursor.fetchall()
    conn.close()
    return messages

def mark_as_sent(message_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE OutgoingMessages SET sent_flag = 1 WHERE id = ?", message_id)
    conn.commit()
    conn.close()
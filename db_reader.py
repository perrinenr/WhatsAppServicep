import pyodbc

def get_available_sql_driver():
    installed = pyodbc.drivers()

    possible = [
        "SQL Server Native Client 10.0",
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 13.1 for SQL Server",
        "ODBC Driver 13 for SQL Server",
        "ODBC Driver 11 for SQL Server",
        "SQL Server Native Client 11.0",
    ]

    for driver in possible:
        if driver in installed:
            return driver

    raise Exception(
        "No SQL Server ODBC driver found. Please install a SQL Server driver."
    )

def get_config():
    config = {}

    with open("config.txt", "r") as f:
        for line in f:
            line = line.strip()

            if not line or "=" not in line:
                continue

            key, value = line.split("=", 1)
            config[key.strip().upper()] = value.strip()

    return config

def get_db_name():
    config = get_config()
    return config.get("DATABASE")

def get_server_name():
    config = get_config()
    return config.get("SERVER")

def get_connection():
    driver_name = get_available_sql_driver()
    server_name = get_server_name()
    db_name = get_db_name()

    conn = pyodbc.connect(
        f"DRIVER={{{driver_name}}};"
        f"SERVER={server_name};"
        f"DATABASE={db_name};"
        f"UID=whatsapp;"
        f"PWD=sender123;"
        f"Encrypt=yes;"
        f"TrustServerCertificate=yes;"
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
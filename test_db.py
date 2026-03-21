from db_reader import get_pending_messages

messages = get_pending_messages()
print(f"Messages trouvés : {len(messages)}")

for msg in messages:
    print(f"ID: {msg[0]} | Tel: {msg[1]} | Message: {msg[2]} | Fichier: {msg[3]}")
from db_reader import get_pending_messages, mark_as_sent
from whatsapp_sender import init_browser, open_chat, send_text, send_file, close_browser

messages = get_pending_messages()
print(f"Messages trouvés : {len(messages)}")

init_browser()

for msg in messages:
    msg_id = msg[0]
    phone = msg[1]
    message_text = msg[2]
    attachment = msg[3]

    print(f"\nEnvoi à {phone}...")

    try:
        open_chat(phone)

        if message_text and str(message_text).strip():
            send_text(message_text)

        if attachment and str(attachment).strip():
            send_file(attachment)

        mark_as_sent(msg_id)
        print(f"Envoyé à + {phone}")

    except Exception as e:
        print(f"Echec pour +{phone} : {e}")

print("\nTerminé !")
close_browser()
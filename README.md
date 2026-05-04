# WhatsApp Web Automation with Selenium

This project is a local Python automation tool that sends WhatsApp messages through **WhatsApp Web** using **Selenium**.

The system reads outgoing messages from a database, opens WhatsApp Web automatically, sends the messages to the correct phone numbers, and then updates the message status in the database.

---

## Project Objective

The goal of this project is to automate the process of sending WhatsApp messages without manually opening each chat.

Instead of sending messages one by one, the user can store messages in a SQL Server database, and the Python script will automatically:

1. Read the unsent messages from the database.
2. Open WhatsApp Web using Selenium.
3. Search or open the target phone number.
4. Send the message.
5. Mark the message as sent in the database.

---

## Technologies Used

- **Python**
- **Selenium**
- **WhatsApp Web**
- **SQL Server**
- **pyodbc**
- **Chrome WebDriver**
- **PyInstaller** for creating an executable file

---

## Main Features

- Send WhatsApp messages automatically.
- Read messages from SQL Server.
- Support phone numbers and message text.
- Keep WhatsApp Web session active using a Chrome profile.
- Update database after successful sending.
- Can be packaged as a local `.exe` application.
- Uses `config.txt` to store database connection settings.

---

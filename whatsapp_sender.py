import time
import os
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

driver = None
wait = None

def init_browser():
    global driver, wait

    options = webdriver.ChromeOptions()
    options.add_argument(r"--user-data-dir=C:\Users\perri\whatsapp_session_python")
    options.add_argument("--profile-directory=Default")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 30)

    driver.get("https://web.whatsapp.com")
    print("Attente WhatsApp Web...")
    wait.until(EC.presence_of_element_located((By.ID, "side")))
    print("WhatsApp Web prêt !")

def open_chat(phone):
    global driver, wait
    driver.get(f"https://web.whatsapp.com/send?phone={phone}")
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@contenteditable='true']")))
    time.sleep(2)

def send_text(message_text):
    global wait
    msg_box = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//footer//div[@contenteditable='true'][@role='textbox']")
    ))
    msg_box.click()
    msg_box.send_keys(message_text)
    time.sleep(1)
    msg_box.send_keys("\n")
    time.sleep(3)

def send_file(attachment_path):
    global driver, wait
    path = os.path.abspath(str(attachment_path).strip())
    print("Path:", path)

    if not os.path.exists(path):
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    # 1) Cliquer sur le +
    plus_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//span[@data-icon='plus-rounded']")
    ))
    driver.execute_script("arguments[0].click();", plus_btn)
    time.sleep(1)

    # 2) Cliquer sur "Document"
    document_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//span[normalize-space()='Document']")
    ))
    driver.execute_script("arguments[0].click();", document_btn)
    time.sleep(1.5)  

    # 3) Chercher tous les input file
    file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
    print("Nombre de input file trouvés :", len(file_inputs))

    # 4) Prendre celui pour les documents
    doc_input = None
    for inp in file_inputs:
        accept = (inp.get_attribute("accept") or "").strip()
        if accept == "*" or accept == "*/*":
            doc_input = inp
            break

    # 5) si aucun trouvé, prendre le dernier en secours
    if doc_input is None:
        if not file_inputs:
            raise Exception("Aucun input file trouvé après clic sur Document.")
        doc_input = file_inputs[-1]

    # 6) Injecter le chemin du fichier
    doc_input.send_keys(path)
    print("Chemin injecté dans l'input document")
    time.sleep(1)

    # 7) Cliquer sur envoyer
    send_btn = wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "div[aria-label='Send']")
    ))
    send_btn.click()
    time.sleep(1)
    print("Document envoyé !")
    
    # 8) Fermer la fenêtre Windows "Open"
    pyautogui.press("esc")
    time.sleep(1)
    
    
def close_browser():
    global driver
    if driver:
        driver.quit()
        driver = None
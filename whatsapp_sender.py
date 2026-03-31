import time 
import os
import pyautogui 
from selenium import webdriver 
from selenium.webdriver.common.by import By 
from selenium.webdriver.support.ui import WebDriverWait 
from selenium.webdriver.support import expected_conditions as EC 

driver = None
wait = None 

def app_path(): 
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def init_browser():
    global driver, wait
    
    session_dir = os.path.join(app_path(), "whatsapp_session_python")
    options = webdriver.ChromeOptions()
    options.add_argument(f"--user-data-dir={session_dir}")
    options.add_argument("--profile-directory=Default")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 90)

    driver.get("https://web.whatsapp.com")
    wait.until(EC.presence_of_element_located((By.ID, "side")))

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
    time.sleep(2)
    msg_box.send_keys("\n")
    time.sleep(3)

def send_file(attachment_path):
    global driver, wait
    path = os.path.abspath(str(attachment_path).strip())

    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found : {path}")

    plus_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//span[@data-icon='plus-rounded']")
    ))
    driver.execute_script("arguments[0].click();", plus_btn)
    time.sleep(1)

    document_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//span[normalize-space()='Document']")
    ))
    driver.execute_script("arguments[0].click();", document_btn)
    time.sleep(1.5)  

    file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")

    doc_input = None
    for inp in file_inputs:
        accept = (inp.get_attribute("accept") or "").strip()
        if accept == "*" or accept == "*/*":
            doc_input = inp
            break

    doc_input.send_keys(path)
    time.sleep(1)

    send_btn = wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "div[aria-label='Send']")
    ))
    send_btn.click()
    time.sleep(1)
 
    pyautogui.press("esc")
    time.sleep(1)
    
def close_browser():
    global driver
    if driver:
        driver.quit()
        driver = None
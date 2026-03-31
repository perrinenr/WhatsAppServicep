@echo off
echo ============================================
echo   Build WhatsApp Sender ^> EXE
echo ============================================

pip show pyinstaller >nul 2>&1 || pip install pyinstaller

pyinstaller ^
  --onefile ^
  --windowed ^
  --name "WhatsAppSender" ^
  --add-data "config.txt;." ^
  --hidden-import pyodbc ^
  --hidden-import pyautogui ^
  --hidden-import selenium ^
  --hidden-import selenium.webdriver ^
  --hidden-import selenium.webdriver.chrome ^
  --hidden-import selenium.webdriver.chrome.options ^
  --hidden-import selenium.webdriver.chrome.service ^
  --hidden-import selenium.webdriver.chrome.webdriver ^
  --hidden-import selenium.webdriver.common.by ^
  --hidden-import selenium.webdriver.support.ui ^
  --hidden-import selenium.webdriver.support.expected_conditions ^
  --hidden-import selenium.webdriver.support ^
  --collect-all selenium ^
  whatsapp_gui.py

echo.
echo ============================================
echo   EXE genere dans : dist\WhatsAppSender.exe
echo ============================================
pause
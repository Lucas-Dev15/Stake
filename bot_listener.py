import os
import re
import time
import undetected_chromedriver as uc
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains

# ================= CONFIGURATION =================
TOKEN = "8799038643:AAFj1VaPJwE7Mso9_PWReNjDb9v7rn_4DKA"
CHAT_ID_CIBLE = -1001992047801
CODE_PATTERN = re.compile(r"stake[A-Za-z0-9]{16}")

# ================= INITIALISATION DRIVER =================
options = uc.ChromeOptions()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")

driver = uc.Chrome(options=options, version_main=146)

print("✅ Chrome ouvert !")
driver.get("https://stake.com")
print("⏳ Connexion manuelle (90s)...")
time.sleep(90)
driver.get("https://stake.com/fr/settings/offers")
time.sleep(10)
# ================= FONCTION DE NAVIGATION + SOUMISSION =================
def naviguer_et_soumettre(code_a_soumettre: str) -> bool:
    try:
        # 5. INPUT CODE
        print(f"⌨️ Recherche input code : {code_a_soumettre}")
        input_code = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((
                By.CSS_SELECTOR, "[data-testid='bonus-code']"
            ))
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", input_code)
        time.sleep(1)
        driver.execute_script("arguments[0].value = '';", input_code)  # Clear JS
        input_code.send_keys(code_a_soumettre)
        time.sleep(1)

        # 6. BOUTON SUBMIT
        print("✅ Recherche bouton Redeem...")
        btn_submit = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((
                By.CSS_SELECTOR, "[data-testid='bonus-code-submit']"
            ))
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_submit)
        time.sleep(0.5)
        ActionChains(driver).move_to_element(btn_submit).click().perform()

        print(f"🟢 Code '{code_a_soumettre}' soumis !")
        time.sleep(3)
        return True

    except Exception as e:
        print(f"❌ Erreur : {e}")
        try:
            driver.save_screenshot(f"debug_{int(time.time())}.png")
            print("🔍 Screenshot sauvé")
        except:
            pass
        return False

# ================= TEST "toto" =================
print("🧪 TEST 'toto'...")
naviguer_et_soumettre("toto")

# ================= BOT TELEGRAM =================
async def principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.chat.id == CHAT_ID_CIBLE:
        texte = update.message.text
        print(f"🎯 DROP : {texte[:100]}...")

        match = CODE_PATTERN.search(texte)
        if match:
            code = match.group(0)
            print(f"✅ CODE : {code}")
            naviguer_et_soumettre(code)

def main():
    print(f"🤖 Bot actif sur {CHAT_ID_CIBLE}")
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, principal))
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
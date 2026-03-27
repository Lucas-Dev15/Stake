import re
import time
import asyncio
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from telethon import TelegramClient, events

# ================= CONFIGURATION =================
API_ID = 38537885
API_HASH = '4ffb279a0f0893f8d84efe997cac272b'
CHANNEL_USERNAME = 'stakecomhighrollers'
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

# ================= FONCTION SOUMISSION =================
def naviguer_et_soumettre(code_a_soumettre: str) -> bool:
    try:
        print(f"⌨️ Input code : {code_a_soumettre}")

        input_code = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='bonus-code']"))
        )

        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", input_code)
        time.sleep(1)

        driver.execute_script("arguments[0].value = '';", input_code)
        input_code.send_keys(code_a_soumettre)

        time.sleep(1)

        btn_submit = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='bonus-code-submit']"))
        )

        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_submit)
        time.sleep(0.5)

        ActionChains(driver).move_to_element(btn_submit).click().perform()

        print(f"🟢 Code soumis : {code_a_soumettre}")
        time.sleep(3)
        return True

    except Exception as e:
        print(f"❌ Erreur : {e}")
        try:
            driver.save_screenshot(f"debug_{int(time.time())}.png")
            print("📸 Screenshot sauvegardé")
        except:
            pass
        return False

# ================= TEST "toto" =================
print("🧪 TEST 'toto'...")
naviguer_et_soumettre("toto")

# ================= TELETHON =================
client = TelegramClient('session_stake', API_ID, API_HASH)

@client.on(events.NewMessage(chats=CHANNEL_USERNAME))
async def handler(event):
    message = event.message.message

    if not message:
        return

    print(f"📩 Message : {message[:100]}...")

    match = CODE_PATTERN.search(message)
    if match:
        code = match.group(0)
        print(f"🎯 CODE DETECTÉ : {code}")

        # Thread pour éviter blocage
        await asyncio.to_thread(naviguer_et_soumettre, code)

# ================= MAIN =================
async def main():
    await client.start()
    print(f"🤖 Écoute du canal @{CHANNEL_USERNAME}...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
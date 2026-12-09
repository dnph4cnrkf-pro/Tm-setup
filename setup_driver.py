import time
import random
import math
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

# ================= CONFIGURATION =================
# আপনার অ্যাকাউন্ট ডিটেইলস
EMAIL = "your_email@example.com"
PASSWORD = "your_password"

# বোটের মোট রান হাফ আওয়ার (মিনিটে)
MAX_RUN_MINUTES = 120 

# সিলেক্টর কনফিগারেশন (XPath ব্যবহার করা হয়েছে যাতে অ্যানিমেশনের পরেও কাজ করে)
LOGIN_EMAIL_XPATH = "//input[@type='email'] or //input[@placeholder='Email'] or //input[@name='email']"
LOGIN_PASS_XPATH = "//input[@type='password'] or //input[@placeholder='Password'] or //input[@name='password']"
LOGIN_BTN_XPATH = "//button[contains(text(), 'Login') or contains(@class, 'login-btn')]"
GOOGLE_BTN_XPATH = "//button[contains(text(), 'Continue with Google')]"

START_BTN_XPATH = "//button[contains(text(), 'Start') or contains(text(), 'Go') or contains(text(), 'Complete')]"
# =================================================

def setup_driver():
 """Chrome Browser Setup with Anti-Detection settings"""
 options = webdriver.ChromeOptions()
 
 # অটোমেশন ব্লক করা
 options.add_argument("--disable-blink-features=AutomationControlled")
 options.add_experimental_option("excludeSwitches", ["enable-automation"])
 options.add_experimental_option('useAutomationExtension', False)
 
 # ব্যবহারকারী এজেন্ট সেট করা (মানুষের মতো মনে হওয়ার জন্য)
 options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
 
 # বিল্ট-ইন পিক্সেল রেজোলিউশন (মানুষের মতো ডিসপ্লে)
 options.add_argument("--window-size=1920,1080")
 
 # ছবি লোড করতে বন্ধ (স্পিড বাড়ানোর জন্য)
 prefs = {"profile.managed_default_content_settings.images": 2}
 options.add_experimental_option("prefs", prefs)
 
 service = Service(ChromeDriverManager().install())
 driver = webdriver.Chrome(service=service, options=options)
 
 # JavaScript দিয়ে ন্যভিগেশন কম্পিউটেড করা হচ্ছে বলে সিস্টেম ভেবেচিন্তে না
 driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
 
 return driver

def login(driver):
 print("=> লগইন প্রসেস শুরু...")
 driver.get("https://pr.social")
 
 try:
 wait = WebDriverWait(driver, 15)
 
 # গুগল লগইন চেক করা
 try:
 google_btn = wait.until(EC.element_to_be_clickable((By.XPATH, GOOGLE_BTN_XPATH)))
 google_btn.click()
 print("গুগল লগইন পেজে স্থানান্তর হচ্ছে...")
 time.sleep(5)
 except:
 pass # সাধারণ ইমেইল লগইন পেজ

 # ইমেইল এন্টার করা
 email_field = wait.until(EC.presence_of_element_located((By.XPATH, LOGIN_EMAIL_XPATH)))
 email_field.send_keys(EMAIL)
 
 # পাসওয়ার্ড এন্টার করা
 pass_field = driver.find_element(By.XPATH, LOGIN_PASS_XPATH)
 pass_field.send_keys(PASSWORD)
 
 # লগইন বাটনে ক্লিক (JS ইনজেকশন দিয়ে)
 login_btn = wait.until(EC.element_to_be_clickable((By.XPATH, LOGIN_BTN_XPATH)))
 driver.execute_script("arguments[0].click();", login_btn)
 
 print("লগইন সফল হয়েছে!")
 time.sleep(3)
 
 except Exception as e:
 print(f"লগইন সমস্যা: {e}")

def open_task_page(driver):
 print("=> টাস্ক পেজে যাচ্ছি...")
 driver.get("https://pr.social/tasks")
 time.sleep(5) # পেজ লোড হওয়ার জন্য অপেক্ষা

def auto_complete_tasks(driver):
 print("=> অটোমেটিক টাস্ক কমপ্লিট শুরু...")
 
 start_time = time.time()
 rounds = 0
 
 while True:
 # সময় চেক করা
 elapsed = time.time() - start_time
 if elapsed > MAX_RUN_MINUTES * 60:
 print(f"আওয়ার শেষ হয়েছে। মোট {rounds} রাউন্ড সম্পন্ন হয়েছে।")
 break
 
 rounds += 1
 print(f"--- রাউন্ড {rounds} শুরু ---")
 
 # পেজ স্ক্রল করা (নতুন টাস্ক লোড হওয়ার জন্য)
 driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
 time.sleep(2)
 
 try:
 # সব স্টার্ট/গো বাটন খোঁজা
 task_buttons = driver.find_elements(By.XPATH, START_BTN_XPATH)
 
 for btn in task_buttons:
 try:
 # বাটন দৃশ্যমান আছে কিনা চেক করা
 if btn.is_displayed():
 # নতুন টাস্ক ক্লিক করা (JS ইনজেকশন দিয়ে)
 driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
 time.sleep(random.uniform(0.5, 1.5))
 driver.execute_script("arguments[0].click();", btn)
 print("টাস্ক স্টার্ট হয়েছে!")
 
 # টাস্ক কমপ্লিশনের জন্য অপেক্ষা (র‍্যান্ডম সময়)
 wait_time = random.uniform(5, 10)
 print(f"অপেক্ষা করা হচ্ছে {wait_time:.1f} সেকেন্ড...")
 time.sleep(wait_time)
 
 except StaleElementReferenceException:
 continue # টাস্ক লোড হওয়ার সময় এলিমেন্ট পুরনো হয়ে গেছে, চলে যাওয়া
 except Exception as e:
 print(f"টাস্ক ক্লিকে ভুল: {e}")
 continue
 
 # টাস্ক পাওয়া না গেলে পেজ রিফ্রেশ করা
 if not task_buttons:
 print("কোনো টাস্ক পাওয়া যায়নি, পেজ রিফ্রেশ করা হচ্ছে...")
 driver.refresh()
 time.sleep(5)
 
 except Exception as e:
 print(f"টাস্ক লুপ চলার সময় ভুল: {e}")
 time.sleep(5)

def main():
 driver = setup_driver()
 
 try:
 login(driver)
 open_task_page(driver)
 auto_complete_tasks(driver)
 
 input("সব কাজ শেষ হয়েছে, এন্টার চাপুন বন্ধ করতে...")
 
 except KeyboardInterrupt:
 print("\nবোট ব্যবহারকারীর দ্বারা বন্ধ করা হয়েছে।")
 except Exception as e:
 print(f"প্রোগ্রামে সাধারণ ভুল: {e}")
 finally:
 driver.quit()

if __name__ == "__main__":
 main()
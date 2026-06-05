"""
CODTECH Internship - Task 1
Test Automation using Selenium WebDriver
Author: [Ankit Paul]
Description: Automates login and navigation testing for a sample web application
             using Selenium WebDriver with Python.
Target App: https://the-internet.herokuapp.com (public demo app)
"""

import time
import unittest
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException


# ─────────────────────────────────────────────
#  Configuration
# ─────────────────────────────────────────────
BASE_URL        = "https://the-internet.herokuapp.com"
LOGIN_URL       = f"{BASE_URL}/login"
VALID_USER      = "tomsmith"
VALID_PASS      = "SuperSecretPassword!"
INVALID_USER    = "wronguser"
INVALID_PASS    = "wrongpassword"
IMPLICIT_WAIT   = 10   # seconds


# ─────────────────────────────────────────────
#  Test Report Helper
# ─────────────────────────────────────────────
results = []

def log_result(test_name: str, status: str, detail: str = ""):
    ts = datetime.now().strftime("%H:%M:%S")
    icon = "✅ PASS" if status == "PASS" else "❌ FAIL"
    line = f"[{ts}] {icon} | {test_name}"
    if detail:
        line += f" | {detail}"
    print(line)
    results.append({"test": test_name, "status": status, "detail": detail, "time": ts})


# ─────────────────────────────────────────────
#  Browser Setup
# ─────────────────────────────────────────────
def get_driver(headless: bool = True) -> webdriver.Chrome:
    """Return a configured Chrome WebDriver instance."""
    options = Options()
    if headless:
        options.add_argument("--headless")          # Run without GUI (CI-friendly)
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(IMPLICIT_WAIT)
    return driver


# ─────────────────────────────────────────────
#  Test Suite
# ─────────────────────────────────────────────
class LoginTests(unittest.TestCase):
    """Test cases for Login functionality."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver(headless=True)
        cls.wait   = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    # ── Helper ──────────────────────────────
    def _open_login_page(self):
        self.driver.get(LOGIN_URL)
        self.wait.until(EC.presence_of_element_located((By.ID, "username")))

    def _fill_login(self, username: str, password: str):
        self.driver.find_element(By.ID, "username").clear()
        self.driver.find_element(By.ID, "username").send_keys(username)
        self.driver.find_element(By.ID, "password").clear()
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # ── TC-01: Page Title ────────────────────
    def test_01_login_page_title(self):
        """Login page should load with correct title."""
        self._open_login_page()
        title = self.driver.title
        passed = "The Internet" in title
        log_result("TC-01 Login Page Title", "PASS" if passed else "FAIL", f"Title: {title}")
        self.assertIn("The Internet", title)

    # ── TC-02: Login Page Elements ───────────
    def test_02_login_page_elements_present(self):
        """Username, password fields and submit button should be visible."""
        self._open_login_page()
        try:
            self.driver.find_element(By.ID, "username")
            self.driver.find_element(By.ID, "password")
            self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            log_result("TC-02 Login Elements Present", "PASS")
        except NoSuchElementException as e:
            log_result("TC-02 Login Elements Present", "FAIL", str(e))
            self.fail(str(e))

    # ── TC-03: Valid Login ───────────────────
    def test_03_valid_login(self):
        """Valid credentials should redirect to secure area."""
        self._open_login_page()
        self._fill_login(VALID_USER, VALID_PASS)
        try:
            success_msg = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
            )
            log_result("TC-03 Valid Login", "PASS", success_msg.text.strip()[:60])
            self.assertIn("/secure", self.driver.current_url)
        except TimeoutException:
            log_result("TC-03 Valid Login", "FAIL", "Success message not found")
            self.fail("Login did not succeed")

    # ── TC-04: Logout ────────────────────────
    def test_04_logout(self):
        """User should be able to log out from the secure area."""
        # Ensure we're logged in
        self.driver.get(f"{BASE_URL}/secure")
        try:
            logout_btn = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='/logout']"))
            )
            logout_btn.click()
            self.wait.until(EC.url_contains("/login"))
            log_result("TC-04 Logout", "PASS", "Redirected to login page")
        except TimeoutException:
            log_result("TC-04 Logout", "FAIL", "Logout button not found or redirect failed")
            self.fail("Logout failed")

    # ── TC-05: Invalid Password ──────────────
    def test_05_invalid_password(self):
        """Wrong password should show error message."""
        self._open_login_page()
        self._fill_login(VALID_USER, INVALID_PASS)
        try:
            error = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.error"))
            )
            log_result("TC-05 Invalid Password", "PASS", error.text.strip()[:60])
        except TimeoutException:
            log_result("TC-05 Invalid Password", "FAIL", "Error message not shown")
            self.fail("Error message not displayed for invalid password")

    # ── TC-06: Invalid Username ──────────────
    def test_06_invalid_username(self):
        """Wrong username should show error message."""
        self._open_login_page()
        self._fill_login(INVALID_USER, VALID_PASS)
        try:
            error = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.error"))
            )
            log_result("TC-06 Invalid Username", "PASS", error.text.strip()[:60])
        except TimeoutException:
            log_result("TC-06 Invalid Username", "FAIL", "Error message not shown")
            self.fail("Error message not displayed for invalid username")

    # ── TC-07: Empty Fields ──────────────────
    def test_07_empty_fields(self):
        """Submitting empty form should show error."""
        self._open_login_page()
        self._fill_login("", "")
        try:
            error = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.error"))
            )
            log_result("TC-07 Empty Fields", "PASS", error.text.strip()[:60])
        except TimeoutException:
            log_result("TC-07 Empty Fields", "FAIL", "Error message not shown for empty fields")
            self.fail("Error not shown for empty submission")


class NavigationTests(unittest.TestCase):
    """Test cases for Navigation functionality."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver(headless=True)
        cls.wait   = WebDriverWait(cls.driver, 10)
        # Login once before navigation tests
        cls.driver.get(LOGIN_URL)
        cls.driver.find_element(By.ID, "username").send_keys(VALID_USER)
        cls.driver.find_element(By.ID, "password").send_keys(VALID_PASS)
        cls.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        time.sleep(2)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    # ── TC-08: Homepage Navigation ───────────
    def test_08_homepage_loads(self):
        """Homepage of the demo app should load correctly."""
        self.driver.get(BASE_URL)
        title = self.driver.title
        passed = "The Internet" in title
        log_result("TC-08 Homepage Loads", "PASS" if passed else "FAIL", f"Title: {title}")
        self.assertIn("The Internet", title)

    # ── TC-09: Navigate to Checkboxes Page ───
    def test_09_navigate_checkboxes(self):
        """Should navigate to Checkboxes page and interact with checkboxes."""
        self.driver.get(f"{BASE_URL}/checkboxes")
        try:
            checkboxes = self.driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            self.assertGreater(len(checkboxes), 0)
            # Toggle first checkbox
            initial_state = checkboxes[0].is_selected()
            checkboxes[0].click()
            self.assertNotEqual(checkboxes[0].is_selected(), initial_state)
            log_result("TC-09 Checkboxes Navigation", "PASS", f"Found {len(checkboxes)} checkboxes")
        except Exception as e:
            log_result("TC-09 Checkboxes Navigation", "FAIL", str(e))
            self.fail(str(e))

    # ── TC-10: Navigate to Dropdown Page ─────
    def test_10_navigate_dropdown(self):
        """Should navigate to Dropdown page and select an option."""
        self.driver.get(f"{BASE_URL}/dropdown")
        try:
            from selenium.webdriver.support.ui import Select
            dropdown = self.driver.find_element(By.ID, "dropdown")
            select   = Select(dropdown)
            select.select_by_visible_text("Option 1")
            selected = select.first_selected_option.text
            self.assertEqual(selected, "Option 1")
            log_result("TC-10 Dropdown Navigation", "PASS", f"Selected: {selected}")
        except Exception as e:
            log_result("TC-10 Dropdown Navigation", "FAIL", str(e))
            self.fail(str(e))

    # ── TC-11: Browser Back/Forward ──────────
    def test_11_browser_back_forward(self):
        """Browser back and forward navigation should work correctly."""
        self.driver.get(f"{BASE_URL}/checkboxes")
        url_checkboxes = self.driver.current_url
        self.driver.get(f"{BASE_URL}/dropdown")
        self.driver.back()
        self.assertEqual(self.driver.current_url, url_checkboxes)
        self.driver.forward()
        self.assertIn("dropdown", self.driver.current_url)
        log_result("TC-11 Browser Back/Forward", "PASS")

    # ── TC-12: Dynamic Loading Page ──────────
    def test_12_dynamic_loading(self):
        """Should wait for dynamically loaded content to appear."""
        self.driver.get(f"{BASE_URL}/dynamic_loading/1")
        try:
            start_btn = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#start button"))
            )
            start_btn.click()
            finish_text = WebDriverWait(self.driver, 15).until(
                EC.visibility_of_element_located((By.ID, "finish"))
            )
            log_result("TC-12 Dynamic Loading", "PASS", f"Got: {finish_text.text}")
        except TimeoutException:
            log_result("TC-12 Dynamic Loading", "FAIL", "Dynamic content did not load")
            self.fail("Dynamic content failed to appear")

    # ── TC-13: Page URL Validation ───────────
    def test_13_url_validation(self):
        """Each navigated URL should match the expected pattern."""
        pages = {
            "checkboxes":   f"{BASE_URL}/checkboxes",
            "dropdown":     f"{BASE_URL}/dropdown",
            "login":        f"{BASE_URL}/login",
        }
        all_ok = True
        for name, url in pages.items():
            self.driver.get(url)
            current = self.driver.current_url
            if url not in current:
                log_result(f"TC-13 URL {name}", "FAIL", f"Expected {url}, got {current}")
                all_ok = False
        if all_ok:
            log_result("TC-13 URL Validation", "PASS", "All URLs matched")


# ─────────────────────────────────────────────
#  Report Generator
# ─────────────────────────────────────────────
def generate_report():
    total  = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = total - passed

    report = f"""
╔══════════════════════════════════════════════════════════╗
║          CODTECH INTERNSHIP - TASK 1 TEST REPORT         ║
║              Selenium WebDriver Automation               ║
╠══════════════════════════════════════════════════════════╣
║  Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                        ║
║  Total     : {total:<5}                                        ║
║  Passed    : {passed:<5}                                        ║
║  Failed    : {failed:<5}                                        ║
╠══════════════════════════════════════════════════════════╣
"""
    for r in results:
        icon   = "✅" if r["status"] == "PASS" else "❌"
        detail = f" → {r['detail']}" if r["detail"] else ""
        report += f"║  {icon} [{r['time']}] {r['test']:<35}{detail[:15]}\n"
    report += "╚══════════════════════════════════════════════════════════╝\n"

    print(report)

    # Save report to file
    with open("test_report_task1.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("📄 Report saved to test_report_task1.txt")


# ─────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Starting CODTECH Task-1: Selenium Test Automation\n")
    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(LoginTests))
    suite.addTests(loader.loadTestsFromTestCase(NavigationTests))

    runner = unittest.TextTestRunner(verbosity=0)
    runner.run(suite)

    generate_report()

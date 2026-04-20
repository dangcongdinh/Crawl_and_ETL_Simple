from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from time import sleep
from random import uniform
from config.settings import SELENIUM
from src.utils.logger import logger

def create_driver():
    """Tạo Chrome driver với anti-detection"""
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument(f"user-agent={SELENIUM['user_agent']}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")

    if SELENIUM.get("headless"):
        options.add_argument("--headless")

    driver = webdriver.Chrome(options=options)
    # Hide webdriver flag
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def random_sleep(min_sec=None, max_sec=None):
    """Ngủ ngẫu nhiên để tránh bị detect"""
    if min_sec is None:
        min_sec = SELENIUM["delay_min"]
    if max_sec is None:
        max_sec = SELENIUM["delay_max"]
    sleep(uniform(min_sec, max_sec))
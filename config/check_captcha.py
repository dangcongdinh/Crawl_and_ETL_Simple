from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from src.utils.logger import logger

def notice_captcha(driver: WebDriver):
    """Xử lý captcha nếu xuất hiện (dừng để giải tay)"""
    try:
        WebDriverWait(driver, 2).until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "baxia-dialog-content"))
        )
        WebDriverWait(driver, 2).until(
            EC.frame_to_be_available_and_switch_to_it((By.TAG_NAME, "iframe"))
        )
        input("CAPTCHA xuất hiện! Hãy giải captcha rồi nhấn Enter để tiếp tục...")
        driver.switch_to.default_content()  # Quay về frame chính
        logger.info("Captcha đã được giải thủ công")
    except TimeoutException:
        pass  # Không có captcha
    except Exception as e:
        logger.warning(f"Lỗi xử lý captcha: {e}")
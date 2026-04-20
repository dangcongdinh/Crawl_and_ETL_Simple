from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from src.crawlers.base_crawler import create_driver, random_sleep
from src.utils.logger import logger
from config.settings import LAZADA
import pandas as pd
from config.check_captcha import notice_captcha

def crawl_product_links() -> pd.DataFrame:
    logger.info("=== BẮT ĐẦU CRAWL DANH SÁCH SẢN PHẨM ===")
    driver = create_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(LAZADA["base_url"])
        random_sleep(6, 10)

        # Tìm kiếm "iPhone"
        search_box = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '.search-box__bar--29h6 [type="search"]'))
        )
        search_box.clear()
        search_box.send_keys(LAZADA["search_key"] + Keys.ENTER)
        random_sleep(5, 8)

        type_category = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'a.DMfHy'))
        )
        driver.execute_script('arguments[0].click();', type_category[0])
        random_sleep(5, 8)
        type_brand = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'input[businesstype="brand"]'))
        )
        driver.execute_script('arguments[0].click();', type_brand[0])

        names, links, solds, is_malls, ids = [], [], [], [], []

        page = 1
        while True:
            notice_captcha(driver)
            # for page in range(1, LAZADA["max_pages"] + 1): Dùng khi có nhiều page mà muốn crawl số trang nhất định
            # logger.info(f"Đang crawl trang {page}/{LAZADA['max_pages']}")
            logger.info(f"Đang crawl trang {page}")

            products = wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.Bm3ON'))
            )

            for product in products:
                try:
                    link_elem = product.find_element(By.CSS_SELECTOR, '.RfADt a')
                    link = link_elem.get_attribute('href')
                    prod_id = product.get_attribute('data-item-id')
                    name = link_elem.get_attribute('title')

                    # Sold
                    try:
                        sold = product.find_element(By.CSS_SELECTOR, '._1cEkb span').text
                    except NoSuchElementException:
                        sold = None

                    # Is Mall
                    try:
                        is_mall_elem = product.find_element(By.CSS_SELECTOR, ".RfADt a i[class*='ic-dynamic-badge']")
                        is_mall = 'yes' if is_mall_elem.is_displayed() else 'no'
                    except:
                        is_mall = 'no'

                    links.append(link)
                    ids.append(prod_id)
                    names.append(name)
                    solds.append(sold)
                    is_malls.append(is_mall)

                except Exception as e:
                    logger.warning(f"Lỗi khi parse sản phẩm: {e}")

            # Next page
            try:
                btn_next = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[title="Next Page"] button'))
                )
                if not btn_next.is_enabled():
                    logger.info("Đã đến trang cuối")
                    break
                driver.execute_script("arguments[0].click();", btn_next)
                page += 1
                random_sleep(6, 10)
            except TimeoutException:
                logger.info("Không tìm thấy nút Next Page")
                break
            except Exception as e:
                logger.warning(f"Lỗi next page: {e}")
                break

        df = pd.DataFrame({
            'id': ids,
            'name': names,
            'sold': solds,
            'isMall': is_malls,
            'link': links
        })

        # Lưu raw
        from config.settings import PRODUCTS_RAW_CSV
        df.to_csv(PRODUCTS_RAW_CSV, index=False, encoding='utf-8-sig')

        logger.info(f"✅ Hoàn thành crawl links: {len(df)} sản phẩm")
        return df

    finally:
        driver.quit()

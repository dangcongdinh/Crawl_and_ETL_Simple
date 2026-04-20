from concurrent.futures import ThreadPoolExecutor
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from typing import List, Tuple, Optional
from src.crawlers.base_crawler import random_sleep, create_driver
from src.utils.logger import logger
from config.settings import SELENIUM
import pandas as pd
import re
from config.check_captcha import notice_captcha

# ========================== HELPER FUNCTIONS ==========================


def scroll_to_sku_section(driver: WebDriver, wait: WebDriverWait):
    """Scroll đến phần Reviews"""
    selector = ".pdp-mod-review-main"

    try:
        el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", el)
        random_sleep(2, 4)
    except TimeoutException:
        # Fallback: scroll dần nếu không tìm thấy selector
        for _ in range(5):
            driver.execute_script("window.scrollBy(0, 150);")
            random_sleep(0.5, 1)
            notice_captcha(driver)
            try:
                if driver.find_element(By.CSS_SELECTOR, selector):
                    break
            except NoSuchElementException:
                continue


def is_contains_number(txt: str) -> bool:
    pattern = r'\d+'
    match = re.search(pattern, txt)
    if match:
        return True
    else:
        return False


def _extract_review_card(card) -> Optional[dict]:
    """Trích xuất thông tin từ một card đánh giá"""
    try:
        user = card.find_element(By.CSS_SELECTOR, '.item-top .reviewer').text.strip()
        time = card.find_element(By.CSS_SELECTOR, '.item-top .time').text.strip()

        # Rating (số sao)
        stars = len(card.find_elements(By.CSS_SELECTOR, ".item-middle [style='fill: rgb(255, 200, 60);']"))

        # Content
        content_elems = card.find_elements(By.CSS_SELECTOR, '.item-content-main-content-reviews')
        content = content_elems[0].text.strip() if content_elems else ""
        # Color & Capacity
        sku_items = card.find_elements(By.CSS_SELECTOR, '.skuInfo-item')
        color = None
        capacity = None

        if len(sku_items) == 2:
            unk_variant = sku_items[0].find_element(By.CSS_SELECTOR, '.skuInfo-value').text.strip()
            if not is_contains_number(unk_variant):
                color = unk_variant
                capacity = sku_items[1].find_element(By.CSS_SELECTOR, '.skuInfo-value').text.strip()
            else:
                capacity = unk_variant
                color = sku_items[1].find_element(By.CSS_SELECTOR, '.skuInfo-value').text.strip()
        elif len(sku_items) == 1:
            unk_variant = sku_items[0].find_element(By.CSS_SELECTOR, '.skuInfo-value').text.strip()
            if not is_contains_number(unk_variant):
                color = unk_variant
            else:
                capacity = unk_variant
        return {
            'user': user,
            'time': time,
            'rating': stars,
            'color': color,
            'capacity': capacity,
            'content': content
        }
    except Exception as e:
        return None


def _get_price_info(driver: WebDriver) -> Tuple[str, str, str]:
    """Lấy thông tin giá từ trang chi tiết"""
    sale_price = driver.find_elements(
        By.CSS_SELECTOR, ".pdp-v2-product-price-content-salePrice-amount"
    )[0].text.strip()
    try:
        ori_price = driver.find_elements(
            By.CSS_SELECTOR, ".pdp-v2-product-price-content-originalPrice-amount"
        )[0].text.strip()
    except Exception:
        ori_price = sale_price
    try:
        discount = driver.find_elements(
            By.CSS_SELECTOR, ".pdp-v2-product-price-content-originalPrice-discount"
        )[0].text.strip()
    except Exception:
        discount = "0"

    return sale_price, ori_price, discount


# ========================== MAIN FUNCTIONS ==========================

def extract_product_reviews(wait: WebDriverWait, driver: WebDriver) -> Tuple[List, List, List, List, List, List]:
    """
    Trích xuất tất cả đánh giá của sản phẩm.
    """
    users, times, ratings, colors, capacities, contents = [], [], [], [], [], []

    max_pages = SELENIUM.get("max_comment_pages")
    current_page = 1

    logger.info(f"Bắt đầu extract reviews (tối đa {max_pages} trang)")


    while current_page <= max_pages:
        try:
            cards = wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".mod-reviews div.item"))
            )
        except TimeoutException as e:
            logger.info(f"Không có comment")
            break
        for card in cards:
            review_data = _extract_review_card(card)
            if review_data:
                users.append(review_data['user'])
                times.append(review_data['time'])
                ratings.append(review_data['rating'])
                colors.append(review_data['color'])
                capacities.append(review_data['capacity'])
                contents.append(review_data['content'])

        # Next page
        try:
            btn_next = wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".pdp-mod-review-main li[title='Next Page'] button"))
            )
            driver.execute_script('arguments[0].click();', btn_next)
            if not btn_next.is_enabled():
                break

            random_sleep(1.5, 3.5)
            current_page += 1
        except (TimeoutException, NoSuchElementException):
            break
        except Exception as e:
            logger.warning(f"Lỗi chuyển trang review: {e}")
            break

    logger.info(f"Hoàn thành extract reviews: {len(users)} đánh giá")
    return users, times, ratings, colors, capacities, contents


def extract_product_skus(wait: WebDriverWait, driver: WebDriver) -> Tuple[List, List, List, List, List]:
    """
    Trích xuất tất cả biến thể SKU của sản phẩm (màu sắc, dung lượng, giá).
    """
    colors: List[str] = []
    capacities: List[Optional[str]] = []
    original_prices: List[str] = []
    sale_prices: List[str] = []
    discount_percents: List[str] = []

    logger.info("Bắt đầu extract SKUs")

    try:
        sku_blocks = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.sku-selector-v2 .sku-prop-v2'))
        )

        if len(sku_blocks) == 2:
            for sku in sku_blocks:
                elem_selected = sku.find_elements(By.CSS_SELECTOR, '[class*="selected"]')
                driver.execute_script('arguments[0].click();', elem_selected[1])

            # TODO: Xử lý trường hợp có cả Màu sắc và Dung lượng

            # Trường hợp có cả Màu sắc và Dung lượng
            color_options = sku_blocks[0].find_elements(By.CSS_SELECTOR, '.sku-variable-img-wrap')
            capacity_options = sku_blocks[1].find_elements(By.CSS_SELECTOR, '.sku-variable-name')

            for capacity_elem in capacity_options:
                driver.execute_script('arguments[0].click();', capacity_elem)
                random_sleep(1, 2)

                for color_elem in color_options:
                    driver.execute_script('arguments[0].click();', color_elem)
                    random_sleep(2, 3)

                    color_name = color_elem.find_element(By.CSS_SELECTOR, '.sku-variable-img-name').text.strip()
                    capacity_name = capacity_elem.get_attribute('title') or None

                    sale_p, ori_p, disc = _get_price_info(driver)

                    colors.append(color_name)
                    capacities.append(capacity_name)
                    sale_prices.append(sale_p)
                    original_prices.append(ori_p)
                    discount_percents.append(disc)

        elif len(sku_blocks) == 1:
            # TODO: Xử lý trường hợp chỉ có 1 thuộc tính (chỉ màu hoặc chỉ dung lượng)
            logger.info("SKU chỉ có 1 thuộc tính - Chưa hỗ trợ đầy đủ")

            try:
                option = sku_blocks[0].find_element(By.CSS_SELECTOR, '.sku-variable-img-wrap-selected')
                name_selector = '.sku-variable-img-wrap'
            except NoSuchElementException:
                option = sku_blocks[0].find_element(By.CSS_SELECTOR, '.sku-variable-name-selected')
                name_selector = '.sku-variable-name'

            driver.execute_script('arguments[0].click();', option)

            colors_elem = sku_blocks[0].find_elements(By.CSS_SELECTOR, name_selector)
            for color in colors_elem:
                driver.execute_script('arguments[0].click();', color)
                color_name = sku_blocks[0].find_element(By.CSS_SELECTOR, '.sku-prop-content-header .sku-name').text

                sale_p, ori_p, disc = _get_price_info(driver)

                colors.append(color_name)
                capacities.append(None)
                sale_prices.append(sale_p)
                original_prices.append(ori_p)
                discount_percents.append(disc)
                random_sleep(2, 4)

    except Exception as e:
        logger.error(f"Lỗi extract SKUs: {e}")

    logger.info(f"Hoàn thành extract SKUs: {len(colors)} biến thể")
    return colors, capacities, original_prices, sale_prices, discount_percents


# ====================== CRAWL ONE PRODUCT (MAIN) ======================

def crawl_one_product(driver: WebDriver, link: str, prod_id: str) -> Tuple[Optional[str], Optional[str], pd.DataFrame, pd.DataFrame] :
    """
    Crawl chi tiết một sản phẩm: seller, reviews, SKUs.
    """
    logger.info(f"Đang crawl chi tiết sản phẩm: {prod_id} - {link}")

    wait = WebDriverWait(driver, 15)

    try:
        driver.get(link)
        random_sleep(6, 10)

        # Scroll đến phần Reviews + xử lý captcha
        notice_captcha(driver)
        scroll_to_sku_section(driver, wait)

        # Lấy thông tin seller
        seller_name = None
        seller_link = None
        try:
            seller_elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '.seller-name-v2__top [target="_self"]'))
            )
            seller_name = seller_elem.text.strip()
            seller_link = seller_elem.get_attribute('href')
        except Exception as e:
            logger.warning(f"Không lấy được seller: {e}")

        # Extract reviews và skus song song
        with ThreadPoolExecutor(max_workers=2) as executor:
            future_reviews = executor.submit(extract_product_reviews, wait, driver)
            future_skus = executor.submit(extract_product_skus, wait, driver)

            users, times, ratings, colors_cmt, caps_cmt, contents = future_reviews.result()
            colors_sku, caps_sku, ori_prices, sale_prices, percent_sales = future_skus.result()

        # Tạo DataFrame
        df_reviews = pd.DataFrame({
            'id_prod': [prod_id] * len(users),
            'user': users,
            'time': times,
            'rating': ratings,
            'color': colors_cmt,
            'capacity': caps_cmt,
            'content': contents
        })

        df_skus = pd.DataFrame({
            'id_prod': [prod_id] * len(colors_sku),
            'color': colors_sku,
            'capacity': caps_sku,
            'oriPrice': ori_prices,
            'salePrice': sale_prices,
            'percent_sale': percent_sales
        })

        logger.info(f"✅ Hoàn thành crawl {prod_id} | Reviews: {len(df_reviews)} | SKUs: {len(df_skus)}")
        return seller_name, seller_link, df_reviews, df_skus

    except Exception as e:
        logger.error(f"Lỗi crawl sản phẩm {prod_id}: {e}")
        return None, None, pd.DataFrame(), pd.DataFrame()


# ====================== BATCH CRAWLING ======================

def crawl_details_batch(links: List[str], ids: List[str]):
    """
    Crawl chi tiết nhiều sản phẩm theo danh sách links và ids.

    Returns:
        tuple: (list_seller_names, list_seller_links, df_all_reviews, df_all_skus)
    """
    logger.info(f"Bắt đầu crawl chi tiết batch cho {len(links)} sản phẩm")

    driver = create_driver()  # Từ base_crawler.py
    all_sellers = []
    all_seller_links = []
    df_all_reviews = pd.DataFrame()
    df_all_skus = pd.DataFrame()

    try:
        for i, (link, prod_id) in enumerate(zip(links, ids), 1):
            logger.info(f"[{i}/{len(links)}] Đang crawl sản phẩm {prod_id}")

            seller_name, seller_link, df_reviews, df_skus = crawl_one_product(driver, link, prod_id)

            if seller_name is not None:
                all_sellers.append(seller_name)
                all_seller_links.append(seller_link)
                df_all_reviews = pd.concat([df_all_reviews, df_reviews], ignore_index=True)
                df_all_skus = pd.concat([df_all_skus, df_skus], ignore_index=True)
            else:
                # Nếu crawl thất bại, vẫn thêm placeholder để giữ độ dài danh sách
                all_sellers.append("Unknown")
                all_seller_links.append(None)

            # Delay giữa các sản phẩm để tránh bị block
            random_sleep(8, 15)

    except Exception as e:
        logger.error(f"Lỗi nghiêm trọng trong batch crawling: {e}")
    finally:
        driver.quit()
        logger.info("Đã đóng driver")

    logger.info(f"Hoàn thành crawl batch: {len(all_sellers)} sản phẩm")
    return all_sellers, all_seller_links, df_all_reviews, df_all_skus

"""
Transform: Làm sạch và chuẩn hóa dữ liệu
"""

import pandas as pd
import re
from typing import Tuple
from config.color_map import COLOR_MAP
from config.settings import SKUS_CLEAN_CSV, COMMENTS_CLEAN_CSV
from src.utils.logger import logger
from typing import Optional
from datetime import datetime, timedelta


# ====================== TRANSFORM SKUS HELPER ======================

def normalize_color(color: str) -> str:
    """Chuẩn hóa tên màu sắc"""
    if pd.isna(color) or not isinstance(color, str):
        return 'Unknown'
    key = color.lower().strip()
    return COLOR_MAP.get(key, color.strip())


def clean_price(price_str) -> float:
    """Chuyển giá về dạng số (nghìn đồng)"""
    if pd.isna(price_str):
        return 0
    try:
        cleaned = price_str.replace('₫', '').replace('.', '').replace(',', '').strip()
        return int(cleaned) / 1000
    except Exception as e:
        return 0


def clean_discount(discount_str) -> float:
    if pd.isna(discount_str):
        return 0

    try:
        cleaned = discount_str.replace('-', '').replace('%', '').replace(',', '.').strip()
        return float(cleaned) / 100
    except Exception as e:
        return 0

def filling_capacity(name_str) -> int:
    """ Fill từ name của product """
    pattern = r'(\d+)\s*+(gb|tb)'
    match = re.search(pattern, name_str, re.IGNORECASE).group(1)
    if int(match) < 64:
        return  int(match) * 1024
    return match


def clean_capacity(cap):
    match = re.search(r'(\d+)', str(cap))
    if match:
        if int(match.group(1)) < 64:
            return int(match.group(1)) * 1024
        return int(match.group(1))
    return cap


# ====================== TRANSFORM PRODUCTS HELPER ======================

def clean_sold(sold_str) -> int:
    """Xử lý cột sold (ví dụ: 2.3K sold)"""
    if pd.isna(sold_str):
        return 0
    s = str(sold_str).lower().replace('sold', '').strip()
    if 'k' in s:
        try:
            return int(float(s.replace('k', '')) * 1000)
        except Exception as e:
            return 0
    try:
        return int(s)
    except Exception as e:
        return 0


def get_phone_line(name: str) -> str:
    """Xác định dòng sản phẩm (Pro Max, Pro, Plus, Air, Standard)"""
    if not isinstance(name, str):
        return "Standard"

    name_lower = name.lower()

    if 'pro max' in name_lower:
        return 'Pro Max'
    elif 'pro' in name_lower:
        return 'Pro'
    elif 'plus' in name_lower:
        return 'Plus'
    elif 'air' in name_lower:
        return 'Air'
    else:
        return 'Standard'


def short_name(name: str) -> str:
    """Rút gọn tên sản phẩm (iPhone 16 Pro Max → iPhone 16)"""
    match = re.search(r'(iPhone\s+\w+)', name, re.IGNORECASE)
    return match.group(1) if match else name


# ====================== TRANSFORM COMMENTS HELPER ======================

def clean_comment_content(content: str) -> str:
    """Làm sạch nội dung comment"""
    if pd.isna(content) or not isinstance(content, str):
        return ""

    # Xóa emoji và ký tự đặc biệt không cần thiết
    content = re.sub(r'[\U0001F000-\U0001FFFF]', '', content)

    # Thay các ký tự xuống dòng, tab bằng khoảng trắng
    content = re.sub(r'[\n\r\t]+', ' ', content)

    # Xóa khoảng trắng thừa (nhiều khoảng trắng liên tiếp)
    content = re.sub(r'\s+', ' ', content)

    return content.strip()


def clean_time(time_str: str) -> Optional[str]:
    """
    Làm sạch cột time:
    - Chuyển '2025-11-22' → giữ nguyên
    - Chuyển '2 tuần trước', '1 tuần trước', '4 ngày trước' → tính ra ngày thực tế
    """
    if pd.isna(time_str) or not isinstance(time_str, str):
        return None

    time_str = time_str.strip()

    # 1. Nếu đã là định dạng ngày tháng năm → giữ nguyên
    if re.match(r'^\d{4}-\d{2}-\d{2}$', time_str):
        return time_str

    # 2. Xử lý dạng "X tuần trước", "X ngày trước", "X giờ trước"
    try:
        now = datetime.now()

        # Tìm số + đơn vị thời gian
        match = re.search(r'(\d+)\s*(tuần|ngày|giờ|phút|second|week|day|hour|minute)', time_str, re.IGNORECASE)
        if match:
            number = int(match.group(1))
            unit = match.group(2).lower()

            if unit in ['tuần', 'week']:
                delta = timedelta(weeks=number)
            elif unit in ['ngày', 'day']:
                delta = timedelta(days=number)
            elif unit in ['giờ', 'hour']:
                delta = timedelta(hours=number)
            elif unit in ['phút', 'minute']:
                delta = timedelta(minutes=number)
            else:
                delta = timedelta(days=0)

            past_date = now - delta
            return past_date.strftime('%Y-%m-%d')

        # 3. Xử lý một số trường hợp đặc biệt
        if 'tuần trước' in time_str.lower():
            weeks = re.search(r'(\d+)', time_str)
            weeks = int(weeks.group(1)) if weeks else 1
            past_date = now - timedelta(weeks=weeks)
            return past_date.strftime('%Y-%m-%d')

        if 'ngày trước' in time_str.lower():
            days = re.search(r'(\d+)', time_str)
            days = int(days.group(1)) if days else 1
            past_date = now - timedelta(days=days)
            return past_date.strftime('%Y-%m-%d')

    except Exception as e:
        logger.debug(f"Không parse được time: {time_str} - {e}")

    # Nếu không parse được thì trả về None hoặc giữ nguyên
    return None


# ====================== MAIN TRANSFORMATION ======================

def transform_data(df_products: pd.DataFrame, df_skus: pd.DataFrame, df_comments: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Thực hiện toàn bộ quá trình Transform
    """
    logger.info("Bắt đầu Transform dữ liệu...")

    # TODO: Transform Products
    df_prod = df_products.copy()
    df_prod['line'] = df_prod['name'].apply(get_phone_line)

    df_prod['short_name'] = df_prod['name'].apply(short_name)
    df_prod['short_name'] = df_prod['short_name'].apply(lambda x: x
                                                        .replace('Iphone', 'iPhone')
                                                        .replace('iPhone Air', 'iPhone 17')
                                                        )

    # Remove chữ 'e' trong short name
    df_prod['line'] = df_prod['short_name'].apply(lambda x: x.replace('Standard', 'Economy') if x.lower().count('e') else x)
    df_prod['short_name'] = df_prod['short_name'].apply(lambda x: x.replace(x[-1], '') if x.lower().count('e') else x)

    df_prod['sold_clean'] = df_prod['sold'].apply(clean_sold)
    df_prod['brand'] = 'Apple'

    # TODO: Transform SKUs
    """
        Logic xử lý:
        - Chuẩn hóa màu sắc
        
    """
    df_sku = df_skus.copy()
    df_sku['color'] = df_sku['color'].apply(normalize_color)

    # Fill giá trị None từ name của Products
    df_filling = df_sku[['id_prod', 'capacity']].merge(df_prod[['id', 'name']], left_on='id_prod', right_on='id', how='inner')
    df_filling = df_filling.drop('id', axis=1)
    df_filling = df_filling.loc[df_filling['capacity'].isnull()]
    df_filling['capacity'] = df_filling['name'].apply(filling_capacity).astype(str)
    df_sku.loc[df_sku['capacity'].isnull(), 'capacity'] = df_filling['capacity']

    df_sku['capacity']= df_sku['capacity'].apply(clean_capacity)

    df_sku['oriPrice'] = df_sku['oriPrice'].apply(clean_price)
    df_sku['salePrice'] = df_sku['salePrice'].apply(clean_price)

    # TODO: Transform Comments
    df_cmt = df_comments.copy()
    # Loại bỏ các dòng bị trùng lặp
    df_cmt = df_cmt.drop_duplicates()

    # Làm sạch cột content
    df_cmt['content'] = df_cmt['content'].apply(clean_comment_content)

    # Làm sạch cột time
    df_cmt['time'] = df_cmt['time'].apply(clean_time)

    # Làm sạch capacity - fillna và chuẩn hóa color
    df_cmt['color'] = df_cmt['color'].apply(normalize_color)
    df_cmt['capacity'] = df_cmt['capacity'].astype(str).str.strip()
    df_cmt['capacity'] = df_cmt['capacity'].replace(['nan', 'None', ''], None)
    df_cmt['capacity']= df_cmt['capacity'].apply(clean_capacity)

    # Tạo mapping
    capacity_map = (df_sku[df_sku['capacity'].notna()]
                    .groupby('id_prod')['capacity']
                    .first())
    # Fill trực tiếp bằng map
    df_cmt['capacity'] = df_cmt['capacity'].fillna(df_cmt['id_prod'].map(capacity_map)).astype(float)

    # Thêm cột độ dài comment
    df_cmt['content_length'] = df_cmt['content'].str.len()

    from config.settings import PRODUCTS_CLEAN_CSV, SKUS_CLEAN_CSV, COMMENTS_CLEAN_CSV
    df_prod.to_csv(PRODUCTS_CLEAN_CSV, index=False, encoding='utf-8-sig')
    df_sku.to_csv(SKUS_CLEAN_CSV, index=False, encoding='utf-8-sig')
    df_cmt.to_csv(COMMENTS_CLEAN_CSV, index=False, encoding='utf-8-sig')

    logger.info("Transform hoàn tất!")
    return df_prod, df_sku, df_cmt

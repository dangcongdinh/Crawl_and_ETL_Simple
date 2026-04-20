import pandas as pd
from config.settings import (
    PRODUCTS_RAW_CSV,
    SKUS_RAW_CSV,
    COMMENTS_RAW_CSV
)
from src.utils.logger import logger


def load_raw_data():
    """
    Load tất cả dữ liệu thô từ thư mục data/raw/
    """
    logger.info("Đang load dữ liệu thô từ CSV...")

    try:
        df_products = pd.read_csv(PRODUCTS_RAW_CSV, encoding='utf-8-sig')
        df_skus = pd.read_csv(SKUS_RAW_CSV, encoding='utf-8-sig')
        df_comments = pd.read_csv(COMMENTS_RAW_CSV, encoding='utf-8-sig')

        logger.info(f"✅ Load thành công:")
        logger.info(f"   • Products : {len(df_products)} dòng")
        logger.info(f"   • SKUs     : {len(df_skus)} dòng")
        logger.info(f"   • Comments : {len(df_comments)} dòng")

        return df_products, df_skus, df_comments

    except FileNotFoundError as e:
        logger.error(f"❌ Không tìm thấy file dữ liệu: {e}")
        raise
    except Exception as e:
        logger.error(f"❌ Lỗi khi load dữ liệu thô: {e}")
        raise
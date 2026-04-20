"""
run_etl.py - Chạy toàn bộ quy trình ETL
"""

from src.etl.extract import load_raw_data
from src.etl.transform import transform_data
from src.etl.load import load_to_mssql
from src.utils.logger import logger


def main():
    logger.info("=" * 60)
    logger.info("🚀 BẮT ĐẦU QUÁ TRÌNH ETL")
    logger.info("=" * 60)

    try:
        # Extract
        df_products, df_skus, df_comments = load_raw_data()

        # Transform
        df_products_clean, df_skus_clean, df_comments_clean = transform_data(df_products=df_products, df_skus=df_skus, df_comments=df_comments)

        # Load
        load_to_mssql(df_products_clean, df_skus_clean, df_comments_clean)

        logger.info("=" * 60)
        logger.info("✅ HOÀN THÀNH TOÀN BỘ ETL!")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ ETL thất bại: {e}")

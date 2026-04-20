"""
run_crawl.py - File chính để chạy quá trình crawl dữ liệu từ Lazada
"""

import pandas as pd
from src.crawlers.crawl_links import crawl_product_links
from src.crawlers.crawl_details import crawl_details_batch
from src.utils.logger import logger


def main():
    """Chạy toàn bộ quy trình crawl dữ liệu iPhone từ Lazada"""
    logger.info("=" * 60)
    logger.info("🚀 BẮT ĐẦU QUÁ TRÌNH CRAWL DỮ LIỆU IPHONE TỪ LAZADA")
    logger.info("=" * 60)

    try:
        # ==================== BƯỚC 1: CRAWL DANH SÁCH SẢN PHẨM ====================
        logger.info("Bước 1/2: Đang crawl danh sách sản phẩm...")

        df_links = crawl_product_links()

        if df_links.empty:
            logger.error("Không tìm thấy sản phẩm nào. Kết thúc chương trình.")
            return

        logger.info(f"✅ Đã crawl được {len(df_links)} sản phẩm")

        # ==================== BƯỚC 2: CRAWL CHI TIẾT TỪNG SẢN PHẨM ====================
        logger.info("Bước 2/2: Đang crawl chi tiết sản phẩm (reviews + SKUs)...")

        links = df_links['link'].tolist()
        ids = df_links['id'].tolist()

        sellers, seller_links, df_reviews, df_skus = crawl_details_batch(links, ids)

        # Cập nhật thông tin seller vào df_links
        df_links['seller'] = sellers
        df_links['link_seller'] = seller_links

        # ==================== LƯU DỮ LIỆU RAW ====================
        logger.info("Đang lưu dữ liệu thô...")

        df_links.to_csv("data/raw/products_raw.csv", index=False, encoding='utf-8-sig')
        df_reviews.to_csv("data/raw/comments_raw.csv", index=False, encoding='utf-8-sig')
        df_skus.to_csv("data/raw/skus_raw.csv", index=False, encoding='utf-8-sig')

        logger.info("=" * 60)
        logger.info("🎉 HOÀN THÀNH CRAWL TOÀN BỘ!")
        logger.info(f"   • Sản phẩm   : {len(df_links)}")
        logger.info(f"   • Đánh giá   : {len(df_reviews)}")
        logger.info(f"   • Biến thể SKU: {len(df_skus)}")
        logger.info("=" * 60)

        logger.info("Dữ liệu đã được lưu vào thư mục: data/raw/")

    except Exception as e:
        logger.error(f"❌ Lỗi trong quá trình crawl: {e}")
        logger.exception("Chi tiết lỗi:")

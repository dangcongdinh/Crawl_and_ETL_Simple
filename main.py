"""
main.py - File chính chạy toàn bộ pipeline (Crawl + ETL)
"""

import time
from src.utils.logger import logger


def main():
    """
    Hàm chính chạy toàn bộ quy trình:
    1. Crawl dữ liệu từ Lazada
    2. ETL (Extract - Transform - Load) vào SQL Server
    """
    start_time = time.time()

    logger.info("=" * 60)
    logger.info("🚀 BẮT ĐẦU TOÀN BỘ PIPELINE: CRAWL + ETL")
    logger.info("=" * 60)

    try:
        # ==================== BƯỚC 1: CRAWL ====================
        logger.info("\n[1/2] 🔍 Bắt đầu phần CRAWL dữ liệu từ Lazada...")

        from run_crawl import main as run_crawl_main
        run_crawl_main()

        logger.info("✅ Phần Crawl hoàn tất!")

        # ==================== BƯỚC 2: ETL ====================
        logger.info("\n[2/2] 🔄 Bắt đầu phần ETL (Transform & Load)...")

        from run_etl import main as run_etl_main
        run_etl_main()

        # ==================== TÓM TẮT TOÀN BỘ ====================
        elapsed_time = time.time() - start_time
        minutes = int(elapsed_time // 60)
        seconds = int(elapsed_time % 60)

        logger.info("\n" + "=" * 60)
        logger.info("🎉 HOÀN THÀNH TOÀN BỘ PIPELINE CRAWL + ETL!")
        logger.info("=" * 60)
        logger.info(f"⏱️  Tổng thời gian chạy: {minutes} phút {seconds} giây")
        logger.info("📁 Dữ liệu thô đã lưu tại: data/raw/")
        logger.info("📁 Dữ liệu sạch đã lưu tại: data/processed/")
        logger.info("💾 Dữ liệu đã được load vào Microsoft SQL Server")
        logger.info("=" * 60)

    except Exception as e:
        logger.error("\n❌ PIPELINE THẤT BẠI!")
        logger.error(f"Lỗi: {e}")
        logger.exception("Chi tiết traceback:")
        raise


if __name__ == "__main__":
    main()
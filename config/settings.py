from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

# ==================== THƯ MỤC DỮ LIỆU ====================
DATA_DIR = BASE_DIR / "data"

RAW_DIR = DATA_DIR / "raw"           # Dữ liệu vừa crawl về (thô)
PROCESSED_DIR = DATA_DIR / "processed"   # Dữ liệu sau khi làm sạch

# Tạo thư mục nếu chưa có
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ==================== FILE RAW (dữ liệu thô) ====================
PRODUCTS_RAW_CSV = RAW_DIR / "products_raw.csv"
SKUS_RAW_CSV     = RAW_DIR / "skus_raw.csv"
COMMENTS_RAW_CSV = RAW_DIR / "comments_raw.csv"

# ==================== FILE PROCESSED (dữ liệu sạch - optional) ====================
PRODUCTS_CLEAN_CSV = PROCESSED_DIR / "products_clean.csv"
SKUS_CLEAN_CSV     = PROCESSED_DIR / "skus_clean.csv"
COMMENTS_CLEAN_CSV = PROCESSED_DIR / "comments_clean.csv"

# ==================== SELENIUM ====================
SELENIUM = {
    "headless": False,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
    "max_comment_pages": 10,
    "delay_min": 5,
    "delay_max": 12
}

# ==================== LAZADA ====================
LAZADA = {
    "base_url": "https://www.lazada.vn/",
    "search_key": "iPhone",
    "max_pages": 5
}

# ==================== DATABASE ====================
DB_CONFIG = {
    "server": r"DESKTOP-11LL8CV\SQLEXPRESS",
    "database": "Apple_Product",
    "driver": "ODBC Driver 17 for SQL Server",
    "trusted_connection": "yes"
}
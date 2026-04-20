"""
Load: Đưa dữ liệu đã làm sạch vào Microsoft SQL Server
"""

from sqlalchemy import create_engine
import urllib
from config.settings import DB_CONFIG
from src.utils.logger import logger
import pandas as pd
from sqlalchemy import create_engine, NVARCHAR, BIGINT, INTEGER, FLOAT, DATETIME

def get_engine():
    """Tạo kết nối SQLAlchemy với MSSQL"""
    params = urllib.parse.quote_plus(
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"Trusted_Connection=yes;"
    )
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)
    return engine


def load_to_mssql(df_products: pd.DataFrame, df_skus: pd.DataFrame, df_comments: pd.DataFrame):
    """Load dữ liệu vào SQL Server"""
    engine = get_engine()

    logger.info("Đang load dữ liệu vào Microsoft SQL Server...")


    try:
        # TODO: Load Products
        df_products.to_sql(
            name='Products',
            con=engine,
            if_exists='replace',
            index=False,
            chunksize=100,
            method='multi',
            dtype={
                'id': BIGINT,
                'name': NVARCHAR(100),
                'seller': NVARCHAR(50)
            }
        )
        logger.info(f"✅ Đã load {len(df_products)} dòng vào bảng Products")

        # TODO: Load SKUs
        df_skus.to_sql(
            name='SKUs',
            con=engine,
            if_exists='replace',
            index=False,
            chunksize=100,
            method='multi'
        )
        logger.info(f"✅ Đã load {len(df_skus)} dòng vào bảng SKUs")

        # TODO: Load Comments
        df_comments.to_sql(
            name='Comments',
            con=engine,
            if_exists='replace',
            index=False,
            chunksize=100,
            method='multi',
            dtype={
                'id_prod': BIGINT,
                'user': NVARCHAR(100),
                'time': NVARCHAR(50),
                'rating': INTEGER,
                'color': NVARCHAR(100),
                'capacity': NVARCHAR(100),  # Giữ là NVARCHAR vì có thể là text
                'content': NVARCHAR(2000),
                'content_length': INTEGER
            }
        )

        logger.info(f"✅ Đã load {len(df_comments)} dòng vào bảng Comments")

        logger.info("🎉 Load dữ liệu vào database thành công!")

    except Exception as e:
        logger.error(f"❌ Lỗi khi load vào SQL Server: {e}")
        raise
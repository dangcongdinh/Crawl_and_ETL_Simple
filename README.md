# iPhone Lazada Crawler & ETL Pipeline

Dự án này là một pipeline tự động hóa toàn diện nhằm thu thập dữ liệu iPhone từ Lazada, thực hiện các quy trình trích xuất, biến đổi và tải dữ liệu (ETL) để lưu trữ vào Microsoft SQL Server.
## Current Status & Limitations
**Đã hoàn thành tốt:**
* **Modular Architecture:** Cấu trúc dự án rõ ràng, tách biệt giữa crawler, etl, và utils, giúp dễ dàng bảo trì và mở rộng.
* **Full ETL Pipeline:** Quy trình khép kín từ Extract (Lazada) -> Transform (làm sạch dữ liệu) -> Load (SQL Server).
* **Data Cleaning:** Hỗ trợ chuẩn hóa dữ liệu quan trọng như giá tiền, màu sắc, số lượng đã bán (sold), và tên sản phẩm.
* **Kết nối CSDL:** Tích hợp SQLAlchemy và pyodbc để đẩy dữ liệu trực tiếp vào Microsoft SQL Server.
* **Logging:** Hệ thống ghi nhật ký đầy đủ để dễ dàng theo dõi và debug quá trình chạy.

**Những hạn chế hiện tại (chưa hoàn thiện):**
- Selector của Selenium vẫn đang dùng cách cũ → dễ bị hỏng khi Lazada thay đổi giao diện (đặc thù cho thời điểm tháng 4/2026)
- Xử lý captcha chỉ ở mức cơ bản (dừng lại và chờ người dùng nhập tay)
- Crawl theo kiểu tuần tự, chưa tối ưu tốc độ và chưa có cơ chế retry mạnh
- Chưa xử lý tốt trường hợp bị block IP hoặc rate limit từ Lazada
- Một số hàm crawl chi tiết (`extract_product_skus`, `extract_product_reviews`) vẫn phụ thuộc nhiều vào cấu trúc HTML hiện tại của Lazada
- Chưa có unit test và error handling toàn diện

### Công nghệ sử dụng
- Python 3
- Selenium (Web Crawling)
- Pandas (Data Processing)
- SQLAlchemy + pyodbc (Kết nối MSSQL)
- Logging

### Cách chạy
```bash
# Cài đặt thư viện
pip install -r requirements.txt

# Chạy crawl dữ liệu
python run_crawl.py

# Chạy ETL (làm sạch và đưa vào database)
python run_etl.py

# Hoặc chạy full pipeline
python main.py
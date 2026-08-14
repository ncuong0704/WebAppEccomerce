# WebApp E-commerce (Django + MySQL)

Website bán hàng OLTP — bài chuẩn bị môn **Data Engineer**. Hệ thống ghi dữ liệu giao dịch (đặt hàng, cập nhật trạng thái) vào MySQL theo thời gian thực, làm nguồn dữ liệu cho buổi học Data Warehouse.

## Tính năng

- **Trang chủ**: thống kê, sản phẩm nổi bật (sold_quantity cao nhất)
- **Danh sách sản phẩm**: tên, giá, số lượng đã bán, rating, phân trang, tìm kiếm
- **Giỏ hàng & đặt hàng**: guest checkout hoặc đăng nhập
- **Thanh toán mock**: COD / Chuyển khoản
- **Django Admin**: quản lý sản phẩm, đơn hàng, đổi trạng thái

## Yêu cầu hệ thống

- Python 3.11+
- MySQL 8.x
- Git

## Cài đặt

### 1. Clone repository

```bash
git clone https://github.com/<your-username>/WebAppEccomerce.git
cd WebAppEccomerce
```

### 2. Virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Tạo database MySQL

```sql
CREATE DATABASE ecommerce_oltp CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Cấu hình môi trường

```powershell
copy .env.example .env
```

Chỉnh sửa `.env` với thông tin MySQL của bạn:

```
SECRET_KEY=your-secret-key
DEBUG=True
DB_NAME=ecommerce_oltp
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 5. Migrate & seed data

```powershell
python manage.py migrate
python manage.py seed_data
```

### 6. Chạy server

```powershell
python manage.py runserver
```

Truy cập: http://127.0.0.1:8000/

## Tài khoản demo

| Vai trò | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Khách | `customer1` | `customer123` |

Admin panel: http://127.0.0.1:8000/admin/

## Cấu trúc OLTP

| Bảng | Mô tả |
|---|---|
| `Category` | Nhóm sản phẩm |
| `Product` | Sản phẩm (giá, stock, sold_quantity, rating) |
| `Order` | Đơn hàng (guest hoặc user) |
| `OrderItem` | Chi tiết từng dòng đơn |
| `CustomerProfile` | Thông tin mở rộng khách hàng |

### Luồng ghi dữ liệu

1. Khách thêm SP vào giỏ → lưu session (chưa ghi DB)
2. Đặt hàng → INSERT `Order` + `OrderItem`, UPDATE `Product.stock`
3. Admin đổi status `confirmed` → UPDATE `Product.sold_quantity`
4. Admin hủy đơn → hoàn stock, trừ sold nếu đã confirmed

## Chạy tests

```powershell
python manage.py test shop -v 2
```

## Cấu trúc project

```
WebAppEccomerce/
├── config/          # Django settings
├── shop/            # App chính
│   ├── models.py
│   ├── views.py
│   ├── cart.py
│   ├── signals.py
│   └── templates/
├── docs/            # Design spec & plan
├── requirements.txt
└── README.md
```

## License

Bài tập học tập — Data Engineer course.

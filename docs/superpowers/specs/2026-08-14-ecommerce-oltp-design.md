# Web App E-commerce OLTP — Design Spec

**Date:** 2026-08-14  
**Status:** Approved  
**Purpose:** Bài chuẩn bị môn Data Engineer — hiểu hệ thống OLTP (ghi dữ liệu giao dịch hàng ngày) trước khi đồng bộ sang Data Warehouse/Data Lake.

---

## 1. Tổng quan

Xây dựng website bán hàng (e-commerce) đơn giản bằng **Python/Django + MySQL**, chạy local, push mã nguồn lên GitHub kèm README hướng dẫn setup.

### Quyết định đã thống nhất

| Hạng mục | Quyết định |
|---|---|
| Phạm vi | E-commerce đầy đủ: giỏ hàng + đặt hàng + quản lý đơn trong Admin |
| Auth | Guest checkout + đăng ký/đăng nhập |
| Thanh toán | Mock — COD / Chuyển khoản, không tích hợp cổng thật |
| Deploy | Chỉ local, push GitHub + README |
| UI | Bootstrap 5 qua CDN |
| Kiến trúc | Monolith, 1 app `shop` |

### Mục tiêu học tập

- Hiểu cách hệ thống OLTP ghi dữ liệu giao dịch (đặt hàng, đổi trạng thái) vào MySQL theo thời gian thực.
- Luyện Python/Django và kỹ năng triển khai local.
- Tạo nguồn dữ liệu thô (Product, Order, OrderItem) phục vụ buổi học Data Warehouse tiếp theo.

---

## 2. Kiến trúc

```
Browser (Bootstrap 5)
        │ HTTP
        ▼
Django App (shop project)
        │ SQL
        ▼
MySQL 8.x (OLTP)
        ▲
Django Admin (CRUD)
```

### Stack

- Python 3.11+
- Django 5.x
- MySQL 8.x, driver `mysqlclient`
- Bootstrap 5 (CDN)
- Git + GitHub

### Cấu trúc project

```
WebAppEccomerce/
├── manage.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── config/                    # settings, urls, wsgi
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── shop/                      # app chính
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── admin.py
    ├── forms.py
    ├── signals.py             # cập nhật sold_quantity khi đổi status
    ├── templates/
    │   ├── base.html
    │   ├── home.html
    │   ├── product_list.html
    │   ├── product_detail.html
    │   ├── cart.html
    │   ├── checkout.html
    │   ├── order_confirm.html
    │   ├── order_list.html
    │   └── auth/
    │       ├── login.html
    │       └── register.html
    └── management/
        └── commands/
            └── seed_data.py
```

### Nguyên tắc thiết kế OLTP

- Mọi thao tác mua hàng ghi vào MySQL ngay (INSERT/UPDATE).
- Bảng giao dịch có `created_at`, `updated_at`.
- `sold_quantity` cập nhật tự động khi Admin chuyển đơn sang `confirmed`.
- `rating` nhập tay qua Django Admin (v1).

---

## 3. Mô hình dữ liệu

### ER Diagram

```
User ──1:1── CustomerProfile
User ──1:N── Order (nullable user_id cho guest)
Category ──1:N── Product
Order ──1:N── OrderItem ──N:1── Product
```

### Bảng `Category`

| Trường | Kiểu | Mô tả |
|---|---|---|
| id | PK | Auto |
| name | VARCHAR(100) | Tên danh mục |
| slug | VARCHAR(100) | URL-friendly, unique |
| created_at | DATETIME | Thời điểm tạo |

### Bảng `Product`

| Trường | Kiểu | Mô tả |
|---|---|---|
| id | PK | Auto |
| category_id | FK | Liên kết Category |
| name | VARCHAR(200) | Tên sản phẩm |
| slug | VARCHAR(200) | Unique, dùng cho URL |
| description | TEXT | Mô tả |
| price | DECIMAL(12,2) | Giá bán (VNĐ) |
| stock | INT | Tồn kho |
| sold_quantity | INT | Số lượng đã bán (default 0) |
| rating | DECIMAL(2,1) | 0.0–5.0, nhập qua Admin |
| image_url | VARCHAR(500) | URL ảnh placeholder |
| is_active | BOOL | Hiển thị/ẩn |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### Bảng `CustomerProfile`

| Trường | Kiểu | Mô tả |
|---|---|---|
| id | PK | Auto |
| user_id | FK (OneToOne) | Liên kết User |
| phone | VARCHAR(20) | SĐT |
| default_address | TEXT | Địa chỉ mặc định |

### Bảng `Order`

| Trường | Kiểu | Mô tả |
|---|---|---|
| id | PK | Auto |
| order_number | VARCHAR(20) | Unique, VD: ORD-20260814-0001 |
| user_id | FK, nullable | NULL nếu guest |
| guest_name | VARCHAR(200) | Họ tên guest |
| guest_email | VARCHAR(254) | Email guest |
| guest_phone | VARCHAR(20) | SĐT guest |
| shipping_address | TEXT | Địa chỉ giao hàng |
| payment_method | VARCHAR(20) | `cod` hoặc `bank_transfer` |
| status | VARCHAR(20) | pending, confirmed, shipping, delivered, cancelled |
| total_amount | DECIMAL(12,2) | Tổng tiền lúc đặt |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### Bảng `OrderItem`

| Trường | Kiểu | Mô tả |
|---|---|---|
| id | PK | Auto |
| order_id | FK | Liên kết Order |
| product_id | FK | Liên kết Product |
| quantity | INT | Số lượng |
| unit_price | DECIMAL(12,2) | Giá snapshot lúc đặt |
| subtotal | DECIMAL(12,2) | quantity × unit_price |

### Giỏ hàng (Session-based)

Không lưu DB. Cấu trúc session:

```python
request.session['cart'] = {'1': 2, '5': 1}  # product_id: quantity
```

---

## 4. Trang & luồng người dùng

### URL Map

| URL | Trang | Auth |
|---|---|---|
| `/` | Trang chủ | Public |
| `/products/` | Danh sách SP (pagination + search) | Public |
| `/products/<slug>/` | Chi tiết SP | Public |
| `/cart/` | Giỏ hàng | Public |
| `/checkout/` | Thanh toán | Public |
| `/order/<order_number>/` | Xác nhận đơn | Public |
| `/register/` | Đăng ký | Public |
| `/login/` | Đăng nhập | Public |
| `/logout/` | Đăng xuất | Login |
| `/orders/` | Đơn hàng của tôi | Login required |
| `/admin/` | Django Admin | Staff |

### Trang chủ

- Banner giới thiệu shop.
- Thống kê: tổng sản phẩm, tổng đơn hàng.
- Section "Sản phẩm nổi bật": 6 SP có `sold_quantity` cao nhất.
- Link "Xem tất cả sản phẩm".

### Danh sách sản phẩm

- Hiển thị: tên, giá, sold_quantity, rating (sao).
- Phân trang: 12 SP/trang.
- Tìm kiếm: GET `?q=keyword`, giữ query khi chuyển trang.

### Checkout

- Form: họ tên, email, SĐT, địa chỉ, phương thức thanh toán.
- User đăng nhập: auto-fill từ CustomerProfile.
- Guest: nhập tay, validate bắt buộc.
- Submit → tạo Order (status `pending`) + OrderItem, trừ stock, xóa cart session.

### Django Admin

- **Product**: CRUD, filter category, search tên.
- **Category**: CRUD.
- **Order**: list view, đổi status, inline OrderItem.
- **CustomerProfile**: xem/sửa.
- **User**: quản lý staff.

### Luồng cập nhật OLTP

```
Thêm SP vào giỏ        → Session (chưa ghi DB)
Đặt hàng               → INSERT Order + OrderItem, UPDATE stock (-)
Admin: → confirmed     → UPDATE sold_quantity (+)
Admin: → cancelled     → Hoàn stock (+), trừ sold nếu đã confirmed
```

---

## 5. Xử lý lỗi

| Tình huống | Xử lý |
|---|---|
| SP hết hàng | Flash error, không thêm giỏ |
| SL giỏ > stock | Giới hạn SL, flash error |
| Form checkout invalid | Inline validation Bootstrap |
| SP ẩn/xóa còn trong giỏ | Loại bỏ, thông báo |
| Race condition stock | `transaction.atomic()` + lock row |
| `/orders/` chưa login | Redirect `/login/?next=/orders/` |
| Order không tồn tại | HTTP 404 |

### Signal `post_save` trên Order

- Chuyển sang `confirmed`: cộng `sold_quantity` cho từng OrderItem (chỉ một lần).
- `confirmed` → `cancelled`: hoàn stock, trừ sold.
- Tránh double-count bằng cờ/logic kiểm tra status cũ.

---

## 6. Dữ liệu mẫu

Command: `python manage.py seed_data`

### Categories (4)

Áo phông, Áo dài tay, Quần jean, Áo khoác

### Products (~20)

Quần áo giả lập với giá 150k–600k VNĐ, rating 3.5–5.0, stock 30–100.  
Ảnh: `https://placehold.co/400x400?text=<tên SP>`

### Tài khoản

| Vai trò | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Khách | customer1 | customer123 |

### Orders mẫu (~5)

Mix guest + logged-in, status: pending, confirmed, delivered.

---

## 7. README & Git

### README nội dung

1. Mô tả project và mục tiêu OLTP
2. Yêu cầu: Python 3.11+, MySQL 8, Git
3. Hướng dẫn cài đặt (clone, venv, pip, .env, migrate, seed, runserver)
4. Tài khoản demo
5. Mô tả bảng OLTP và luồng ghi dữ liệu
6. Screenshots (optional)

### `.gitignore`

```
__pycache__/
*.pyc
.env
venv/
.vscode/
*.log
db.sqlite3
```

Không commit `.env`. Chỉ commit `.env.example`.

---

## 8. Checklist kiểm thử thủ công

- [ ] Trang chủ hiển thị SP nổi bật
- [ ] Danh sách SP: pagination + search
- [ ] Thêm/sửa/xóa giỏ hàng
- [ ] Guest checkout tạo Order
- [ ] User login checkout gắn user_id
- [ ] Admin đổi status → sold_quantity & stock đúng
- [ ] Admin CRUD sản phẩm

---

## 9. Phạm vi ngoài (YAGNI — không làm v1)

- Tích hợp cổng thanh toán thật (VNPay, MoMo)
- Deploy cloud
- Upload ảnh sản phẩm (dùng URL placeholder)
- Review/rating từ khách hàng
- Email xác nhận đơn
- API REST
- Order status log table (có thể thêm buổi học DWH)

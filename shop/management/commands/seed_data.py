from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from shop.models import Category, Product, CustomerProfile, Order, OrderItem

# Real fashion photography (Unsplash) — portrait crop for lookbook grid
IMG = 'https://images.unsplash.com/{id}?auto=format&fit=crop&w=800&h=1067&q=80'

PRODUCTS = [
    ('Áo phông basic trắng', 'ao-phong', 150000, 4.5, 100, 'photo-1521572163474-6864f9cf17ab'),
    ('Áo phông cổ tròn đen', 'ao-phong', 180000, 4.2, 80, 'photo-1583743814966-8936f5b7be1a'),
    ('Áo phông oversize xám', 'ao-phong', 200000, 4.0, 70, 'photo-1576566588028-4147f3842f27'),
    ('Áo phông họa tiết', 'ao-phong', 220000, 4.3, 60, 'photo-1562157873-818bc0726f68'),
    ('Áo phông vintage', 'ao-phong', 250000, 4.6, 50, 'photo-1503342217505-b0a15ec3261c'),
    ('Áo dài tay sọc kẻ', 'ao-dai-tay', 250000, 4.7, 60, 'photo-1620799140408-edc6dcb6d633'),
    ('Áo dài tay trơn navy', 'ao-dai-tay', 280000, 4.4, 55, 'photo-1618354691373-d851c5c3a990'),
    ('Áo dài tay len mỏng', 'ao-dai-tay', 320000, 4.8, 40, 'photo-1434389677669-e08bb4dd3616'),
    ('Áo dài tay polo', 'ao-dai-tay', 350000, 4.1, 45, 'photo-1586363104862-3a5e2ab60d99'),
    ('Áo dài tay flannel', 'ao-dai-tay', 380000, 4.5, 35, 'photo-1596755094514-f87e34085b2c'),
    ('Quần jean slim fit', 'quan-jean', 450000, 4.3, 50, 'photo-1542272604-787c3835535d'),
    ('Quần jean ống rộng', 'quan-jean', 480000, 4.0, 45, 'photo-1475178626620-a4d074967452'),
    ('Quần jean đen', 'quan-jean', 420000, 4.2, 55, 'photo-1541099649105-f69ad21f3246'),
    ('Quần jean rách gối', 'quan-jean', 500000, 3.8, 30, 'photo-1542272454315-4c01d7abdf4a'),
    ('Quần jean xanh nhạt', 'quan-jean', 460000, 4.4, 40, 'photo-1604176354204-9268737828e4'),
    ('Áo khoác denim', 'ao-khoac', 550000, 4.6, 35, 'photo-1551028719-00167b16eac5'),
    ('Áo khoác gió', 'ao-khoac', 480000, 4.3, 40, 'photo-1544923246-77307dd654cb'),
    ('Áo khoác hoodie', 'ao-khoac', 520000, 4.7, 38, 'photo-1556821840-3a63f95609a7'),
    ('Áo khoác blazer', 'ao-khoac', 600000, 4.5, 25, 'photo-1594938298603-c8148c4dae35'),
    ('Áo khoác bomber', 'ao-khoac', 580000, 4.2, 28, 'photo-1495105787522-5334e3ffa0ef'),
]

CATEGORIES = [
    ('Áo phông', 'ao-phong'),
    ('Áo dài tay', 'ao-dai-tay'),
    ('Quần jean', 'quan-jean'),
    ('Áo khoác', 'ao-khoac'),
]


class Command(BaseCommand):
    help = 'Seed dummy data for e-commerce OLTP demo'

    def handle(self, *args, **options):
        self.stdout.write('Seeding categories...')
        cats = {}
        for name, slug in CATEGORIES:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name})
            cats[slug] = cat

        self.stdout.write('Seeding products...')
        for name, cat_slug, price, rating, stock, photo_id in PRODUCTS:
            slug = slugify(name)
            Product.objects.update_or_create(
                slug=slug,
                defaults={
                    'category': cats[cat_slug],
                    'name': name,
                    'description': f'Mô tả sản phẩm {name}. Chất liệu cotton cao cấp, form chuẩn lookbook.',
                    'price': Decimal(str(price)),
                    'stock': stock,
                    'rating': Decimal(str(rating)),
                    'image_url': IMG.format(id=photo_id),
                    'is_active': True,
                },
            )

        self.stdout.write('Seeding users...')
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@shop.com', 'is_staff': True, 'is_superuser': True},
        )
        if created:
            admin.set_password('admin123')
            admin.save()

        customer, created = User.objects.get_or_create(
            username='customer1',
            defaults={'email': 'customer1@shop.com'},
        )
        if created:
            customer.set_password('customer123')
            customer.save()
            CustomerProfile.objects.create(
                user=customer,
                phone='0901234567',
                default_address='123 Nguyễn Huệ, Q1, TP.HCM',
            )

        self.stdout.write('Seeding sample orders...')
        products = list(Product.objects.all()[:5])
        if products and not Order.objects.exists():
            orders_data = [
                ('ORD-SEED-0001', None, 'Nguyễn Văn A', 'guest@test.com', '0901111111', Order.STATUS_PENDING),
                ('ORD-SEED-0002', customer, '', '', '', Order.STATUS_CONFIRMED),
                ('ORD-SEED-0003', None, 'Trần Thị B', 'b@test.com', '0902222222', Order.STATUS_DELIVERED),
            ]
            for i, (num, user, name, email, phone, status) in enumerate(orders_data):
                product = products[i % len(products)]
                qty = i + 1
                subtotal = product.price * qty
                order = Order.objects.create(
                    order_number=num,
                    user=user,
                    guest_name=name,
                    guest_email=email,
                    guest_phone=phone,
                    shipping_address='123 Test Street, HCM',
                    payment_method=Order.PAYMENT_COD,
                    status=status,
                    total_amount=subtotal,
                )
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=qty,
                    unit_price=product.price,
                    subtotal=subtotal,
                )
                if status == Order.STATUS_CONFIRMED:
                    product.sold_quantity += qty
                    product.stock = max(0, product.stock - qty)
                    product.save()

        self.stdout.write(self.style.SUCCESS('Seed data completed!'))
        self.stdout.write('Admin: admin / admin123')
        self.stdout.write('Customer: customer1 / customer123')

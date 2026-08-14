# E-commerce OLTP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Xây dựng website bán hàng Django + MySQL với giỏ hàng, đặt hàng, Django Admin, và dữ liệu mẫu — phục vụ bài tập Data Source/OLTP.

**Architecture:** Monolith Django project `config` + app `shop`. Session cart, mock payment, guest + authenticated checkout. MySQL OLTP với models Product/Order/OrderItem; signal cập nhật sold_quantity khi Admin đổi status.

**Tech Stack:** Python 3.11+, Django 5.x, mysqlclient, python-decouple, Bootstrap 5 CDN, Django TestCase

**Spec reference:** `docs/superpowers/specs/2026-08-14-ecommerce-oltp-design.md`

---

## File Map

| File | Trách nhiệm |
|---|---|
| `requirements.txt` | Dependencies |
| `.env.example` | DB credentials mẫu |
| `config/settings.py` | Django settings, MySQL, templates, static |
| `config/urls.py` | Root URL routing |
| `shop/models.py` | Category, Product, CustomerProfile, Order, OrderItem |
| `shop/cart.py` | Session cart helpers (get/add/update/remove) |
| `shop/forms.py` | CheckoutForm, RegisterForm |
| `shop/signals.py` | Order status → sold_quantity & stock |
| `shop/views.py` | All page views |
| `shop/urls.py` | App URL patterns |
| `shop/admin.py` | Admin registrations |
| `shop/apps.py` | AppConfig + import signals |
| `shop/tests/test_models.py` | Model unit tests |
| `shop/tests/test_cart.py` | Cart helper tests |
| `shop/tests/test_orders.py` | Checkout & signal tests |
| `shop/tests/test_views.py` | HTTP integration tests |
| `shop/management/commands/seed_data.py` | Dummy data |
| `shop/templates/base.html` | Layout Bootstrap |
| `shop/templates/*.html` | Page templates |
| `README.md` | Setup guide |

---

### Task 1: Project Scaffolding

**Files:**
- Create: `requirements.txt`, `.env.example`, `manage.py` (via django-admin)
- Create: `config/settings.py`, `config/urls.py`, `config/wsgi.py`, `config/asgi.py`

- [ ] **Step 1: Create virtualenv and install dependencies**

Run:
```powershell
cd "c:\Users\HP\Desktop\Data Engineer\WebAppEccomerce"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install django mysqlclient python-decouple
pip freeze > requirements.txt
```

Expected: `requirements.txt` contains Django, mysqlclient, python-decouple.

- [ ] **Step 2: Create Django project**

Run:
```powershell
django-admin startproject config .
```

Expected: `manage.py` and `config/` folder exist.

- [ ] **Step 3: Write requirements.txt**

Create `requirements.txt`:
```
Django>=5.0,<6.0
mysqlclient>=2.2.0
python-decouple>=3.8
```

- [ ] **Step 4: Write .env.example**

Create `.env.example`:
```
SECRET_KEY=change-me-to-a-random-secret-key
DEBUG=True
DB_NAME=ecommerce_oltp
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

- [ ] **Step 5: Configure settings.py**

Replace `config/settings.py` with:

```python
from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='dev-insecure-key-change-in-production')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='127.0.0.1,localhost', cast=Csv())

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'shop',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'shop.context_processors.cart_item_count',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME', default='ecommerce_oltp'),
        'USER': config('DB_USER', default='root'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='127.0.0.1'),
        'PORT': config('DB_PORT', default='3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'vi'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'home'
```

- [ ] **Step 6: Create shop app**

Run:
```powershell
python manage.py startapp shop
mkdir shop\tests
New-Item shop\tests\__init__.py
mkdir shop\templates\auth
mkdir shop\management\commands
New-Item shop\management\__init__.py
New-Item shop\management\commands\__init__.py
```

- [ ] **Step 7: Commit**

```powershell
git add requirements.txt .env.example config/ manage.py shop/
git commit -m "chore: scaffold Django project with MySQL config"
```

---

### Task 2: Data Models

**Files:**
- Create: `shop/models.py`
- Create: `shop/migrations/0001_initial.py` (via makemigrations)

- [ ] **Step 1: Write models.py**

Create `shop/models.py`:

```python
from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    sold_quantity = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0.0)
    image_url = models.URLField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug = base
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)


class CustomerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    default_address = models.TextField(blank=True)

    def __str__(self):
        return f'Profile: {self.user.username}'


class Order(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_SHIPPING = 'shipping'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Chờ xử lý'),
        (STATUS_CONFIRMED, 'Đã xác nhận'),
        (STATUS_SHIPPING, 'Đang giao'),
        (STATUS_DELIVERED, 'Đã giao'),
        (STATUS_CANCELLED, 'Đã hủy'),
    ]

    PAYMENT_COD = 'cod'
    PAYMENT_BANK = 'bank_transfer'

    PAYMENT_CHOICES = [
        (PAYMENT_COD, 'Thanh toán khi nhận hàng (COD)'),
        (PAYMENT_BANK, 'Chuyển khoản ngân hàng'),
    ]

    order_number = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='orders',
    )
    guest_name = models.CharField(max_length=200, blank=True)
    guest_email = models.EmailField(blank=True)
    guest_phone = models.CharField(max_length=20, blank=True)
    shipping_address = models.TextField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default=PAYMENT_COD)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number

    @property
    def customer_name(self):
        if self.user:
            return self.user.get_full_name() or self.user.username
        return self.guest_name


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f'{self.order.order_number} - {self.product.name} x{self.quantity}'
```

- [ ] **Step 2: Create MySQL database**

Run in MySQL client:
```sql
CREATE DATABASE ecommerce_oltp CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Copy `.env.example` to `.env` and fill in DB credentials.

- [ ] **Step 3: Run migrations**

Run:
```powershell
python manage.py makemigrations shop
python manage.py migrate
```

Expected: migrations applied without error.

- [ ] **Step 4: Commit**

```powershell
git add shop/models.py shop/migrations/
git commit -m "feat: add OLTP models Category Product Order OrderItem"
```

---

### Task 3: Model Tests

**Files:**
- Create: `shop/tests/test_models.py`

- [ ] **Step 1: Write failing test**

Create `shop/tests/test_models.py`:

```python
from decimal import Decimal
from django.test import TestCase
from shop.models import Category, Product


class ProductModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Áo phông', slug='ao-phong')

    def test_product_slug_auto_generated(self):
        product = Product.objects.create(
            category=self.category,
            name='Áo phông basic trắng',
            price=Decimal('150000'),
            stock=100,
            rating=Decimal('4.5'),
        )
        self.assertEqual(product.slug, 'ao-phong-basic-trang')

    def test_product_str(self):
        product = Product.objects.create(
            category=self.category,
            name='Áo phông đen',
            slug='ao-phong-den',
            price=Decimal('180000'),
            stock=50,
        )
        self.assertEqual(str(product), 'Áo phông đen')
```

- [ ] **Step 2: Run test**

Run:
```powershell
python manage.py test shop.tests.test_models -v 2
```

Expected: PASS (2 tests)

- [ ] **Step 3: Commit**

```powershell
git add shop/tests/test_models.py
git commit -m "test: add Product model tests"
```

---

### Task 4: Session Cart Helper

**Files:**
- Create: `shop/cart.py`
- Create: `shop/context_processors.py`

- [ ] **Step 1: Write cart.py**

Create `shop/cart.py`:

```python
from decimal import Decimal
from django.shortcuts import get_object_or_404
from .models import Product

CART_SESSION_KEY = 'cart'


def _get_cart(session):
    return session.setdefault(CART_SESSION_KEY, {})


def get_cart_items(session):
    cart = _get_cart(session)
    items = []
    total = Decimal('0')
    invalid_ids = []

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(pk=int(product_id), is_active=True)
        except (Product.DoesNotExist, ValueError):
            invalid_ids.append(product_id)
            continue
        qty = min(int(quantity), product.stock) if product.stock > 0 else 0
        if qty <= 0:
            invalid_ids.append(product_id)
            continue
        subtotal = product.price * qty
        items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
        total += subtotal

    for pid in invalid_ids:
        cart.pop(pid, None)
    session.modified = True
    return items, total


def get_cart_count(session):
    cart = _get_cart(session)
    return sum(int(q) for q in cart.values())


def add_to_cart(session, product_id, quantity=1):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if product.stock <= 0:
        return False, 'Sản phẩm đã hết hàng'
    cart = _get_cart(session)
    pid = str(product_id)
    current = int(cart.get(pid, 0))
    new_qty = current + quantity
    if new_qty > product.stock:
        return False, f'Chỉ còn {product.stock} sản phẩm trong kho'
    cart[pid] = new_qty
    session.modified = True
    return True, 'Đã thêm vào giỏ hàng'


def update_cart_item(session, product_id, quantity):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = _get_cart(session)
    pid = str(product_id)
    if quantity <= 0:
        cart.pop(pid, None)
    elif quantity > product.stock:
        return False, f'Chỉ còn {product.stock} sản phẩm trong kho'
    else:
        cart[pid] = quantity
    session.modified = True
    return True, 'Đã cập nhật giỏ hàng'


def remove_from_cart(session, product_id):
    cart = _get_cart(session)
    cart.pop(str(product_id), None)
    session.modified = True


def clear_cart(session):
    session[CART_SESSION_KEY] = {}
    session.modified = True
```

- [ ] **Step 2: Write context_processors.py**

Create `shop/context_processors.py`:

```python
from .cart import get_cart_count


def cart_item_count(request):
    return {'cart_item_count': get_cart_count(request.session)}
```

- [ ] **Step 3: Write cart test**

Create `shop/tests/test_cart.py`:

```python
from decimal import Decimal
from django.test import TestCase, RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware
from shop.models import Category, Product
from shop.cart import add_to_cart, get_cart_items, get_cart_count, clear_cart


def add_session_to_request(request):
    middleware = SessionMiddleware(lambda r: None)
    middleware.process_request(request)
    request.session.save()


class CartHelperTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.category = Category.objects.create(name='Áo phông', slug='ao-phong')
        self.product = Product.objects.create(
            category=self.category,
            name='Áo phông trắng',
            slug='ao-phong-trang',
            price=Decimal('150000'),
            stock=10,
        )

    def test_add_and_get_cart(self):
        request = self.factory.get('/')
        add_session_to_request(request)
        ok, msg = add_to_cart(request.session, self.product.pk, 2)
        self.assertTrue(ok)
        self.assertEqual(get_cart_count(request.session), 2)
        items, total = get_cart_items(request.session)
        self.assertEqual(len(items), 1)
        self.assertEqual(total, Decimal('300000'))

    def test_cannot_exceed_stock(self):
        request = self.factory.get('/')
        add_session_to_request(request)
        ok, msg = add_to_cart(request.session, self.product.pk, 15)
        self.assertFalse(ok)
        self.assertIn('Chỉ còn', msg)
```

- [ ] **Step 4: Run tests**

Run:
```powershell
python manage.py test shop.tests.test_cart -v 2
```

Expected: PASS (2 tests)

- [ ] **Step 5: Commit**

```powershell
git add shop/cart.py shop/context_processors.py shop/tests/test_cart.py
git commit -m "feat: add session cart helpers with tests"
```

---

### Task 5: Forms

**Files:**
- Create: `shop/forms.py`

- [ ] **Step 1: Write forms.py**

Create `shop/forms.py`:

```python
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order, CustomerProfile


class CheckoutForm(forms.Form):
    guest_name = forms.CharField(max_length=200, label='Họ và tên', widget=forms.TextInput(attrs={'class': 'form-control'}))
    guest_email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    guest_phone = forms.CharField(max_length=20, label='Số điện thoại', widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_address = forms.CharField(label='Địa chỉ giao hàng', widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
    payment_method = forms.ChoiceField(
        label='Phương thức thanh toán',
        choices=Order.PAYMENT_CHOICES,
        widget=forms.RadioSelect,
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user and user.is_authenticated:
            profile = getattr(user, 'profile', None)
            self.fields['guest_name'].initial = user.get_full_name() or user.username
            self.fields['guest_email'].initial = user.email
            if profile:
                self.fields['guest_phone'].initial = profile.phone
                self.fields['shipping_address'].initial = profile.default_address


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            CustomerProfile.objects.create(user=user)
        return user
```

- [ ] **Step 2: Commit**

```powershell
git add shop/forms.py
git commit -m "feat: add CheckoutForm and RegisterForm"
```

---

### Task 6: Order Signals

**Files:**
- Create: `shop/signals.py`
- Modify: `shop/apps.py`

- [ ] **Step 1: Write signals.py**

Create `shop/signals.py`:

```python
from django.db import transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Order, Product


@receiver(pre_save, sender=Order)
def store_previous_status(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._previous_status = Order.objects.get(pk=instance.pk).status
        except Order.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Order)
def handle_order_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, '_previous_status', None)
    current = instance.status
    if previous == current:
        return

    with transaction.atomic():
        if current == Order.STATUS_CONFIRMED and previous != Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') + item.quantity
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') - item.quantity,
                    stock=models.F('stock') + item.quantity,
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_PENDING:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    stock=models.F('stock') + item.quantity,
                )
```

Fix import — add at top of signals.py:
```python
from django.db import models
```

Full corrected `shop/signals.py`:

```python
from django.db import models, transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Order, Product


@receiver(pre_save, sender=Order)
def store_previous_status(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._previous_status = Order.objects.get(pk=instance.pk).status
        except Order.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Order)
def handle_order_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, '_previous_status', None)
    current = instance.status
    if previous == current:
        return

    with transaction.atomic():
        if current == Order.STATUS_CONFIRMED and previous != Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') + item.quantity
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') - item.quantity,
                    stock=models.F('stock') + item.quantity,
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_PENDING:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    stock=models.F('stock') + item.quantity,
                )
```

- [ ] **Step 2: Update apps.py**

Replace `shop/apps.py`:

```python
from django.apps import AppConfig


class ShopConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shop'

    def ready(self):
        import shop.signals  # noqa: F401
```

Update `config/settings.py` INSTALLED_APPS entry:
```python
'shop.apps.ShopConfig',
```
(instead of `'shop'`)

- [ ] **Step 3: Write signal test**

Create `shop/tests/test_orders.py`:

```python
from decimal import Decimal
from django.test import TestCase
from shop.models import Category, Product, Order, OrderItem


class OrderSignalTest(TestCase):
    def setUp(self):
        cat = Category.objects.create(name='Áo phông', slug='ao-phong')
        self.product = Product.objects.create(
            category=cat, name='Áo test', slug='ao-test',
            price=Decimal('100000'), stock=50, sold_quantity=0,
        )
        self.order = Order.objects.create(
            order_number='ORD-TEST-0001',
            guest_name='Guest', guest_email='g@test.com',
            guest_phone='0900000000', shipping_address='HN',
            status=Order.STATUS_PENDING, total_amount=Decimal('200000'),
        )
        OrderItem.objects.create(
            order=self.order, product=self.product,
            quantity=2, unit_price=Decimal('100000'), subtotal=Decimal('200000'),
        )
        Product.objects.filter(pk=self.product.pk).update(stock=48)

    def test_confirmed_increments_sold_quantity(self):
        self.order.status = Order.STATUS_CONFIRMED
        self.order.save()
        self.product.refresh_from_db()
        self.assertEqual(self.product.sold_quantity, 2)

    def test_cancelled_from_pending_restores_stock(self):
        self.order.status = Order.STATUS_CANCELLED
        self.order.save()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 50)
```

- [ ] **Step 4: Run tests**

Run:
```powershell
python manage.py test shop.tests.test_orders -v 2
```

Expected: PASS (2 tests)

- [ ] **Step 5: Commit**

```powershell
git add shop/signals.py shop/apps.py config/settings.py shop/tests/test_orders.py
git commit -m "feat: add order status signals for sold_quantity and stock"
```

---

### Task 7: Views & URLs

**Files:**
- Create: `shop/views.py`, `shop/urls.py`
- Modify: `config/urls.py`

- [ ] **Step 1: Write views.py**

Create `shop/views.py`:

```python
from datetime import datetime
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .cart import add_to_cart, update_cart_item, remove_from_cart, get_cart_items, clear_cart
from .forms import CheckoutForm, RegisterForm
from .models import Product, Order, OrderItem


def home(request):
    hot_products = Product.objects.filter(is_active=True).order_by('-sold_quantity')[:6]
    stats = {
        'product_count': Product.objects.filter(is_active=True).count(),
        'order_count': Order.objects.count(),
    }
    return render(request, 'home.html', {'hot_products': hot_products, 'stats': stats})


def product_list(request):
    q = request.GET.get('q', '').strip()
    products = Product.objects.filter(is_active=True)
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    return render(request, 'product_list.html', {'page_obj': page_obj, 'q': q})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'product_detail.html', {'product': product})


def cart_view(request):
    items, total = get_cart_items(request.session)
    return render(request, 'cart.html', {'items': items, 'total': total})


def cart_add(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        ok, msg = add_to_cart(request.session, product_id, quantity)
        messages.success(request, msg) if ok else messages.error(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


def cart_update(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        ok, msg = update_cart_item(request.session, product_id, quantity)
        messages.success(request, msg) if ok else messages.error(request, msg)
    return redirect('cart')


def cart_remove(request, product_id):
    remove_from_cart(request.session, product_id)
    messages.success(request, 'Đã xóa sản phẩm khỏi giỏ')
    return redirect('cart')


def _generate_order_number():
    today = datetime.now().strftime('%Y%m%d')
    prefix = f'ORD-{today}-'
    last = Order.objects.filter(order_number__startswith=prefix).order_by('-order_number').first()
    if last:
        seq = int(last.order_number.split('-')[-1]) + 1
    else:
        seq = 1
    return f'{prefix}{seq:04d}'


def checkout(request):
    items, total = get_cart_items(request.session)
    if not items:
        messages.warning(request, 'Giỏ hàng trống')
        return redirect('product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        order_number=_generate_order_number(),
                        user=request.user if request.user.is_authenticated else None,
                        guest_name=form.cleaned_data['guest_name'],
                        guest_email=form.cleaned_data['guest_email'],
                        guest_phone=form.cleaned_data['guest_phone'],
                        shipping_address=form.cleaned_data['shipping_address'],
                        payment_method=form.cleaned_data['payment_method'],
                        status=Order.STATUS_PENDING,
                        total_amount=total,
                    )
                    for item in items:
                        product = Product.objects.select_for_update().get(pk=item['product'].pk)
                        if item['quantity'] > product.stock:
                            raise ValueError(f'{product.name} không đủ hàng')
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item['quantity'],
                            unit_price=product.price,
                            subtotal=item['subtotal'],
                        )
                        Product.objects.filter(pk=product.pk).update(
                            stock=F('stock') - item['quantity']
                        )
                clear_cart(request.session)
                messages.success(request, 'Đặt hàng thành công!')
                return redirect('order_detail', order_number=order.order_number)
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = CheckoutForm(user=request.user)

    return render(request, 'checkout.html', {'form': form, 'items': items, 'total': total})


def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'order_confirm.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'order_list.html', {'orders': orders})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký thành công!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'auth/login.html'
```

- [ ] **Step 2: Write shop/urls.py**

Create `shop/urls.py`:

```python
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:product_id>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<str:order_number>/', views.order_detail, name='order_detail'),
    path('orders/', views.order_list, name='order_list'),
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
```

- [ ] **Step 3: Update config/urls.py**

Replace `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shop.urls')),
]
```

- [ ] **Step 4: Commit**

```powershell
git add shop/views.py shop/urls.py config/urls.py
git commit -m "feat: add catalog cart checkout and auth views"
```

---

### Task 8: Django Admin

**Files:**
- Create: `shop/admin.py`

- [ ] **Step 1: Write admin.py**

Create `shop/admin.py`:

```python
from django.contrib import admin
from .models import Category, Product, CustomerProfile, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'unit_price', 'subtotal')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'sold_quantity', 'rating', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone')
    search_fields = ('user__username', 'phone')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'status', 'payment_method', 'total_amount', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('order_number', 'guest_name', 'guest_email')
    inlines = [OrderItemInline]
    readonly_fields = ('order_number', 'total_amount', 'created_at', 'updated_at')
```

- [ ] **Step 2: Create superuser (manual)**

Run:
```powershell
python manage.py createsuperuser
```

Or use seed_data in Task 10.

- [ ] **Step 3: Commit**

```powershell
git add shop/admin.py
git commit -m "feat: configure Django Admin for all models"
```

---

### Task 9: Templates

**Files:**
- Create: all template files under `shop/templates/`

- [ ] **Step 1: Write base.html**

Create `shop/templates/base.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Fashion Shop{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">
        <a class="navbar-brand" href="{% url 'home' %}">Fashion Shop</a>
        <div class="navbar-nav ms-auto align-items-lg-center gap-2">
            <a class="nav-link text-white" href="{% url 'home' %}">Trang chủ</a>
            <a class="nav-link text-white" href="{% url 'product_list' %}">Sản phẩm</a>
            <a class="nav-link text-white" href="{% url 'cart' %}">
                Giỏ hàng {% if cart_item_count %}<span class="badge bg-danger">{{ cart_item_count }}</span>{% endif %}
            </a>
            {% if user.is_authenticated %}
                <a class="nav-link text-white" href="{% url 'order_list' %}">Đơn hàng</a>
                <span class="text-white-50">{{ user.username }}</span>
                <a class="btn btn-outline-light btn-sm" href="{% url 'logout' %}">Đăng xuất</a>
            {% else %}
                <a class="btn btn-outline-light btn-sm" href="{% url 'login' %}">Đăng nhập</a>
                <a class="btn btn-light btn-sm" href="{% url 'register' %}">Đăng ký</a>
            {% endif %}
        </div>
    </div>
</nav>

<div class="container">
    {% for message in messages %}
        <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
            {{ message }}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    {% endfor %}
    {% block content %}{% endblock %}
</div>

<footer class="bg-light text-center py-4 mt-5">
    <div class="container">
        <p class="mb-0 text-muted">&copy; 2026 Fashion Shop — Bài tập OLTP Data Engineer</p>
    </div>
</footer>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
```

- [ ] **Step 2: Write home.html**

Create `shop/templates/home.html`:

```html
{% extends 'base.html' %}
{% block title %}Trang chủ — Fashion Shop{% endblock %}
{% block content %}
<div class="p-5 mb-4 bg-light rounded-3">
    <h1 class="display-5">Chào mừng đến Fashion Shop</h1>
    <p class="lead">Cửa hàng thời trang OLTP — dữ liệu giao dịch được ghi vào MySQL theo thời gian thực.</p>
    <div class="row mt-3">
        <div class="col-md-3"><div class="card text-center"><div class="card-body"><h3>{{ stats.product_count }}</h3><p>Sản phẩm</p></div></div></div>
        <div class="col-md-3"><div class="card text-center"><div class="card-body"><h3>{{ stats.order_count }}</h3><p>Đơn hàng</p></div></div></div>
    </div>
    <a href="{% url 'product_list' %}" class="btn btn-primary mt-3">Xem tất cả sản phẩm</a>
</div>

<h2 class="mb-3">Sản phẩm nổi bật</h2>
<div class="row">
    {% for product in hot_products %}
    <div class="col-md-4 mb-4">
        <div class="card h-100">
            <img src="{{ product.image_url }}" class="card-img-top" alt="{{ product.name }}" style="height:200px;object-fit:cover;">
            <div class="card-body">
                <h5 class="card-title">{{ product.name }}</h5>
                <p class="card-text">{{ product.price|floatformat:0 }} đ · Đã bán: {{ product.sold_quantity }} · ⭐ {{ product.rating }}</p>
                <a href="{% url 'product_detail' product.slug %}" class="btn btn-sm btn-outline-primary">Xem chi tiết</a>
            </div>
        </div>
    </div>
    {% empty %}
    <p>Chưa có sản phẩm. Hãy chạy <code>python manage.py seed_data</code>.</p>
    {% endfor %}
</div>
{% endblock %}
```

- [ ] **Step 3: Write product_list.html**

Create `shop/templates/product_list.html`:

```html
{% extends 'base.html' %}
{% block title %}Sản phẩm — Fashion Shop{% endblock %}
{% block content %}
<h1>Danh sách sản phẩm</h1>
<form method="get" class="row g-2 mb-4">
    <div class="col-auto flex-grow-1">
        <input type="text" name="q" value="{{ q }}" class="form-control" placeholder="Tìm kiếm sản phẩm...">
    </div>
    <div class="col-auto">
        <button type="submit" class="btn btn-primary">Tìm kiếm</button>
    </div>
</form>

<div class="row">
    {% for product in page_obj %}
    <div class="col-md-3 mb-4">
        <div class="card h-100">
            <img src="{{ product.image_url }}" class="card-img-top" alt="{{ product.name }}" style="height:180px;object-fit:cover;">
            <div class="card-body d-flex flex-column">
                <h6 class="card-title">{{ product.name }}</h6>
                <p class="card-text">{{ product.price|floatformat:0 }} đ</p>
                <p class="text-muted small">Đã bán: {{ product.sold_quantity }} · ⭐ {{ product.rating }}</p>
                <a href="{% url 'product_detail' product.slug %}" class="btn btn-sm btn-primary mt-auto">Chi tiết</a>
            </div>
        </div>
    </div>
    {% empty %}
    <p>Không tìm thấy sản phẩm.</p>
    {% endfor %}
</div>

{% if page_obj.has_other_pages %}
<nav>
    <ul class="pagination justify-content-center">
        {% if page_obj.has_previous %}
        <li class="page-item"><a class="page-link" href="?q={{ q }}&page={{ page_obj.previous_page_number }}">Trước</a></li>
        {% endif %}
        <li class="page-item disabled"><span class="page-link">Trang {{ page_obj.number }}/{{ page_obj.paginator.num_pages }}</span></li>
        {% if page_obj.has_next %}
        <li class="page-item"><a class="page-link" href="?q={{ q }}&page={{ page_obj.next_page_number }}">Sau</a></li>
        {% endif %}
    </ul>
</nav>
{% endif %}
{% endblock %}
```

- [ ] **Step 4: Write remaining templates**

Create `shop/templates/product_detail.html`:

```html
{% extends 'base.html' %}
{% block title %}{{ product.name }}{% endblock %}
{% block content %}
<div class="row">
    <div class="col-md-5">
        <img src="{{ product.image_url }}" class="img-fluid rounded" alt="{{ product.name }}">
    </div>
    <div class="col-md-7">
        <h1>{{ product.name }}</h1>
        <p class="fs-4 text-primary">{{ product.price|floatformat:0 }} đ</p>
        <p>⭐ {{ product.rating }} · Đã bán: {{ product.sold_quantity }} · Còn: {{ product.stock }}</p>
        <p>{{ product.description }}</p>
        {% if product.stock > 0 %}
        <form method="post" action="{% url 'cart_add' product.pk %}" class="d-flex gap-2 align-items-center">
            {% csrf_token %}
            <input type="number" name="quantity" value="1" min="1" max="{{ product.stock }}" class="form-control w-auto">
            <button type="submit" class="btn btn-primary">Thêm vào giỏ</button>
        </form>
        {% else %}
        <span class="badge bg-secondary">Hết hàng</span>
        {% endif %}
    </div>
</div>
{% endblock %}
```

Create `shop/templates/cart.html`:

```html
{% extends 'base.html' %}
{% block title %}Giỏ hàng{% endblock %}
{% block content %}
<h1>Giỏ hàng</h1>
{% if items %}
<table class="table">
    <thead><tr><th>Sản phẩm</th><th>Giá</th><th>Số lượng</th><th>Thành tiền</th><th></th></tr></thead>
    <tbody>
    {% for item in items %}
    <tr>
        <td>{{ item.product.name }}</td>
        <td>{{ item.product.price|floatformat:0 }} đ</td>
        <td>
            <form method="post" action="{% url 'cart_update' item.product.pk %}" class="d-flex gap-1">
                {% csrf_token %}
                <input type="number" name="quantity" value="{{ item.quantity }}" min="0" max="{{ item.product.stock }}" class="form-control form-control-sm" style="width:70px">
                <button type="submit" class="btn btn-sm btn-outline-secondary">OK</button>
            </form>
        </td>
        <td>{{ item.subtotal|floatformat:0 }} đ</td>
        <td><a href="{% url 'cart_remove' item.product.pk %}" class="btn btn-sm btn-danger">Xóa</a></td>
    </tr>
    {% endfor %}
    </tbody>
</table>
<p class="fs-5">Tổng cộng: <strong>{{ total|floatformat:0 }} đ</strong></p>
<a href="{% url 'checkout' %}" class="btn btn-primary btn-lg">Thanh toán</a>
{% else %}
<p>Giỏ hàng trống. <a href="{% url 'product_list' %}">Tiếp tục mua sắm</a></p>
{% endif %}
{% endblock %}
```

Create `shop/templates/checkout.html`:

```html
{% extends 'base.html' %}
{% block title %}Thanh toán{% endblock %}
{% block content %}
<h1>Thanh toán</h1>
<div class="row">
    <div class="col-md-7">
        <form method="post">
            {% csrf_token %}
            {% for field in form %}
            <div class="mb-3">
                <label class="form-label">{{ field.label }}</label>
                {{ field }}
                {% if field.errors %}<div class="text-danger">{{ field.errors }}</div>{% endif %}
            </div>
            {% endfor %}
            <button type="submit" class="btn btn-primary btn-lg">Đặt hàng</button>
        </form>
    </div>
    <div class="col-md-5">
        <h5>Đơn hàng</h5>
        <ul class="list-group">
            {% for item in items %}
            <li class="list-group-item d-flex justify-content-between">
                <span>{{ item.product.name }} x{{ item.quantity }}</span>
                <span>{{ item.subtotal|floatformat:0 }} đ</span>
            </li>
            {% endfor %}
            <li class="list-group-item d-flex justify-content-between fw-bold">
                <span>Tổng</span><span>{{ total|floatformat:0 }} đ</span>
            </li>
        </ul>
    </div>
</div>
{% endblock %}
```

Create `shop/templates/order_confirm.html`:

```html
{% extends 'base.html' %}
{% block title %}Đơn hàng {{ order.order_number }}{% endblock %}
{% block content %}
<div class="alert alert-success">
    <h2>Đặt hàng thành công!</h2>
    <p>Mã đơn: <strong>{{ order.order_number }}</strong></p>
    <p>Trạng thái: {{ order.get_status_display }}</p>
    <p>Phương thức TT: {{ order.get_payment_method_display }}</p>
</div>
<table class="table">
    <thead><tr><th>Sản phẩm</th><th>SL</th><th>Đơn giá</th><th>Thành tiền</th></tr></thead>
    <tbody>
    {% for item in order.items.all %}
    <tr>
        <td>{{ item.product.name }}</td>
        <td>{{ item.quantity }}</td>
        <td>{{ item.unit_price|floatformat:0 }} đ</td>
        <td>{{ item.subtotal|floatformat:0 }} đ</td>
    </tr>
    {% endfor %}
    </tbody>
</table>
<p class="fs-5">Tổng: <strong>{{ order.total_amount|floatformat:0 }} đ</strong></p>
<a href="{% url 'product_list' %}" class="btn btn-primary">Tiếp tục mua sắm</a>
{% endblock %}
```

Create `shop/templates/order_list.html`:

```html
{% extends 'base.html' %}
{% block title %}Đơn hàng của tôi{% endblock %}
{% block content %}
<h1>Đơn hàng của tôi</h1>
<table class="table">
    <thead><tr><th>Mã đơn</th><th>Ngày</th><th>Tổng tiền</th><th>Trạng thái</th><th></th></tr></thead>
    <tbody>
    {% for order in orders %}
    <tr>
        <td>{{ order.order_number }}</td>
        <td>{{ order.created_at|date:"d/m/Y H:i" }}</td>
        <td>{{ order.total_amount|floatformat:0 }} đ</td>
        <td>{{ order.get_status_display }}</td>
        <td><a href="{% url 'order_detail' order.order_number %}">Chi tiết</a></td>
    </tr>
    {% empty %}
    <tr><td colspan="5">Chưa có đơn hàng.</td></tr>
    {% endfor %}
    </tbody>
</table>
{% endblock %}
```

Create `shop/templates/auth/login.html`:

```html
{% extends 'base.html' %}
{% block title %}Đăng nhập{% endblock %}
{% block content %}
<h1>Đăng nhập</h1>
<form method="post" class="col-md-6">
    {% csrf_token %}
    {% for field in form %}
    <div class="mb-3">
        <label class="form-label">{{ field.label }}</label>
        <input type="{{ field.field.widget.input_type }}" name="{{ field.name }}" class="form-control" required>
    </div>
    {% endfor %}
    <button type="submit" class="btn btn-primary">Đăng nhập</button>
</form>
<p class="mt-2">Chưa có tài khoản? <a href="{% url 'register' %}">Đăng ký</a></p>
{% endblock %}
```

Create `shop/templates/auth/register.html`:

```html
{% extends 'base.html' %}
{% block title %}Đăng ký{% endblock %}
{% block content %}
<h1>Đăng ký tài khoản</h1>
<form method="post" class="col-md-6">
    {% csrf_token %}
    {% for field in form %}
    <div class="mb-3">
        <label class="form-label">{{ field.label }}</label>
        {{ field }}
        {% if field.errors %}<div class="text-danger">{{ field.errors }}</div>{% endif %}
    </div>
    {% endfor %}
    <button type="submit" class="btn btn-primary">Đăng ký</button>
</form>
{% endblock %}
```

- [ ] **Step 5: Commit**

```powershell
git add shop/templates/
git commit -m "feat: add Bootstrap 5 templates for all pages"
```

---

### Task 10: View Integration Tests

**Files:**
- Create: `shop/tests/test_views.py`

- [ ] **Step 1: Write view tests**

Create `shop/tests/test_views.py`:

```python
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from shop.models import Category, Product


class ProductListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        cat = Category.objects.create(name='Áo phông', slug='ao-phong')
        for i in range(15):
            Product.objects.create(
                category=cat, name=f'Sản phẩm {i}', slug=f'sp-{i}',
                price=Decimal('100000'), stock=10, is_active=True,
            )

    def test_product_list_pagination(self):
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['page_obj'].has_next())

    def test_product_search(self):
        response = self.client.get(reverse('product_list'), {'q': 'Sản phẩm 1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sản phẩm 1')


class HomeViewTest(TestCase):
    def test_home_page(self):
        response = Client().get(reverse('home'))
        self.assertEqual(response.status_code, 200)
```

- [ ] **Step 2: Run all tests**

Run:
```powershell
python manage.py test shop -v 2
```

Expected: All tests PASS

- [ ] **Step 3: Commit**

```powershell
git add shop/tests/test_views.py
git commit -m "test: add view integration tests for home and product list"
```

---

### Task 11: Seed Data Command

**Files:**
- Create: `shop/management/commands/seed_data.py`

- [ ] **Step 1: Write seed_data.py**

Create `shop/management/commands/seed_data.py`:

```python
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from shop.models import Category, Product, CustomerProfile, Order, OrderItem


PRODUCTS = [
    ('Áo phông basic trắng', 'ao-phong', 150000, 4.5, 100),
    ('Áo phông cổ tròn đen', 'ao-phong', 180000, 4.2, 80),
    ('Áo phông oversize xám', 'ao-phong', 200000, 4.0, 70),
    ('Áo phông họa tiết', 'ao-phong', 220000, 4.3, 60),
    ('Áo phông vintage', 'ao-phong', 250000, 4.6, 50),
    ('Áo dài tay sọc kẻ', 'ao-dai-tay', 250000, 4.7, 60),
    ('Áo dài tay trơn navy', 'ao-dai-tay', 280000, 4.4, 55),
    ('Áo dài tay len mỏng', 'ao-dai-tay', 320000, 4.8, 40),
    ('Áo dài tay polo', 'ao-dai-tay', 350000, 4.1, 45),
    ('Áo dài tay flannel', 'ao-dai-tay', 380000, 4.5, 35),
    ('Quần jean slim fit', 'quan-jean', 450000, 4.3, 50),
    ('Quần jean ống rộng', 'quan-jean', 480000, 4.0, 45),
    ('Quần jean đen', 'quan-jean', 420000, 4.2, 55),
    ('Quần jean rách gối', 'quan-jean', 500000, 3.8, 30),
    ('Quần jean xanh nhạt', 'quan-jean', 460000, 4.4, 40),
    ('Áo khoác denim', 'ao-khoac', 550000, 4.6, 35),
    ('Áo khoác gió', 'ao-khoac', 480000, 4.3, 40),
    ('Áo khoác hoodie', 'ao-khoac', 520000, 4.7, 38),
    ('Áo khoác blazer', 'ao-khoac', 600000, 4.5, 25),
    ('Áo khoác bomber', 'ao-khoac', 580000, 4.2, 28),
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
        for name, cat_slug, price, rating, stock in PRODUCTS:
            slug = name.lower().replace(' ', '-')
            Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'category': cats[cat_slug],
                    'name': name,
                    'description': f'Mô tả sản phẩm {name}. Chất liệu cotton cao cấp.',
                    'price': Decimal(str(price)),
                    'stock': stock,
                    'rating': Decimal(str(rating)),
                    'image_url': f'https://placehold.co/400x400?text={name.replace(" ", "+")}',
                    'is_active': True,
                },
            )

        self.stdout.write('Seeding users...')
        admin, created = User.objects.get_or_create(username='admin', defaults={'email': 'admin@shop.com', 'is_staff': True, 'is_superuser': True})
        if created:
            admin.set_password('admin123')
            admin.save()

        customer, created = User.objects.get_or_create(username='customer1', defaults={'email': 'customer1@shop.com'})
        if created:
            customer.set_password('customer123')
            customer.save()
            CustomerProfile.objects.create(user=customer, phone='0901234567', default_address='123 Nguyễn Huệ, Q1, TP.HCM')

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
                    order=order, product=product,
                    quantity=qty, unit_price=product.price, subtotal=subtotal,
                )
                if status == Order.STATUS_CONFIRMED:
                    product.sold_quantity += qty
                    product.stock = max(0, product.stock - qty)
                    product.save()

        self.stdout.write(self.style.SUCCESS('Seed data completed!'))
        self.stdout.write('Admin: admin / admin123')
        self.stdout.write('Customer: customer1 / customer123')
```

- [ ] **Step 2: Run seed**

Run:
```powershell
python manage.py seed_data
```

Expected: "Seed data completed!"

- [ ] **Step 3: Commit**

```powershell
git add shop/management/commands/seed_data.py
git commit -m "feat: add seed_data management command with demo products and orders"
```

---

### Task 12: README & Final Verification

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write README.md**

Create `README.md` with full setup instructions (clone, venv, pip, MySQL create DB, .env, migrate, seed, runserver, demo accounts, OLTP table description, manual test checklist).

- [ ] **Step 2: Manual verification**

Run:
```powershell
python manage.py runserver
```

Verify in browser:
- http://127.0.0.1:8000/ — home with hot products
- http://127.0.0.1:8000/products/?q=phông — search works
- http://127.0.0.1:8000/products/ — pagination (page 2)
- Add to cart → checkout as guest → order created
- Login as customer1 → checkout → order linked to user
- http://127.0.0.1:8000/admin/ — login admin/admin123, change order status to confirmed → sold_quantity updates

- [ ] **Step 3: Run full test suite**

Run:
```powershell
python manage.py test shop -v 2
```

Expected: All PASS

- [ ] **Step 4: Commit and push**

```powershell
git add README.md
git commit -m "docs: add README with setup guide and OLTP description"
git remote add origin https://github.com/<your-username>/WebAppEccomerce.git
git push -u origin master
```

---

## Spec Coverage Checklist

| Spec requirement | Task |
|---|---|
| Django + MySQL | Task 1 |
| Models (Category, Product, Order, OrderItem, CustomerProfile) | Task 2 |
| Home + hot products + stats | Task 7, 9 |
| Product list + pagination + search | Task 7, 9, 10 |
| Product detail + add to cart | Task 7, 9 |
| Session cart | Task 4 |
| Checkout guest + logged-in | Task 5, 7, 9 |
| Mock payment COD/bank_transfer | Task 5, 7 |
| Order confirmation page | Task 7, 9 |
| Order list (login required) | Task 7, 9 |
| Register/Login | Task 5, 7, 9 |
| Django Admin CRUD | Task 8 |
| Order status → sold_quantity signal | Task 6 |
| transaction.atomic checkout | Task 7 |
| seed_data command | Task 11 |
| README + .env.example | Task 1, 12 |
| Tests | Task 3, 4, 6, 10 |

All spec requirements covered. No placeholders.

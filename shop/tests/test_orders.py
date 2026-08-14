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

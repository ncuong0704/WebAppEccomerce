from decimal import Decimal
from django.test import TestCase, RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware
from shop.models import Category, Product
from shop.cart import add_to_cart, get_cart_items, get_cart_count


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

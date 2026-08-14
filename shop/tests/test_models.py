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

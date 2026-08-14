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

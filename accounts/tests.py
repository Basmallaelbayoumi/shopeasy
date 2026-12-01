from django.test import TestCase

from django.contrib.auth import get_user_model
from django.urls import reverse

from catalog.models import Category, Product


class CartLogoutPersistenceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='shopper@example.com',
            password='test-password-123',
            mobile_phone='01012345678',
        )
        self.other_user = get_user_model().objects.create_user(
            email='other@example.com',
            password='other-password-123',
            mobile_phone='01112345678',
        )
        category = Category.objects.create(name='Laptops')
        self.product = Product.objects.create(
            name='Test laptop',
            price='1200.00',
            stock=5,
            category=category,
        )

    def test_cart_is_persisted_separately_for_each_account(self):
        add_url = reverse('cart:cart_add', args=[self.product.pk])
        login_url = reverse('accounts:login')
        logout_url = reverse('accounts:logout')
        cart_url = reverse('cart:cart_detail')

        self.client.login(username=self.user.email, password='test-password-123')
        self.client.post(add_url)
        self.client.post(add_url)
        self.client.post(logout_url)

        self.client.login(username=self.other_user.email, password='other-password-123')
        response = self.client.get(cart_url)
        self.assertNotContains(response, self.product.name)
        self.client.post(add_url)
        self.client.post(logout_url)

        self.client.post(
            login_url,
            {'username': self.user.email, 'password': 'test-password-123'},
        )
        response = self.client.get(cart_url)
        self.assertContains(response, self.product.name)
        self.assertContains(response, '<span>2</span>', html=True)
        self.client.post(logout_url)

        self.client.post(
            login_url,
            {'username': self.other_user.email, 'password': 'other-password-123'},
        )
        response = self.client.get(cart_url)
        self.assertContains(response, '<span>1</span>', html=True)

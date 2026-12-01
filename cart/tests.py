from django.test import TestCase

from django.urls import reverse

from catalog.models import Category, Product


class AnonymousCartTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name='Accessories')
        self.product = Product.objects.create(
            name='Test mouse',
            price='25.00',
            stock=5,
            category=category,
        )

    def test_anonymous_cart_remains_session_based(self):
        self.client.post(reverse('cart:cart_add', args=[self.product.pk]))

        response = self.client.get(reverse('cart:cart_detail'))

        self.assertContains(response, self.product.name)
        self.assertContains(response, '<span>1</span>', html=True)
        self.assertEqual(self.client.session['cart'][str(self.product.pk)]['quantity'], 1)

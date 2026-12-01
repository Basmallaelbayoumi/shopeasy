from django.shortcuts import get_object_or_404, redirect
from django.views.generic import TemplateView, View
from catalog.models import Product
from .cart import Cart


class CartDetailsView(TemplateView):
    template_name = 'cart/cart_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cart'] = Cart(self.request)
        return context


def add_to_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        Cart(request).add(product)

    return redirect('cart:cart_detail')


def remove_from_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        Cart(request).remove(product)

    return redirect('cart:cart_detail')


def clear_cart(request):
    if request.method == 'POST':
        Cart(request).clear()

    return redirect('cart:cart_detail')


class UpdateCartQuantityView(View):
    def post(self, request, product_id, action):
        product = Product.objects.filter(id=product_id).first()
        if product:
            cart = Cart(request)
            if action == 'increase':
                cart.increase(product)
            elif action == 'decrease':
                cart.decrease(product)

        return redirect('cart:cart_detail')
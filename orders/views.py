from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from cart.cart import Cart

from .forms import ShippingForm
from .models import Order, OrderItem


@login_required
def checkout(request):

    cart = Cart(request)

    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart:cart_detail')

    for item in cart:
        if item['quantity'] > item['product'].stock:
            messages.error(
                request,
                f'"{item["product"].name}" only has {item["product"].stock} left in stock. '
                'Please update your cart.',
            )
            return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = ShippingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                for item in cart:
                    product = item['product']
                    product.refresh_from_db()
                    if item['quantity'] > product.stock:
                        messages.error(
                            request,
                            f'"{product.name}" no longer has enough stock. Please update your cart.',
                        )
                        return redirect('cart:cart_detail')

                order = Order.objects.create(
                    customer=request.user,
                    full_name=form.cleaned_data['full_name'],
                    phone=form.cleaned_data['phone'],
                    address_line=form.cleaned_data['address_line'],
                    city=form.cleaned_data['city'],
                    postal_code=form.cleaned_data['postal_code'],
                    total_price=0,
                )

                server_calculated_total = 0
                for item in cart:
                    product = item['product']
                    quantity = item['quantity']
                    line_price = product.price
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        price=line_price,
                        quantity=quantity,
                    )
                    product.stock -= quantity
                    product.save(update_fields=['stock'])
                    server_calculated_total += line_price * quantity

                order.total_price = server_calculated_total
                order.save(update_fields=['total_price'])

                cart.clear()

            messages.success(request, f"Order #{order.short_number} placed successfully!")
            return redirect('orders:order_detail', order_id=order.id)
    else:
        initial = {
            'full_name': request.user.get_full_name(),
            'phone': request.user.mobile_phone,
        }
        form = ShippingForm(initial=initial)

    return render(request, 'orders/checkout.html', {'form': form, 'cart': cart})


@login_required
def order_history(request):
    orders = Order.objects.filter(customer=request.user).prefetch_related('items')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    """A customer may only open their own orders."""
    order = get_object_or_404(Order, id=order_id)
    if order.customer_id != request.user.id:
        raise Http404("Order not found.")
    return render(request, 'orders/order_detail.html', {'order': order})

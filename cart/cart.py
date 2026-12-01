from decimal import Decimal

from django.conf import settings

from catalog.models import Product
from .models import CartItem, UserCart


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.user = request.user if request.user.is_authenticated else None
        if self.user is None:
            cart = self.session.get(settings.CART_SESSION_ID)
            if cart is None:
                cart = self.session[settings.CART_SESSION_ID] = {}
            self.cart = cart
        else:
            self.cart = None

    def _get_user_cart(self, create=False):
        if self.user is None:
            return None
        if create:
            user_cart, _ = UserCart.objects.get_or_create(user=self.user)
            return user_cart
        return UserCart.objects.filter(user=self.user).first()

    def save(self):
        if self.user is not None:
            return
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1):
        """Add a product to the cart, or increase its quantity.
        Quantity is always capped at available stock."""
        if self.user is not None:
            user_cart = self._get_user_cart(create=True)
            item, _ = CartItem.objects.get_or_create(
                cart=user_cart,
                product=product,
                defaults={'quantity': 0},
            )
            item.quantity = min(item.quantity + quantity, product.stock)
            if item.quantity:
                item.save(update_fields=['quantity'])
            else:
                item.delete()
            return

        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0}

        new_quantity = self.cart[product_id]['quantity'] + quantity
        self.cart[product_id]['quantity'] = min(new_quantity, product.stock)
        self.save()

    def set_quantity(self, product, quantity):
        """Set an exact quantity for a product, capped at stock and
        floored at 1 (use remove() to delete an item)."""
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is None:
                return
            item = user_cart.items.filter(product=product).first()
            if item is not None:
                item.quantity = min(max(quantity, 1), product.stock)
                if item.quantity:
                    item.save(update_fields=['quantity'])
                else:
                    item.delete()
            return

        product_id = str(product.id)
        quantity = max(1, min(quantity, product.stock))
        if product_id in self.cart:
            self.cart[product_id]['quantity'] = quantity
            self.save()

    def increase(self, product):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is None:
                return
            item = user_cart.items.filter(product=product).first()
            if item is not None and item.quantity < product.stock:
                item.quantity += 1
                item.save(update_fields=['quantity'])
            return

        product_id = str(product.id)
        if product_id in self.cart:
            current = self.cart[product_id]['quantity']
            self.cart[product_id]['quantity'] = min(current + 1, product.stock)
            self.save()

    def decrease(self, product):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is None:
                return
            item = user_cart.items.filter(product=product).first()
            if item is not None:
                if item.quantity <= 1:
                    item.delete()
                else:
                    item.quantity -= 1
                    item.save(update_fields=['quantity'])
            return

        product_id = str(product.id)
        if product_id in self.cart:
            current = self.cart[product_id]['quantity']
            if current <= 1:
                self.remove(product)
            else:
                self.cart[product_id]['quantity'] = current - 1
                self.save()

    def remove(self, product):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is not None:
                user_cart.items.filter(product=product).delete()
            return

        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is not None:
                user_cart.items.all().delete()
            return

        self.session[settings.CART_SESSION_ID] = {}
        self.save()

    def __iter__(self):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is None:
                return
            for item in user_cart.items.select_related('product'):
                yield {
                    'product': item.product,
                    'quantity': item.quantity,
                    'subtotal': item.product.price * item.quantity,
                }
            return

        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        products_map = {str(p.id): p for p in products}

        for product_id, item in self.cart.items():
            product = products_map.get(product_id)
            if not product:
                continue
            quantity = item['quantity']
            yield {
                'product': product,
                'quantity': quantity,
                'subtotal': product.price * quantity,
            }

    def __len__(self):
        if self.user is not None:
            user_cart = self._get_user_cart()
            if user_cart is None:
                return 0
            return sum(user_cart.items.values_list('quantity', flat=True))
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        total = Decimal('0.00')
        for item in self:
            total += item['subtotal']
        return total

    def get_items(self):
        return list(self)

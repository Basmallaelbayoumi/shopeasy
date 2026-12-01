# E-Commerce Web Application (Django, MVT)

A full-stack e-commerce web app built with Django using the MVT
architecture. Customers can browse, search, and filter products, manage a
session-based shopping cart, check out, and view their order history.
Administrators manage categories, products, and orders through Django Admin.

## Apps

| App        | Responsibility                                                |
|------------|-----------------------------------------------------------------|
| `accounts` | Custom email-based user model, registration, login, profile     |
| `catalog`  | Category & Product models, product listing, search/filter/sort  |
| `cart`     | Session-based shopping cart                                     |
| `orders`   | Checkout, Order / OrderItem models, order history & detail      |

## Requirements

- Python 3.10+
- pip

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create an admin account
python manage.py createsuperuser

# 5. Run the development server
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` for the storefront and
`http://127.0.0.1:8000/admin/` for Django Admin.

## Key features implemented

**Authentication**
- Registration requires first name, last name, email (unique), password +
  confirmation, and an Egyptian mobile phone number (validated with a regex,
  e.g. `01012345678`).
- Login/logout using email + password (custom `AUTH_USER_MODEL`).
- Profile page requires authentication.
- `checkout` and `order history/detail` are protected with `@login_required`
  and redirect anonymous users to the login page.

**Categories & Products**
- Managed entirely through Django Admin (`/admin/`).
- Deleting a category that still has products raises `ProtectedError`
  (`on_delete=PROTECT`) and is caught with a friendly admin message.
- Customers only ever see products where `is_active=True`.

**Search & filtering** (`/?q=&category=&min_price=&max_price=&sort=`)
- Search by name/description, filter by category and price range, sort by
  price or name, and a friendly "No products match" message when a search
  returns nothing.

**Shopping cart**
- Logged-in customers have a database-backed cart tied to their account, so
  each account keeps its own cart across logouts and devices. Anonymous carts
  remain session-based (see `cart/cart.py`).
- Add / increase / decrease / remove / clear, with subtotal and total
  calculated from live product prices, and quantity always capped at the
  product's current stock.

**Checkout**
- Only reachable by authenticated users.
- Re-validates stock, calculates the total **server-side** (never trusts a
  client-supplied price), creates `Order` + `OrderItem` records inside a
  DB transaction, decrements product stock, clears the cart, then redirects
  to an order confirmation page.

**Orders**
- Order history and detail pages are scoped to `request.user`; visiting
  another customer's order URL returns `404`.

## Sample data

To quickly populate the catalog for testing:

```bash
python manage.py shell
```

```python
from catalog.models import Category, Product
electronics = Category.objects.create(name="Electronics")
Product.objects.create(
    name="Wireless Mouse", description="Ergonomic wireless mouse",
    price=15.99, stock=50, category=electronics, is_active=True,
)
```

## Project structure

```
ecommerce/
├── manage.py
├── requirements.txt
├── ecommerce_project/     # settings, root urls
├── accounts/               # custom user, auth views/forms
├── catalog/                 # Category, Product, listing & search
├── cart/                    # session cart
├── orders/                  # checkout, Order, OrderItem
├── templates/                # all HTML templates (shared base.html)
└── static/css/style.css     # styling
```

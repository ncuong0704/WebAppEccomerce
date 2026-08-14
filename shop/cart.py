from decimal import Decimal
from django.shortcuts import get_object_or_404
from .models import Product

CART_SESSION_KEY = 'cart'


def _get_cart(session):
    return session.setdefault(CART_SESSION_KEY, {})


def get_cart_items(session):
    cart = _get_cart(session)
    items = []
    total = Decimal('0')
    invalid_ids = []

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(pk=int(product_id), is_active=True)
        except (Product.DoesNotExist, ValueError):
            invalid_ids.append(product_id)
            continue
        qty = min(int(quantity), product.stock) if product.stock > 0 else 0
        if qty <= 0:
            invalid_ids.append(product_id)
            continue
        subtotal = product.price * qty
        items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
        total += subtotal

    for pid in invalid_ids:
        cart.pop(pid, None)
    session.modified = True
    return items, total


def get_cart_count(session):
    cart = _get_cart(session)
    return sum(int(q) for q in cart.values())


def add_to_cart(session, product_id, quantity=1):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if product.stock <= 0:
        return False, 'Sản phẩm đã hết hàng'
    cart = _get_cart(session)
    pid = str(product_id)
    current = int(cart.get(pid, 0))
    new_qty = current + quantity
    if new_qty > product.stock:
        return False, f'Chỉ còn {product.stock} sản phẩm trong kho'
    cart[pid] = new_qty
    session.modified = True
    return True, 'Đã thêm vào giỏ hàng'


def update_cart_item(session, product_id, quantity):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = _get_cart(session)
    pid = str(product_id)
    if quantity <= 0:
        cart.pop(pid, None)
    elif quantity > product.stock:
        return False, f'Chỉ còn {product.stock} sản phẩm trong kho'
    else:
        cart[pid] = quantity
    session.modified = True
    return True, 'Đã cập nhật giỏ hàng'


def remove_from_cart(session, product_id):
    cart = _get_cart(session)
    cart.pop(str(product_id), None)
    session.modified = True


def clear_cart(session):
    session[CART_SESSION_KEY] = {}
    session.modified = True

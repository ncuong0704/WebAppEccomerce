from .cart import get_cart_count


def cart_item_count(request):
    return {'cart_item_count': get_cart_count(request.session)}

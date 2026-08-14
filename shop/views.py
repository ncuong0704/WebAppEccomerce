from datetime import datetime
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import render, redirect, get_object_or_404

from .cart import add_to_cart, update_cart_item, remove_from_cart, get_cart_items, clear_cart
from .forms import CheckoutForm, RegisterForm
from .models import Product, Order, OrderItem


def home(request):
    hot_products = Product.objects.filter(is_active=True).order_by('-sold_quantity')[:6]
    stats = {
        'product_count': Product.objects.filter(is_active=True).count(),
        'order_count': Order.objects.count(),
    }
    return render(request, 'home.html', {'hot_products': hot_products, 'stats': stats})


def product_list(request):
    q = request.GET.get('q', '').strip()
    products = Product.objects.filter(is_active=True)
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    return render(request, 'product_list.html', {'page_obj': page_obj, 'q': q})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'product_detail.html', {'product': product})


def cart_view(request):
    items, total = get_cart_items(request.session)
    return render(request, 'cart.html', {'items': items, 'total': total})


def cart_add(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        ok, msg = add_to_cart(request.session, product_id, quantity)
        if ok:
            messages.success(request, msg)
        else:
            messages.error(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


def cart_update(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        ok, msg = update_cart_item(request.session, product_id, quantity)
        if ok:
            messages.success(request, msg)
        else:
            messages.error(request, msg)
    return redirect('cart')


def cart_remove(request, product_id):
    remove_from_cart(request.session, product_id)
    messages.success(request, 'Đã xóa sản phẩm khỏi giỏ')
    return redirect('cart')


def _generate_order_number():
    today = datetime.now().strftime('%Y%m%d')
    prefix = f'ORD-{today}-'
    last = Order.objects.filter(order_number__startswith=prefix).order_by('-order_number').first()
    if last:
        seq = int(last.order_number.split('-')[-1]) + 1
    else:
        seq = 1
    return f'{prefix}{seq:04d}'


def checkout(request):
    items, total = get_cart_items(request.session)
    if not items:
        messages.warning(request, 'Giỏ hàng trống')
        return redirect('product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        order_number=_generate_order_number(),
                        user=request.user if request.user.is_authenticated else None,
                        guest_name=form.cleaned_data['guest_name'],
                        guest_email=form.cleaned_data['guest_email'],
                        guest_phone=form.cleaned_data['guest_phone'],
                        shipping_address=form.cleaned_data['shipping_address'],
                        payment_method=form.cleaned_data['payment_method'],
                        status=Order.STATUS_PENDING,
                        total_amount=total,
                    )
                    for item in items:
                        product = Product.objects.select_for_update().get(pk=item['product'].pk)
                        if item['quantity'] > product.stock:
                            raise ValueError(f'{product.name} không đủ hàng')
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item['quantity'],
                            unit_price=product.price,
                            subtotal=item['subtotal'],
                        )
                        Product.objects.filter(pk=product.pk).update(
                            stock=F('stock') - item['quantity']
                        )
                clear_cart(request.session)
                messages.success(request, 'Đặt hàng thành công!')
                return redirect('order_detail', order_number=order.order_number)
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = CheckoutForm(user=request.user)

    return render(request, 'checkout.html', {'form': form, 'items': items, 'total': total})


def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'order_confirm.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'order_list.html', {'orders': orders})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký thành công!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'auth/login.html'

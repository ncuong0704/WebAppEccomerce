from django.db import models, transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Order, Product


@receiver(pre_save, sender=Order)
def store_previous_status(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._previous_status = Order.objects.get(pk=instance.pk).status
        except Order.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Order)
def handle_order_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, '_previous_status', None)
    current = instance.status
    if previous == current:
        return

    with transaction.atomic():
        if current == Order.STATUS_CONFIRMED and previous != Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') + item.quantity
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_CONFIRMED:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    sold_quantity=models.F('sold_quantity') - item.quantity,
                    stock=models.F('stock') + item.quantity,
                )
        elif current == Order.STATUS_CANCELLED and previous == Order.STATUS_PENDING:
            for item in instance.items.select_related('product'):
                Product.objects.filter(pk=item.product_id).update(
                    stock=models.F('stock') + item.quantity,
                )

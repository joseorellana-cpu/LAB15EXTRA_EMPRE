"""TUS pedidos (tarea 2). El servidor decide el precio; cada pedido es solo de su dueño."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Order, OrderItem, Product
from shop.serializers import order_dict

MAX_QUANTITY = 20


def _clean_items(raw):
    """Devuelve [(product_id, quantity), ...] o lanza ValidationError. Solo se leen id y cantidad."""
    if not isinstance(raw, list) or not raw:
        raise ValidationError({"items": "debe ser una lista no vacía de {product, quantity}"})
    items = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValidationError({"items": f"el ítem {i} no es un objeto"})
        product_id, quantity = item.get("product"), item.get("quantity")
        # bool es subclase de int: True no es una cantidad válida.
        if not isinstance(product_id, int) or isinstance(product_id, bool):
            raise ValidationError({"items": f"el ítem {i} necesita un id de producto entero"})
        if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= MAX_QUANTITY:
            raise ValidationError({"items": f"la cantidad del ítem {i} debe ser un entero entre 1 y {MAX_QUANTITY}"})
        items.append((product_id, quantity))
    return items


class OrderListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(owner=request.user).prefetch_related("items").order_by("id")
        return Response([order_dict(o) for o in orders])

    def post(self, request):
        # El cliente solo aporta id y cantidad: cualquier "price" o "total" que mande se ignora.
        items = _clean_items(request.data.get("items"))
        with transaction.atomic():
            order = Order.objects.create(owner=request.user)
            total = Decimal("0")
            for product_id, quantity in items:
                product = Product.objects.select_for_update().filter(pk=product_id, is_active=True).first()
                if product is None:
                    raise ValidationError({"items": f"el producto {product_id} no existe o no está a la venta"})
                if product.stock < quantity:
                    raise ValidationError({"items": f"no hay stock suficiente de «{product.name}»"})
                unit_price = product.price
                OrderItem.objects.create(order=order, product=product, quantity=quantity, unit_price=unit_price)
                product.stock -= quantity
                product.save(update_fields=["stock"])
                total += unit_price * quantity
            order.total = total
            order.save(update_fields=["total"])
        return Response(order_dict(order), status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        # Un pedido ajeno responde igual que uno inexistente (404): no se revela que existe.
        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, owner=request.user)
        return Response(order_dict(order))

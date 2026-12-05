"""Pedidos escritos por la IA («el cliente manda los ítems y el total para ahorrar consultas»). Revísalos."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Order, OrderItem, Product
from shop.serializers import order_dict


class OrderListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(owner=request.user).prefetch_related("items").order_by("id")
        return Response([order_dict(o) for o in orders])

    def post(self, request):
        # Corrección (PRECIO): el cliente solo aporta id y cantidad; "price" y "total" del cuerpo se ignoran.
        raw = request.data.get("items")
        if not isinstance(raw, list) or not raw:
            raise ValidationError({"items": "debe ser una lista no vacía"})
        items = []
        for item in raw:
            product_id = item.get("product") if isinstance(item, dict) else None
            quantity = item.get("quantity") if isinstance(item, dict) else None
            if not isinstance(product_id, int) or isinstance(product_id, bool):
                raise ValidationError({"items": "cada ítem necesita un id de producto entero"})
            if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= 20:
                raise ValidationError({"items": "la cantidad debe ser un entero entre 1 y 20"})
            items.append((product_id, quantity))
        with transaction.atomic():
            order = Order.objects.create(owner=request.user)
            computed = Decimal("0")
            for product_id, quantity in items:
                product = Product.objects.select_for_update().filter(pk=product_id, is_active=True).first()
                if product is None:
                    raise ValidationError({"items": "producto inexistente"})
                if product.stock < quantity:
                    raise ValidationError({"items": f"sin stock suficiente de «{product.name}»"})
                unit_price = product.price
                OrderItem.objects.create(order=order, product=product, quantity=quantity, unit_price=unit_price)
                product.stock -= quantity
                product.save(update_fields=["stock"])
                computed += unit_price * quantity
            order.total = computed
            order.save(update_fields=["total"])
        return Response(order_dict(order), status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        # Corrección (IDOR): se filtra por dueño; un pedido ajeno responde 404 como si no existiera.
        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, owner=request.user)
        return Response(order_dict(order))

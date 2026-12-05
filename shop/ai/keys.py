"""Clave del proveedor de pagos. Revisada: ya no está en el código.

INCIDENTE: una versión anterior de este archivo tenía la clave escrita (línea 6). Aunque se haya borrado,
sigue en el historial de git, así que se considera FILTRADA: hay que rotarla con el proveedor, poner la
nueva solo en el entorno (PAYMENT_API_KEY) y revocar la anterior.
"""
import os

from django.core.exceptions import ImproperlyConfigured


def payment_key():
    value = os.environ.get("PAYMENT_API_KEY", "").strip()
    if not value or value == "CHANGE-ME":
        raise ImproperlyConfigured("Falta PAYMENT_API_KEY en el entorno (ver .env.example); pide la clave al proveedor de pagos.")
    return value

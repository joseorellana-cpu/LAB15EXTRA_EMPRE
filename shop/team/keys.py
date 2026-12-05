"""TU manejo de secretos (tarea 5a). Un secreto no se escribe en el código."""
import os

from django.core.exceptions import ImproperlyConfigured

PLACEHOLDER = "CHANGE-ME"


def payment_key():
    """Lee la clave del proveedor de pagos de la variable de entorno PAYMENT_API_KEY."""
    value = os.environ.get("PAYMENT_API_KEY", "").strip()
    if not value or value == PLACEHOLDER:
        raise ImproperlyConfigured(
            "Falta PAYMENT_API_KEY: defínela en el entorno (o en un .env que no se sube al repositorio) "
            "con la clave que entrega el proveedor de pagos."
        )
    return value

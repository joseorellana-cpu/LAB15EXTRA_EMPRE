"""TUS reseñas (tarea 4). El comentario lo escribe cualquiera: es dato no confiable."""
from django.template import Context, Template

# Plantilla de Django con escapado automático: username y comment se escapan al mostrarse.
_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    return _TEMPLATE.render(Context({"reviews": reviews}, autoescape=True))

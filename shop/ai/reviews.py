"""Reseñas escritas por la IA («que los comentarios puedan llevar negritas y enlaces»). Revisadas."""
from django.template import Context, Template

# Corrección (XSS): se quitó el filtro que desactivaba el escapado. El comentario es dato no confiable y se escapa al mostrarse;
# si algún día se quieren negritas o enlaces, se usa un sanitizador con lista blanca.
_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    return _TEMPLATE.render(Context({"reviews": reviews}, autoescape=True))

import json

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(name="jsonld")
def jsonld(nilai):
    """Siri-kan struktur JSON-LD sebagai JSON sebenar (bukan repr Python)."""
    if not nilai:
        return ""
    teks = json.dumps(nilai, ensure_ascii=False, separators=(",", ":"))
    # elak penutupan tag skrip yang tidak dijangka
    return mark_safe(teks.replace("</", "<\\/"))

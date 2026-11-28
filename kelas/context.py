from django.conf import settings
from django.utils import timezone


def site_context(request):
    from .models import Sesi

    sesi_seterusnya = (
        Sesi.objects.filter(aktif=True, mula__gte=timezone.now())
        .select_related("kursus")
        .order_by("mula")
        .first()
    )
    return {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_URL": settings.SITE_URL,
        "TRAINER": settings.TRAINER_NAME,
        "WHATSAPP": settings.WHATSAPP,
        "sesi_global": sesi_seterusnya,
        "hari_ini": timezone.localdate(),
    }

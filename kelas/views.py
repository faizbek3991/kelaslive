import json
from datetime import datetime

from django.conf import settings
from django.db.models import Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


def tanpa_csrf(view):
    """Dalam mod demo, luluskan CSRF (proksi pratonton membuang cookie). Produksi: CSRF penuh."""
    return csrf_exempt(view) if getattr(settings, "DEMO_MODE", False) else view

from . import seo
from .models import Kupon, Kursus, Langgan, SenaraiTunggu, Sesi, Soalan, Tempahan, Testimoni

# --------------------------------------------------------------------------- #
#  Halaman awam
# --------------------------------------------------------------------------- #


def utama(request):
    kursus_list = Kursus.objects.filter(aktif=True).prefetch_related("sesi")
    sesi_list = (
        Sesi.objects.filter(aktif=True, mula__gte=timezone.now())
        .select_related("kursus")
        .order_by("mula")[:6]
    )
    soalan = Soalan.objects.all()[:8]
    konteks = {
        "kursus_list": kursus_list,
        "sesi_list": sesi_list,
        "testimoni": Testimoni.objects.all()[:6],
        "soalan": soalan,
        "jumlah_peserta": 1840 + Tempahan.objects.filter(status=Tempahan.SAH)
        .exclude(nama__startswith="Peserta Demo").count(),
        "jsonld": seo.graf(
            seo.ringkasan_syarikat(),
            seo.ringkasan_pengajar(),
            seo.laman_web(),
            seo.faq(soalan),
            seo.breadcrumb([("Utama", "/")]),
            *[seo.kursus(k) for k in kursus_list],
        ),
        "meta": {
            "tajuk": "KelasLive — Kelas Live Excel, Data & AI dalam Bahasa Melayu",
            "huraian": (
                "Kelas live kecil (maks 30 orang) untuk Excel, SQL, Power BI dan AI. "
                "Bahasa Melayu, rakaman seumur hidup, sijil digital. Tempah tempat anda dalam 30 saat."
            ),
            "imej": f"{settings.SITE_URL}/static/img/og-utama.png",
            "url": f"{settings.SITE_URL}/",
        },
    }
    return render(request, "kelas/utama.html", konteks)


def jadual(request):
    q = request.GET.get("q", "").strip()
    level = request.GET.get("level", "")
    sesi_qs = (
        Sesi.objects.filter(aktif=True, mula__gte=timezone.now())
        .select_related("kursus")
        .order_by("mula")
    )
    if q:
        sesi_qs = sesi_qs.filter(Q(kursus__tajuk__icontains=q) | Q(kod__icontains=q))
    if level:
        sesi_qs = sesi_qs.filter(kursus__level__iexact=level)
    konteks = {
        "sesi_list": sesi_qs,
        "q": q,
        "level": level,
        "level_list": ["Pemula", "Pertengahan", "Lanjutan"],
        "jsonld": seo.graf(
            seo.ringkasan_syarikat(),
            seo.breadcrumb([("Utama", "/"), ("Jadual Kelas", "/jadual/")]),
            {
                "@type": "ItemList",
                "name": "Jadual kelas live akan datang",
                "numberOfItems": sesi_qs.count(),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "url": f"{settings.SITE_URL}{s.kursus.get_absolute_url()}#sesi-{s.id}",
                        "name": f"{s.kursus.tajuk} — {s.tarikh_ringkas}, {timezone.localtime(s.mula):%H:%M}",
                    }
                    for i, s in enumerate(sesi_qs[:20])
                ],
            },
        ),
        "meta": {
            "tajuk": "Jadual Kelas Live — Harga, Tarikh & Baki Tempat | KelasLive",
            "huraian": (
                "Senarai penuh kelas live akan datang: tarikh, masa, tenaga pengajar, harga dan baki tempat. "
                "Kelas Excel, Power BI, SQL dan AI dalam Bahasa Melayu."
            ),
            "imej": f"{settings.SITE_URL}/static/img/og-jadual.png",
            "url": f"{settings.SITE_URL}/jadual/",
        },
    }
    return render(request, "kelas/jadual.html", konteks)


def kursus_detail(request, slug):
    k = get_object_or_404(Kursus.objects.prefetch_related("sesi"), slug=slug, aktif=True)
    soalan = Soalan.objects.filter(kategori__in=["Umum", k.level])[:6]
    konteks = {
        "kursus": k,
        "sesi_list": [s for s in k.sesi.all() if s.akan_datang],
        "testimoni": Testimoni.objects.filter(Q(kursus=k) | Q(kursus=None))[:4],
        "soalan": soalan,
        "jsonld": seo.graf(
            seo.ringkasan_syarikat(),
            seo.kursus(k),
            seo.faq(soalan),
            seo.breadcrumb([("Utama", "/"), ("Kursus", "/#kursus"), (k.tajuk, k.get_absolute_url())]),
        ),
        "meta": {
            "tajuk": f"{k.tajuk} — Kelas Live {k.jam} Jam | KelasLive",
            "huraian": k.tagline,
            "imej": f"{settings.SITE_URL}/static/img/og-{k.slug}.png",
            "url": f"{settings.SITE_URL}{k.get_absolute_url()}",
        },
    }
    return render(request, "kelas/kursus.html", konteks)


def faq_page(request):
    soalan = Soalan.objects.all()
    kategori = {}
    for s in soalan:
        kategori.setdefault(s.kategori, []).append(s)
    konteks = {
        "kategori": kategori,
        "soalan": soalan,
        "jsonld": seo.graf(
            seo.ringkasan_syarikat(),
            seo.faq(soalan),
            seo.breadcrumb([("Utama", "/"), ("Soalan Lazim", "/soalan-lazim/")]),
        ),
        "meta": {
            "tajuk": "Soalan Lazim — Harga, Sijil, Rakaman & Bayaran | KelasLive",
            "huraian": (
                "Jawapan pantas tentang kelas live KelasLive: harga bermula RM89, sijil digital, "
                "rakaman seumur hidup, cara bayar dan dasar bayaran balik."
            ),
            "imej": f"{settings.SITE_URL}/static/img/og-faq.png",
            "url": f"{settings.SITE_URL}/soalan-lazim/",
        },
    }
    return render(request, "kelas/soalan_lazim.html", konteks)


def tentang(request):
    konteks = {
        "jsonld": seo.graf(
            seo.ringkasan_syarikat(),
            seo.ringkasan_pengajar(),
            seo.breadcrumb([("Utama", "/"), ("Tentang", "/tentang/")]),
        ),
        "meta": {
            "tajuk": "Tentang Cikgu Faiz — Jurulatih Excel, Data & AI | KelasLive",
            "huraian": (
                "Cikgu Faiz melatih lebih 1,800 peserta dalam Excel, SQL, Power BI dan AI. "
                "Pendekatan praktikal, Bahasa Melayu, kelas kecil maksimum 30 orang."
            ),
            "imej": f"{settings.SITE_URL}/static/img/og-tentang.png",
            "url": f"{settings.SITE_URL}/tentang/",
        },
    }
    return render(request, "kelas/tentang.html", konteks)


def tempahan_siap(request, rujukan):
    tempahan = get_object_or_404(Tempahan.objects.select_related("sesi__kursus"), rujukan=rujukan)
    return render(
        request,
        "kelas/tempahan_siap.html",
        {
            "t": tempahan,
            "meta": {
                "tajuk": f"Tempahan {tempahan.rujukan} disahkan | KelasLive",
                "huraian": "Maklumat tempahan kelas anda.",
                "url": f"{settings.SITE_URL}/tempahan/{tempahan.rujukan}/",
                "noindex": True,
            },
        },
    )


# --------------------------------------------------------------------------- #
#  HTMX endpoints
# --------------------------------------------------------------------------- #


def htmx_tapis(request):
    """Carian & tapisan kad kursus tanpa reload."""
    q = request.GET.get("q", "").strip()
    level = request.GET.get("level", "")
    qs = Kursus.objects.filter(aktif=True).prefetch_related("sesi")
    if q:
        qs = qs.filter(Q(tajuk__icontains=q) | Q(tagline__icontains=q) | Q(penerangan__icontains=q))
    if level:
        qs = qs.filter(level__iexact=level)
    return render(
        request,
        "partials/kad_kursus.html",
        {"kursus_list": qs, "kosong": not qs.exists()},
    )


def htmx_baki(request, pk):
    """Counter baki tempat — dipoll setiap 25s (social proof + urgency)."""
    s = get_object_or_404(Sesi, pk=pk)
    return render(request, "partials/baki.html", {"s": s})


def htmx_borang(request, pk):
    """Muatkan borang tempahan untuk sesi yang dipilih (dipanggil dari kad sesi)."""
    s = get_object_or_404(Sesi.objects.select_related("kursus"), pk=pk)
    return render(request, "partials/borang_tempah.html", {"s": s})


def htmx_kupon(request, pk):
    """Semak kod kupon + kira harga akhir secara live."""
    s = get_object_or_404(Sesi, pk=pk)
    kod = request.GET.get("kod", "").strip().upper()
    diskaun = 0
    mesej, status = "", "neutral"
    if kod:
        try:
            k = Kupon.objects.get(kod__iexact=kod)
            if k.boleh_pakai:
                diskaun = float(s.kursus.harga) * k.peratus / 100
                mesej, status = f"Kupon {k.kod} sah — jimat RM{diskaun:.2f}", "sah"
            else:
                mesej, status = "Kupon ini sudah tamat tempoh.", "ralat"
        except Kupon.DoesNotExist:
            mesej, status = "Kod kupon tidak dijumpai.", "ralat"
    jumlah = float(s.kursus.harga) - diskaun
    return render(
        request,
        "partials/harga_kupon.html",
        {"s": s, "diskaun": diskaun, "jumlah": jumlah, "mesej": mesej, "status": status, "kod": kod},
    )


@tanpa_csrf
@require_POST
def htmx_tempah(request, pk):
    """Borang tempahan: sahkan server-side, simpan, pulangkan kad kejayaan (OOB update baki)."""
    s = get_object_or_404(Sesi.objects.select_related("kursus"), pk=pk)
    nama = (request.POST.get("nama") or "").strip()
    emel = (request.POST.get("emel") or "").strip().lower()
    telefon = (request.POST.get("telefon") or "").strip()
    pekerjaan = (request.POST.get("pekerjaan") or "").strip()
    kod = (request.POST.get("kupon") or "").strip().upper()

    ralat = {}
    if len(nama) < 2:
        ralat["nama"] = "Sila masukkan nama penuh anda."
    if "@" not in emel or "." not in emel.split("@")[-1]:
        ralat["emel"] = "Alamat e-mel tidak sah."
    if len(telefon.replace("-", "").replace(" ", "")) < 9:
        ralat["telefon"] = "Nombor WhatsApp tidak lengkap."
    if s.penuh:
        ralat["penuh"] = "Maaf, batch ini sudah penuh. Sertai senarai tunggu di bawah."
    if not ralat and Tempahan.objects.filter(sesi=s, emel=emel, status=Tempahan.SAH).exists():
        ralat["emel"] = "E-mel ini sudah menempah batch ini. Semak e-mel pengesahan anda."

    if ralat:
        return render(
            request,
            "partials/borang_tempah.html",
            {"s": s, "ralat": ralat, "nilai": request.POST, "gagal": True},
            status=422,
        )

    diskaun = 0
    if kod:
        try:
            k = Kupon.objects.get(kod__iexact=kod)
            if k.boleh_pakai:
                diskaun = s.kursus.harga * k.peratus / 100
                k.digunakan += 1
                k.save(update_fields=["digunakan"])
            else:
                kod = ""
        except Kupon.DoesNotExist:
            kod = ""

    t = Tempahan.objects.create(
        sesi=s,
        nama=nama,
        emel=emel,
        telefon=telefon,
        pekerjaan=pekerjaan,
        kupon=kod,
        diskaun=diskaun,
        jumlah=s.kursus.harga - diskaun,
        status=Tempahan.SAH,
    )
    return render(
        request,
        "partials/berjaya.html",
        {"t": t, "s": s, "baki": s},
    )


@tanpa_csrf
@require_POST
def htmx_tunggu(request, pk):
    s = get_object_or_404(Sesi.objects.select_related("kursus"), pk=pk)
    nama = (request.POST.get("nama") or "").strip()
    emel = (request.POST.get("emel") or "").strip().lower()
    if len(nama) < 2 or "@" not in emel:
        return HttpResponse(
            '<p class="ralat-teks">Nama dan e-mel diperlukan.</p>', status=422
        )
    SenaraiTunggu.objects.get_or_create(sesi=s, emel=emel, defaults={"nama": nama, "telefon": request.POST.get("telefon", "")})
    return render(request, "partials/tunggu_berjaya.html", {"s": s})


@tanpa_csrf
@require_POST
def htmx_langgan(request):
    emel = (request.POST.get("emel") or "").strip().lower()
    if "@" not in emel:
        return HttpResponse('<span class="ralat-teks">E-mel tidak sah.</span>', status=422)
    Langgan.objects.get_or_create(emel=emel)
    return HttpResponse(
        '<span class="ok-teks">✅ Selesai! Notifikasi batch baru akan dihantar ke e-mel anda.</span>'
    )


# --------------------------------------------------------------------------- #
#  SEO / GEO / AIO fail mesin
# --------------------------------------------------------------------------- #


def sitemap(request):
    urls = [
        {"loc": f"{settings.SITE_URL}/", "pri": "1.0", "freq": "daily"},
        {"loc": f"{settings.SITE_URL}/jadual/", "pri": "0.9", "freq": "daily"},
        {"loc": f"{settings.SITE_URL}/soalan-lazim/", "pri": "0.8", "freq": "weekly"},
        {"loc": f"{settings.SITE_URL}/tentang/", "pri": "0.6", "freq": "monthly"},
    ]
    for k in Kursus.objects.filter(aktif=True):
        urls.append({"loc": f"{settings.SITE_URL}{k.get_absolute_url()}", "pri": "0.9", "freq": "weekly"})
    return render(
        request,
        "kelas/sitemap.xml",
        {"urls": urls, "hari_ini": timezone.localdate()},
        content_type="application/xml",
    )


def robots(request):
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /tempahan/\n"
        "Disallow: /admin/\n\n"
        f"Sitemap: {settings.SITE_URL}/sitemap.xml\n\n"
        "# AI crawlers dialu-alukan — lihat /llms.txt untuk ringkasan berstruktur\n"
        "User-agent: GPTBot\nAllow: /\n"
        "User-agent: ClaudeBot\nAllow: /\n"
        "User-agent: PerplexityBot\nAllow: /\n"
        "User-agent: Google-Extended\nAllow: /\n"
    )
    return HttpResponse(body, content_type="text/plain")


def llms_txt(request):
    """llms.txt — ringkasan laman untuk LLM/answer engine (AIO/GEO)."""
    kursus_list = Kursus.objects.filter(aktif=True).prefetch_related("sesi")
    sesi_list = Sesi.objects.filter(aktif=True, mula__gte=timezone.now()).select_related("kursus")[:8]
    return render(
        request,
        "kelas/llms.txt",
        {"kursus_list": kursus_list, "sesi_list": sesi_list, "hari_ini": timezone.localdate()},
        content_type="text/plain; charset=utf-8",
    )


def llms_full(request):
    kursus_list = Kursus.objects.filter(aktif=True).prefetch_related("sesi")
    return render(
        request,
        "kelas/llms_full.txt",
        {
            "kursus_list": kursus_list,
            "soalan": Soalan.objects.all(),
            "testimoni": Testimoni.objects.all()[:4],
            "hari_ini": timezone.localdate(),
        },
        content_type="text/plain; charset=utf-8",
    )


def api_kelas(request):
    kursus_list = Kursus.objects.filter(aktif=True).prefetch_related("sesi")
    data = {
        "dikemas_kini": timezone.now().isoformat(),
        "mata_uang": "MYR",
        "bahasa": "ms-MY",
        "kursus": [
            {
                "tajuk": k.tajuk,
                "url": f"{settings.SITE_URL}{k.get_absolute_url()}",
                "tagline": k.tagline,
                "level": k.level,
                "jam": k.jam,
                "harga": float(k.harga),
                "untuk_siapa": k.untuk_siapa,
                "hasil": k.hasil,
                "sesi": [
                    {
                        "kod": s.kod,
                        "mula": timezone.localtime(s.mula).isoformat(),
                        "tamat": timezone.localtime(s.tamat).isoformat(),
                        "platform": s.platform,
                        "kapasiti": s.kapasiti,
                        "baki": s.baki,
                        "penuh": s.penuh,
                    }
                    for s in k.sesi.all()
                    if s.akan_datang
                ],
            }
            for k in kursus_list
        ],
        "faq": [{"soalan": s.soalan, "jawapan": s.jawapan_ringkas} for s in Soalan.objects.all()],
    }
    resp = JsonResponse(data, json_dumps_params={"ensure_ascii": False, "indent": 2})
    resp["Access-Control-Allow-Origin"] = "*"
    return resp

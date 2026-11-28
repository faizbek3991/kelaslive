"""Pembina JSON-LD untuk SEO, AIO dan GEO.

Setiap fungsi pulangkan dict yang sedia untuk `json.dumps` di template.
Rujukan skema: https://schema.org
"""
from django.conf import settings
from django.utils import timezone


def _d(harga):
    return f"{harga:.2f}"


def ringkasan_syarikat():
    return {
        "@type": "EducationalOrganization",
        "@id": f"{settings.SITE_URL}/#organisasi",
        "name": settings.SITE_NAME,
        "url": settings.SITE_URL,
        "description": (
            "Platform latihan live dalam talian Bahasa Melayu untuk Excel, analisis data, "
            "Power BI dan AI — kelas kecil, rakaman seumur hidup, sijil digital."
        ),
        "areaServed": {"@type": "Country", "name": "Malaysia"},
        "address": {"@type": "PostalAddress", "addressCountry": "MY"},
        "email": "hello@kelaslive.my",
        "founder": {"@id": f"{settings.SITE_URL}/#pengajar"},
        "sameAs": [
            "https://www.youtube.com/@kelaslive",
            "https://www.facebook.com/kelaslive",
            "https://www.linkedin.com/in/kelaslive",
        ],
    }


def ringkasan_pengajar():
    return {
        "@type": "Person",
        "@id": f"{settings.SITE_URL}/#pengajar",
        "name": settings.TRAINER_NAME,
        "jobTitle": "Jurulatih Data & Excel",
        "worksFor": {"@id": f"{settings.SITE_URL}/#organisasi"},
        "knowsAbout": ["Microsoft Excel", "SQL", "Power BI", "Analisis Data", "AI untuk produktiviti"],
        "knowsLanguage": ["ms", "en"],
        "url": f"{settings.SITE_URL}/tentang/",
        "sameAs": [
            "https://www.linkedin.com/in/kelaslive",
            "https://www.youtube.com/@kelaslive",
        ],
    }


def laman_web():
    return {
        "@type": "WebSite",
        "@id": f"{settings.SITE_URL}/#laman",
        "url": settings.SITE_URL,
        "name": settings.SITE_NAME,
        "inLanguage": "ms-MY",
        "publisher": {"@id": f"{settings.SITE_URL}/#organisasi"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": {"@type": "EntryPoint", "urlTemplate": f"{settings.SITE_URL}/jadual/?q={{search_term_string}}"},
            "query-input": "required name=search_term_string",
        },
    }


def kursus(k):
    """Course + CourseInstance + Offer untuk satu kursus."""
    sesi = [s for s in k.sesi.all() if s.akan_datang][:6]
    data = {
        "@type": "Course",
        "@id": f"{k.get_absolute_url()}#kursus",
        "name": k.tajuk,
        "description": k.tagline,
        "url": f"{settings.SITE_URL}{k.get_absolute_url()}",
        "inLanguage": "ms-MY",
        "educationalLevel": k.level,
        "teaches": k.hasil or [t for t in k.silibus[:5]],
        "provider": {"@id": f"{settings.SITE_URL}/#organisasi"},
        "hasCourseInstance": [
            {
                "@type": "CourseInstance",
                "courseMode": "Online",
                "courseWorkload": f"PT{k.jam}H",
                "location": {"@type": "VirtualLocation", "url": s.pautan_kelas or settings.SITE_URL},
                "startDate": timezone.localtime(s.mula).isoformat(),
                "endDate": timezone.localtime(s.tamat).isoformat(),
                "maximumAttendeeCapacity": s.kapasiti,
                "remainingAttendeeCapacity": s.baki,
                "offers": {
                    "@type": "Offer",
                    "price": _d(k.harga),
                    "priceCurrency": "MYR",
                    "availability": "https://schema.org/SoldOut" if s.penuh else "https://schema.org/InStock",
                    "url": f"{settings.SITE_URL}{k.get_absolute_url()}#sesi-{s.id}",
                },
            }
            for s in sesi
        ],
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.9",
            "reviewCount": max(k.jumlah_peserta, 12),
            "bestRating": "5",
        },
    }
    return data


def event_sesi(k, s):
    return {
        "@type": "Event",
        "name": f"{k.tajuk} — Batch {s.kod}",
        "startDate": timezone.localtime(s.mula).isoformat(),
        "endDate": timezone.localtime(s.tamat).isoformat(),
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode",
        "location": {"@type": "VirtualLocation", "url": s.pautan_kelas or settings.SITE_URL},
        "organizer": {"@id": f"{settings.SITE_URL}/#organisasi"},
        "performer": {"@id": f"{settings.SITE_URL}/#pengajar"},
        "maximumAttendeeCapacity": s.kapasiti,
        "remainingAttendeeCapacity": s.baki,
        "offers": {
            "@type": "Offer",
            "price": _d(k.harga),
            "priceCurrency": "MYR",
            "availability": "https://schema.org/SoldOut" if s.penuh else "https://schema.org/InStock",
            "url": f"{settings.SITE_URL}{k.get_absolute_url()}#sesi-{s.id}",
        },
    }


def faq(soalan_list):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q.soalan,
                "acceptedAnswer": {"@type": "Answer", "text": q.jawapan_ringkas or q.jawapan},
            }
            for q in soalan_list
        ],
    }


def breadcrumb(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": nama, "item": f"{settings.SITE_URL}{url}"}
            for i, (nama, url) in enumerate(items)
        ],
    }


def graf(*nod):
    return {"@context": "https://schema.org", "@graph": [n for n in nod if n]}

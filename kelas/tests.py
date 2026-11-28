from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Kupon, Kursus, Sesi, Tempahan


class TempahanTest(TestCase):
    def setUp(self):
        self.k = Kursus.objects.create(
            tajuk="Excel Ujian", tagline="Ujian", penerangan="Ujian",
            jam=3, harga=100, level="Pemula",
        )
        mula = timezone.now() + timedelta(days=5)
        self.s = Sesi.objects.create(
            kursus=self.k, kod="UJI-01", mula=mula, tamat=mula + timedelta(hours=3),
            kapasiti=10,
        )
        Kupon.objects.create(kod="UJI10", peratus=10)

    def test_tempahan_berjaya_dan_baki_berkurang(self):
        r = self.client.post(
            reverse("kelas:htmx_tempah", args=[self.s.id]),
            {"nama": "Nurul Aisyah", "emel": "nurul@contoh.my", "telefon": "0123456789"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Tempat anda dikunci")
        self.assertEqual(Tempahan.objects.count(), 1)
        self.assertEqual(self.s.baki, 9)
        self.assertTrue(Tempahan.objects.first().rujukan.startswith("KL-"))

    def test_kupon_mengurangkan_harga(self):
        r = self.client.post(
            reverse("kelas:htmx_tempah", args=[self.s.id]),
            {"nama": "Ali", "emel": "ali@contoh.my", "telefon": "0123456789", "kupon": "uji10"},
        )
        self.assertEqual(r.status_code, 200)
        t = Tempahan.objects.get()
        self.assertEqual(float(t.jumlah), 90.0)

    def test_ralat_pengesahan(self):
        r = self.client.post(
            reverse("kelas:htmx_tempah", args=[self.s.id]),
            {"nama": "A", "emel": "bukan-emel", "telefon": "1"},
        )
        self.assertEqual(r.status_code, 422)
        self.assertContains(r, "Alamat e-mel tidak sah", status_code=422)
        self.assertEqual(Tempahan.objects.count(), 0)

    def test_tempahan_berganda_ditolak(self):
        data = {"nama": "Siti", "emel": "siti@contoh.my", "telefon": "0123456789"}
        self.client.post(reverse("kelas:htmx_tempah", args=[self.s.id]), data)
        r = self.client.post(reverse("kelas:htmx_tempah", args=[self.s.id]), data)
        self.assertEqual(r.status_code, 422)
        self.assertEqual(Tempahan.objects.count(), 1)

    def test_sesi_penuh_membuka_senarai_tunggu(self):
        self.s.kapasiti = 0
        self.s.save()
        r = self.client.post(
            reverse("kelas:htmx_tempah", args=[self.s.id]),
            {"nama": "Zaki", "emel": "zaki@contoh.my", "telefon": "0123456789"},
        )
        self.assertEqual(r.status_code, 422)
        self.assertContains(r, "sudah penuh", status_code=422)

    def test_kupon_endpoint(self):
        r = self.client.get(reverse("kelas:htmx_kupon", args=[self.s.id]), {"kod": "UJI10"})
        self.assertContains(r, "RM10.00")


class SeoTest(TestCase):
    def setUp(self):
        self.k = Kursus.objects.create(
            tajuk="Kelas SEO", slug="kelas-seo", tagline="Ujian SEO", penerangan="x",
            jam=3, harga=89,
        )
        mula = timezone.now() + timedelta(days=9)
        Sesi.objects.create(kursus=self.k, kod="SEO-1", mula=mula, tamat=mula + timedelta(hours=3))

    def test_llms_txt(self):
        r = self.client.get("/llms.txt")
        self.assertEqual(r["Content-Type"].split(";")[0], "text/plain")
        self.assertContains(r, "KelasLive")
        self.assertContains(r, "Kelas SEO")

    def test_sitemap_dan_robots(self):
        self.assertContains(self.client.get("/sitemap.xml"), "/kursus/kelas-seo/")
        self.assertContains(self.client.get("/robots.txt"), "Sitemap:")

    def test_json_ld_dalam_laman_utama(self):
        html = self.client.get("/").content.decode()
        self.assertIn("application/ld+json", html)
        self.assertIn("Course", html)
        self.assertIn("FAQPage", html)
        self.assertIn('"@type":"EducationalOrganization"', html)

    def test_api_json(self):
        data = self.client.get("/api/kelas.json").json()
        self.assertEqual(data["kursus"][0]["harga"], 89.0)
        self.assertEqual(data["bahasa"], "ms-MY")

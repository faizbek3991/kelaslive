from datetime import timedelta

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Kursus(models.Model):
    """Satu kelas/kursus yang ditawarkan."""

    tajuk = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    tagline = models.CharField(max_length=180, help_text="Satu ayat ringkas — dipakai di kad & meta description.")
    penerangan = models.TextField()
    untuk_siapa = models.CharField(max_length=200, blank=True)
    level = models.CharField(max_length=40, default="Pemula")
    jam = models.PositiveSmallIntegerField(default=6, help_text="Jumlah jam pembelajaran")
    harga = models.DecimalField(max_digits=8, decimal_places=2)
    harga_asaldan = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    emoji = models.CharField(max_length=8, default="📊")
    warna = models.CharField(max_length=20, default="#6366f1")
    hasil = models.JSONField(default=list, blank=True, help_text="Senarai hasil pembelajaran")
    silibus = models.JSONField(default=list, blank=True, help_text="Senarai topik")
    aktif = models.BooleanField(default=True)
    susunan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["susunan", "tajuk"]
        verbose_name_plural = "Kursus"

    def __str__(self):
        return self.tajuk

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.tajuk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("kelas:kursus", kwargs={"slug": self.slug})

    @property
    def sesi_akan_datang(self):
        return self.sesi.filter(mula__gte=timezone.now()).order_by("mula")

    @property
    def sesi_seterusnya(self):
        return self.sesi_akan_datang.first()

    @property
    def jumlah_peserta(self):
        return Tempahan.objects.filter(sesi__kursus=self, status=Tempahan.SAH).count()

    @property
    def jimat(self):
        if self.harga_asaldan:
            return self.harga_asaldan - self.harga
        return 0


class Sesi(models.Model):
    """Satu batch/kelas live yang boleh ditempah."""

    kursus = models.ForeignKey(Kursus, on_delete=models.CASCADE, related_name="sesi")
    kod = models.CharField(max_length=20, unique=True, help_text="Contoh: EXCEL-1201")
    mula = models.DateTimeField()
    tamat = models.DateTimeField()
    tenaga_pengajar = models.CharField(max_length=120, default="Cikgu Faiz")
    platform = models.CharField(max_length=60, default="Zoom Live")
    kapasiti = models.PositiveSmallIntegerField(default=30)
    pautan_kelas = models.URLField(blank=True, help_text="Dihantar selepas tempahan disahkan.")
    rekod = models.BooleanField(default=True, help_text="Ada rakaman seumur hidup")
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["mula"]
        verbose_name_plural = "Sesi"

    def __str__(self):
        return f"{self.kod} · {self.mula:%d %b %Y}"

    @property
    def ditempah(self):
        return self.tempahan.filter(status=Tempahan.SAH).count()

    @property
    def baki(self):
        return max(self.kapasiti - self.ditempah, 0)

    @property
    def peratus_penuh(self):
        return min(round(self.ditempah / self.kapasiti * 100), 100)

    @property
    def hampir_penuh(self):
        return 0 < self.baki <= max(5, self.kapasiti // 5)

    @property
    def penuh(self):
        return self.baki == 0

    @property
    def akan_datang(self):
        return self.mula > timezone.now()

    @property
    def hari_lagi(self):
        return (self.mula.date() - timezone.localdate()).days

    @property
    def jam_belajar(self):
        return round((self.tamat - self.mula).total_seconds() / 3600, 1)

    @property
    def tarikh_ringkas(self):
        bulan = {
            1: "Jan", 2: "Feb", 3: "Mac", 4: "Apr", 5: "Mei", 6: "Jun",
            7: "Jul", 8: "Ogos", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Dis",
        }
        hari = {"Monday": "Isnin", "Tuesday": "Selasa", "Wednesday": "Rabu",
                "Thursday": "Khamis", "Friday": "Jumaat", "Saturday": "Sabtu",
                "Sunday": "Ahad"}
        t = timezone.localtime(self.mula)
        return f"{t.day} {bulan[t.month]} ({hari[t.strftime('%A')]})"


class Tempahan(models.Model):
    SAH = "sah"
    MENUNGGU = "menunggu"
    BATAL = "batal"
    STATUS = [(SAH, "Sah"), (MENUNGGU, "Menunggu bayaran"), (BATAL, "Dibatalkan")]

    sesi = models.ForeignKey(Sesi, on_delete=models.CASCADE, related_name="tempahan")
    nama = models.CharField(max_length=120)
    emel = models.EmailField()
    telefon = models.CharField(max_length=25)
    pekerjaan = models.CharField(max_length=120, blank=True)
    kupon = models.CharField(max_length=30, blank=True)
    diskaun = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    jumlah = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    rujukan = models.CharField(max_length=16, unique=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default=SAH)
    dicipta = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dicipta"]
        constraints = [
            models.UniqueConstraint(fields=["sesi", "emel"], name="satu_tempahan_se_emel")
        ]

    def __str__(self):
        return f"{self.nama} → {self.sesi.kod}"

    def save(self, *args, **kwargs):
        if not self.rujukan:
            import random, string
            alfabet = string.ascii_uppercase + string.digits
            self.rujukan = "KL-" + "".join(random.choices(alfabet, k=6))
        super().save(*args, **kwargs)


class Kupon(models.Model):
    kod = models.CharField(max_length=30, unique=True)
    peratus = models.PositiveSmallIntegerField(default=10)
    aktif = models.BooleanField(default=True)
    had = models.PositiveIntegerField(default=0, help_text="0 = tiada had")
    digunakan = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.kod} (-{self.peratus}%)"

    @property
    def boleh_pakai(self):
        return self.aktif and (self.had == 0 or self.digunakan < self.had)


class Testimoni(models.Model):
    nama = models.CharField(max_length=100)
    jawatan = models.CharField(max_length=120, blank=True)
    teks = models.TextField()
    bintang = models.PositiveSmallIntegerField(default=5)
    kursus = models.ForeignKey(Kursus, on_delete=models.SET_NULL, null=True, blank=True)
    susunan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["susunan"]
        verbose_name_plural = "Testimoni"

    def __str__(self):
        return self.nama

    @property
    def inisial(self):
        return "".join(p[0] for p in self.nama.split()[:2]).upper()


class Soalan(models.Model):
    """FAQ — 'jawapan_ringkas' digunakan untuk AI answer engines (AIO/GEO)."""

    soalan = models.CharField(max_length=200)
    jawapan_ringkas = models.CharField(max_length=320, help_text="1–2 ayat padat, terus kepada jawapan.")
    jawapan = models.TextField(help_text="Jawapan penuh (boleh berbilang perenggan).")
    kategori = models.CharField(max_length=60, default="Umum")
    susunan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["susunan", "id"]
        verbose_name_plural = "Soalan FAQ"

    def __str__(self):
        return self.soalan


class SenaraiTunggu(models.Model):
    sesi = models.ForeignKey(Sesi, on_delete=models.CASCADE, related_name="senarai_tunggu")
    nama = models.CharField(max_length=120)
    emel = models.EmailField()
    telefon = models.CharField(max_length=25, blank=True)
    dicipta = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["dicipta"]
        verbose_name_plural = "Senarai tunggu"

    def __str__(self):
        return f"{self.nama} (tunggu {self.sesi.kod})"


class Langgan(models.Model):
    emel = models.EmailField(unique=True)
    dicipta = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Langgan e-mel"

    def __str__(self):
        return self.emel

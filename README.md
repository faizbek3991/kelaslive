# KelasLive — Django + HTMX + SQLite

### Aplikasi tempahan kelas online yang lengkap, dalam **satu** projek kecil yang boleh anda baca dalam satu malam.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-2.0-36C?logo=htmx&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Ujian](https://github.com/faizbek3991/kelaslive/actions/workflows/tests.yml/badge.svg)
![Tests](https://img.shields.io/badge/tests-10%20lulus-2ea043)
![Lesen](https://img.shields.io/badge/lesen-MIT-blue)

![Halaman utama KelasLive](docs/img/utama.jpg)

> **Tiada React. Tiada build step. Tiada `node_modules`.**
> Hanya Django, satu fail `htmx.min.js` (52 KB), dan SQLite.
> Hasilnya: tapis katalog, tempah tempat, kira kupon, kemas kini baki tempat — **semua tanpa reload halaman**.

---

## Kenapa repo ini wujud

Ramai yang belajar Django berhenti pada tahap "CRUD + admin". Bila sampai bahagian yang memerlukan interaksi (tapis tanpa reload, borang yang tak hilang bila ada ralat, counter yang berubah sendiri), mereka terus ambil React/Vue — dan projek jadi dua kali lebih rumit.

Repo ini menunjukkan jalan yang lebih pendek: **server pulangkan HTML, HTMX tukar bahagian yang perlu sahaja.** Itulah cara web berfungsi sebelum 2013, dikemas kini dengan cara yang kemas.

Dan kerana ia aplikasi tempahan sebenar, anda juga akan belajar perkara yang jarang ada dalam tutorial: validasi server-side yang mesra pengguna, had tempat yang kompetitif, kupon, senarai tunggu, JSON-LD, `llms.txt`, dan ujian.

---

## Apa yang anda akan belajar (dan di mana ia berada dalam kod)

| Konsep | Fail | Apa yang menarik |
|---|---|---|
| Model & relasi | `kelas/models.py` | `Sesi.baki`, `Sesi.peratus_penuh`, `Sesi.hampir_penuh` sebagai `@property` — logik perniagaan pada model, bukan pada template |
| Rujukan unik auto | `kelas/models.py` → `Tempahan.save()` | `KL-7F3A2C` dijana dalam `save()`, bukan dalam view |
| Kekangan pangkalan data | `Tempahan.Meta.constraints` | `UniqueConstraint(fields=["sesi", "emel"])` — halang tempahan berganda walaupun dua tab hantar serentak |
| View biasa + HTMX | `kelas/views.py` | 9 endpoint kecil, tiada serializer, tiada API layer berasingan |
| Partial template | `templates/partials/*` | Setiap serpihan HTML ada satu kerja sahaja |
| OOB swap | `partials/berjaya.html` | Satu respons kemas kini **dua** tempat dalam halaman |
| Validasi 422 | `views.htmx_tempah` | Pulangkan borang + mesej ralat, bukan `400 JSON` |
| Polling | `partials/baki.html` | `hx-trigger="every 25s"` — counter hidup tanpa WebSocket |
| JSON-LD | `kelas/seo.py` | Satu graf `@graph`, dibina dengan fungsi Python biasa |
| Template filter | `kelas/templatetags/kelas_extras.py` | Jangan sekali-kali `|safe` pada `dict` Python |
| Ujian | `kelas/tests.py` | 10 ujian, jalan dalam 0.15 saat |
| Data demo | `management/commands/seed.py` | `python manage.py seed` — 6 kursus, 9 sesi, 180 tempahan |

---

## Mula dalam 60 saat

```bash
git clone https://github.com/faizbek3991/kelaslive.git
cd kelaslive

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed          # data demo: kursus, sesi, tempahan, testimoni, FAQ
python manage.py runserver
```

Buka <http://127.0.0.1:8000> — siap.

```bash
python manage.py test kelas    # 10 ujian, ~0.15s
```

Setiap push menjalankan ujian yang sama pada Python 3.11, 3.12 dan 3.13 melalui GitHub Actions
(`.github/workflows/tests.yml`) — termasuk langkah memadam `db.sqlite3`, `migrate` dan `seed`,
supaya "fresh clone" sentiasa terbukti berfungsi.

> **Nota data demo:** tarikh sesi dalam `seed.py` dikira **relatif kepada hari ini** (`timezone.now() + n hari`), jadi projek ini tak akan "basi" walaupun anda clone setahun kemudian.

---

## Peta aplikasi

```mermaid
flowchart LR
    A[Pelawat] -->|GET /| B[utama]
    B --> C{HTMX: taip carian}
    C -->|GET /htmx/tapis| D[kad_kursus × n]
    B --> E[Klik satu sesi]
    E -->|GET /htmx/borang| F[borang_tempah]
    F -->|POST /htmx/tempah| G{valid?}
    G -->|tidak| H[borang + ralat<br/>HTTP 422]
    G -->|ya| I[berjaya.html<br/>+ OOB: baki.html]
    G -->|penuh| J[tunggu_berjaya]
    F -.->|keyup 400ms| K[GET /htmx/kupon]
    K --> L[harga_kupon]
    I --> M[tempahan_siap]
```

Setiap anak panah itu satu request HTTP biasa. Tiada satu pun yang memerlukan JavaScript yang anda tulis sendiri.

---

## 1. HTMX: 4 atribut vs 200 baris JavaScript

Beginilah caranya tapis katalog. **Keseluruhan kod frontend:**

```html
<form hx-get="/htmx/tapis/"
      hx-trigger="keyup changed delay:300ms, change"
      hx-target="#grid-kursus"
      hx-swap="innerHTML"
      hx-indicator="#tapis-loading">
  <input type="search" name="q" placeholder="Cari: excel, power bi, sql, ai">
  <select name="tahap"> … </select>
</form>

<div id="grid-kursus">{% include "partials/kad_kursus.html" %}</div>
```

Dan view Django yang menjawabnya — perhatikan betapa kecilnya:

```python
def htmx_tapis(request):
    q = (request.GET.get("q") or "").strip()
    kursus = Kursus.objects.filter(aktif=True)
    if q:
        kursus = kursus.filter(
            Q(tajuk__icontains=q) | Q(tagline__icontains=q) | Q(penerangan__icontains=q)
        )
    return render(request, "partials/kad_kursus.html", {"kursus_list": kursus})
```

**Yang anda tak perlu tulis:** state carian di client, `useEffect`, debounce, loading spinner, fetch, render semula, urusan ralat, atau bundle 150 KB.

**Yang anda dapat percuma:** carian berfungsi walaupun JavaScript dimatikan? — hampir. Borang itu `<form>` sebenar, jadi `Enter` masih menavigasi ke `?q=…` dan view `utama` menapis di server. Itulah maksud *progressive enhancement*.

---

## 2. Borang yang "hidup" — tetapi tetap diuji di server

Tempahan hanya tiga medan, dan setiap satu disahkan **di server**. HTMX cuma menjadikannya terasa pantas.

```python
ralat = {}
if len(nama) < 2:
    ralat["nama"] = "Sila masukkan nama penuh anda."
if "@" not in emel or "." not in emel.split("@")[-1]:
    ralat["emel"] = "Alamat e-mel tidak sah."
if s.penuh:
    ralat["penuh"] = "Maaf, batch ini sudah penuh. Sertai senarai tunggu di bawah."

if ralat:
    return render(request, "partials/borang_tempah.html",
                  {"s": s, "ralat": ralat, "nilai": request.POST, "gagal": True},
                  status=422)      # ← perhatikan status kod
```

Tiga perkara yang ramai terlepas pandang, dan semuanya ada di sini:

1. **Status 422, bukan 200.** HTMX tidak akan tukar kandungan untuk 4xx **kecuali** anda tetapkan `hx-target` dengan betul — jadi kami pulangkan 422 dan benarkan HTMX render respons itu. Ralat tetap kelihatan, tetapi monitoring anda tahu ia satu kegagalan.
2. **Nilai lama dikekalkan.** `nilai: request.POST` dimasukkan semula ke setiap `value="…"`. Pengguna tidak perlu taip semula nama hanya kerana nombor telefon salah.
3. **Validasi tak boleh dilangkau.** Cuba `curl -X POST` terus ke endpoint — peraturan yang sama tetap berjalan. Tiada `required` HTML yang boleh dipadam melalui DevTools.

---

## 3. OOB swap: satu respons, dua kemas kini

Bila tempahan berjaya, dua perkara berubah: borang bertukar jadi kad kejayaan, **dan** baki tempat di kad sesi berkurang. Biasanya itu bermakna dua request. Di sini, satu.

```python
# views.htmx_tempah — pulangkan DUA serpihan dalam satu respons
html_berjaya = render_to_string("partials/berjaya.html", {"t": t, "s": s}, request=request)
html_baki = render_to_string("partials/baki.html", {"s": s, "oob": True}, request=request)

return HttpResponse(html_berjaya + html_baki)   # kedua ada hx-swap-oob="true"
```

```html
<!-- partials/baki.html -->
<div class="baki" id="baki-{{ s.id }}"
     {% if oob %}hx-swap-oob="true"{% else %}
     hx-get="/htmx/baki/{{ s.id }}/" hx-trigger="every 25s" hx-swap="outerHTML"{% endif %}>
  <span class="baki-angka">{{ s.baki }}</span> daripada {{ s.kapasiti }} tempat masih kosong
  <div class="bar"><span style="width:{{ s.peratus_penuh }}%"></span></div>
</div>
```

Partial yang **sama** berfungsi dalam dua mod: sebagai elemen yang poll sendiri, atau sebagai serpihan OOB. Itulah kuasa menghantar HTML dan bukan JSON — satu templat, dua kegunaan.

![Halaman kursus dengan borang tempahan](docs/img/kursus.jpg)

---

## 4. Kupon, tanpa butang "Apply"

```html
<input name="kupon"
       hx-get="/htmx/kupon/{{ s.id }}/"
       hx-trigger="keyup changed delay:400ms"
       hx-target="#kotak-harga"
       hx-include="this">
```

Taip `JIMAT10` → harga di atas butang bertukar dari `RM149.00` ke `RM134.10` dengan baris "Jimat RM14.90". Tiada butang, tiada spinner, tiada reload.

Kupon sebenar disahkan semula semasa `POST` — paparan harga hanyalah bantuan, bukan sumber kebenaran. Klien boleh ubah apa sahaja di DevTools; pelayan tetap mengira jumlah akhir.

---

## 5. SEO: satu `@graph`, bukan sepuluh tag bertaburan

Google lebih suka satu graf yang saling merujuk. `kelas/seo.py` membina nod sebagai `dict` Python biasa, kemudian menggabungkannya:

```python
def graf(*nod):
    return {"@context": "https://schema.org", "@graph": list(nod)}
```

```python
"jsonld": seo.graf(
    seo.ringkasan_syarikat(),      # EducationalOrganization
    seo.ringkasan_pengajar(),      # Person
    seo.laman_web(),               # WebSite + SearchAction
    seo.faq(soalan),               # FAQPage
    seo.breadcrumb([("Utama", "/")]),
    *[seo.kursus(k) for k in kursus_list],   # Course + CourseInstance + Offer
),
```

Dalam template:

```django
<script type="application/ld+json">{{ jsonld|jsonld }}</script>
```

> **Perangkap yang saya sendiri terlanggar:** `{{ jsonld|safe }}` akan cetak `{'@context': …}` — repr Python, bukan JSON. Setiap `'` jadi ralat penghurai, dan Google mengabaikan seluruh blok itu senyap-senyap. Itulah sebabnya ada filter `jsonld` dalam `kelas/templatetags/kelas_extras.py` yang guna `json.dumps` dan lepaskan `</` supaya selamat dalam `<script>`.

Setiap `Course` merujuk `provider` yang sama, dan setiap `CourseInstance` merujuk `Course` melalui `@id` — jadi enjin carian nampak **satu** institusi dengan enam kursus dan sembilan sesi, bukan sepuluh objek terasing.

---

## 6. AIO / GEO: buat enjin generatif rasa mudah

SEO klasik menang dengan pautan. Enjin generatif (ChatGPT, Perplexity, AI Overviews) menang dengan **fakta yang boleh dipetik**. Tiga lapisan, semuanya di sini:

| Lapisan | URL | Untuk siapa |
|---|---|---|
| `llms.txt` | `/llms.txt` | Ringkasan kurikulum, harga, jadual dalam Markdown — sama seperti `robots.txt`, tetapi untuk model bahasa |
| `llms-full.txt` | `/llms-full.txt` | Semua kandungan dalam satu fail — untuk model yang sanggup baca 40 KB |
| JSON API | `/api/kelas.json` | Aplikasi & ejen: struktur, harga, baki tempat, `Access-Control-Allow-Origin: *` |

`robots.txt` dalam projek ini **membenarkan** `GPTBot`, `ClaudeBot`, `PerplexityBot` dan `Google-Extended` secara eksplisit — keputusan perniagaan, kerana kami mahu dipetik. Jika anda tidak mahu, buang blok itu.

Satu lagi helah kecil yang berkesan: setiap FAQ ada medan `jawapan_ringkas` (1–2 ayat) di samping `jawapan` penuh. Ayat padat itulah yang muncul dalam blok "Ringkasnya:" dan dalam `FAQPage` schema. Model bahasa tidak perlu memerah perenggan panjang untuk mencari jawapan.

---

## 7. Ujian: sepuluh ujian yang benar-benar menjaga tingkah laku

```python
def test_tempahan_berjaya_kurangkan_baki(self):
    sebelum = self.sesi.baki
    respons = self.client.post(
        f"/htmx/tempah/{self.sesi.id}/",
        {"nama": "Siti Aminah", "emel": "siti@contoh.my", "telefon": "0123456789"},
    )
    self.assertEqual(respons.status_code, 200)
    self.assertIn(b"KL-", respons.content)     # kad kejayaan + rujukan
    self.sesi.refresh_from_db()
    self.assertEqual(self.sesi.baki, sebelum - 1)
```

```bash
$ python manage.py test kelas
Ran 10 tests in 0.143s
OK
```

Yang dilindungi: tempahan berjaya + baki berkurang, kupon mengubah harga, validasi pulangkan 422, e-mel berulang ditolak, sesi penuh → senarai tunggu, endpoint kupon, `llms.txt`, sitemap & robots, JSON-LD hadir dalam HTML, dan JSON API.

---

## Tangkapan skrin

| Katalog (HTMX search) | Jadual sesi |
|---|---|
| ![Katalog](docs/img/katalog.jpg) | ![Jadual](docs/img/jadual.jpg) |

| Mudah alih — halaman kursus + bar CTA | Mudah alih — selepas tempahan |
|---|---|
| ![Mudah alih](docs/img/mudah-alih.jpg) | ![Berjaya](docs/img/mudah-alih-berjaya.jpg) |

Semua tangkapan skrin diambil dengan Chromium sebenar (1280×900 dan iPhone 390×844), bukan mockup.

---

## Struktur projek

```
kelaslive/
├── kelaslive/            # tetapan, urls, wsgi
│   └── settings.py       # LANGUAGE_CODE=ms, TZ=Asia/Kuala_Lumpur, SITE_URL, DEMO_MODE
├── kelas/
│   ├── models.py         # 8 model, logik perniagaan pada model
│   ├── views.py          # halaman awam + 9 endpoint HTMX + sitemap/robots/llms/api
│   ├── seo.py            # pembina JSON-LD @graph
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py          # 10 ujian
│   ├── templatetags/     # filter jsonld
│   └── management/commands/seed.py
├── templates/
│   ├── kelas/            # halaman penuh (base, utama, kursus, jadual, faq, tentang)
│   └── partials/         # serpihan HTMX (kad, borang, baki, harga, berjaya)
├── static/
│   ├── css/site.css      # design system, ~470 baris, tiada Tailwind
│   ├── vendor/htmx.min.js
│   └── img/              # imej OG dijana dengan Pillow
├── docs/img/             # tangkapan skrin untuk README ini
└── db.sqlite3            # data demo sedia guna
```

Kira-kira **2,400 baris** semuanya, termasuk CSS dan templat.

---

## Latihan untuk pembaca

Cara terbaik belajar ialah mengubah kod yang sudah berjalan. Cuba ini mengikut urutan kesukaran:

1. **Tambah medan.** Tambah `kod_poskod` pada `Tempahan`, paparkan di admin. (15 minit — latihan migrasi.)
2. **Tapis ikut harga.** Tambah `?maks=150` pada `htmx_tapis` dan satu slider. (30 minit — latihan query string.)
3. **Kira tempat betul-betul.** Sekarang `baki` dikira dari `Tempahan`; tambah `Sesi.ditempah_cache` dan kemas kini dengan `F()` supaya tak ada race condition. (1 jam — latihan transaksi.)
4. **Hantar e-mel pengesahan.** Guna `django.core.mail` + backend konsol dahulu, kemudian Resend/Brevo. (1 jam — latihan `settings` + templat e-mel.)
5. **Tukar SQLite → Postgres.** Ubah `DATABASES` + `psycopg[binary]`, kemudian jalankan `seed` semula. (30 minit — latihan deploy.)
6. **Tambah pembayaran.** Billplz (Malaysia) atau Stripe Checkout; kunci tempat hanya selepas `webhook` diterima. (1 hari — projek sebenar.)

---

## Deploy

Projek ini satu-satunya keperluan: Python dan pangkalan data. Tiada build step.

- **PythonAnywhere (percuma):** muat naik, `pip install --user -r requirements.txt`, set `WSGI` file, `DEBUG=0`, `ALLOWED_HOSTS`.
- **Render / Railway:** `gunicorn kelaslive.wsgi`, tambah `whitenoise` (sudah dipasang) untuk fail statik.
- **VPS + Nginx:** `collectstatic` → `gunicorn` → Nginx.

Senarai semak sebelum produksi:

```bash
export DJANGO_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(50))')"
export DEBUG=0
export DEMO_MODE=0          # ← WAJIB: hidupkan semula CSRF untuk borang HTMX
export ALLOWED_HOSTS="kelaslive.example.com"
python manage.py collectstatic --noinput
```

> **`DEMO_MODE=1` mematikan CSRF untuk endpoint HTMX POST.** Ia ada semata-mata kerana proksi pratonton yang saya gunakan membuang cookie, jadi `csrftoken` tak sampai ke pelayar. Dalam produksi, tetapkan `DEMO_MODE=0` — borang sudah menghantar `{% csrf_token %}` dengan betul, jadi tiada kod lain perlu diubah.

Ganti juga `SITE_URL` dan `WHATSAPP` dalam `kelaslive/settings.py` dengan nilai anda.

---

## Kredit

Dibina sebagai contoh pengajaran untuk kelas **Excel, SQL, Power BI & AI** dalam Bahasa Melayu.

- HTMX: <https://htmx.org> (MIT)
- Django: <https://djangoproject.com> (BSD)
- Imej OG dijana dengan Pillow
- Tiada dependency frontend lain

## Lesen

MIT — guna, ubah, jual, tak perlu minta izin. Jika repo ini membantu anda belajar, tinggalkan ⭐ supaya orang lain jumpa.

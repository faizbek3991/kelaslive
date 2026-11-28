# Deploy KelasLive ke PythonAnywhere (percuma)

Panduan ini ditulis untuk akaun **percuma** PythonAnywhere. Masa sebenar: **~10 minit**.
Tiada SSH, tiada Docker, tiada kad kredit.

> Ganti setiap `USERNAME` di bawah dengan nama pengguna PythonAnywhere anda.
> Contoh: kalau URL anda `https://faiz.pythonanywhere.com`, maka `USERNAME` = `faiz`.

---

## Ringkasan

| Langkah | Di mana | Apa |
|---|---|---|
| 1 | Bash console | `git clone` repo + buat virtualenv + `pip install` |
| 2 | Tab **Web** | *Manual configuration* → pilih Python → isi path & virtualenv |
| 3 | Tab **Web** | Tampal fail WSGI (ada dalam `deploy/pythonanywhere/wsgi.py`) |
| 4 | Bash console | `migrate`, `seed`, `collectstatic`, `createsuperuser` |
| 5 | Tab **Web** | **Reload** → buka `https://USERNAME.pythonanywhere.com` |

---

## 1. Clone dan pasang (Bash console)

Tab **Consoles** → **Bash**.

```bash
git clone https://github.com/faizbek3991/kelaslive.git
cd kelaslive

# versi Python yang ada:  ls /usr/bin/python3.*
mkvirtualenv --python=/usr/bin/python3.13 kelaslive
pip install -r requirements.txt
```

`github.com` berada dalam allowlist PythonAnywhere, jadi `git clone` berfungsi pada akaun percuma.

Jika `mkvirtualenv` tidak dijumpai, jalankan dahulu:

```bash
echo "source /usr/local/bin/virtualenvwrapper.sh" >> ~/.bashrc && source ~/.bashrc
```

---

## 2. Cipta web app (tab **Web**)

1. **Add a new web app** → **Manual configuration** (bukan "Django" — kita mahu kawalan penuh).
2. Pilih versi Python **yang sama** seperti virtualenv di atas (3.13).
3. Isi:

| Medan | Nilai |
|---|---|
| **Source code** | `/home/USERNAME/kelaslive` |
| **Working directory** | `/home/USERNAME/kelaslive` |
| **Virtualenv** | `/home/USERNAME/.virtualenvs/kelaslive` |

4. Bahagian **Static files**: biarkan kosong. Whitenoise (sudah dalam `MIDDLEWARE`) menghidangkan `/static/` untuk kita.

---

## 3. Fail WSGI

Pada tab **Web**, klik pautan **WSGI configuration file**
(`/var/www/USERNAME_pythonanywhere_com_wsgi.py`).

Padam **semua** kandungan, tampal kandungan [`deploy/pythonanywhere/wsgi.py`](pythonanywhere/wsgi.py),
kemudian tukar tiga perkara:

- `USERNAME` (2 tempat: `path` dan `ALLOWED_HOSTS`/`SITE_URL`)
- `DJANGO_SECRET_KEY` — jana dengan:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(50))"
  ```
- `WHATSAPP` — nombor anda, format `60XXXXXXXXX`

Simpan.

> **Kenapa `SITE_URL` penting?** Nilai itu dipakai untuk `canonical`, `og:url`, JSON-LD `@id`
> dan pautan dalam `/llms.txt`. Kalau salah, Google nampak domain yang tidak wujud dan
> enjin AI memetik URL yang rosak.

---

## 4. Sediakan pangkalan data dan fail statik (Bash console)

```bash
cd ~/kelaslive
workon kelaslive

python manage.py migrate
python manage.py seed                 # 6 kursus, 9 sesi (tarikh relatif HARI INI), 180 tempahan demo
python manage.py collectstatic --noinput
python manage.py createsuperuser      # akaun admin: /admin/
```

`seed` penting walaupun repo membawa `db.sqlite3`: ia menjana semula tarikh sesi
supaya sentiasa **akan datang**, bukan tarikh semasa repo di-commit.

---

## 5. Reload dan uji

Tekan **Reload** pada tab **Web**, kemudian semak:

- `https://USERNAME.pythonanywhere.com` — halaman utama
- `/jadual/` — senarai sesi
- `/llms.txt` dan `/sitemap.xml` — fail mesin
- `/admin/` — log masuk dengan superuser
- **Buat satu tempahan sebenar** — pastikan kad kejayaan keluar dan baki tempat berkurang

Kalau berjaya, anda baru sahaja deploy Django + HTMX + SQLite secara percuma, dengan HTTPS.

---

## Had akaun percuma (ketahui sebelum mengeluh)

| Had | Maksudnya untuk projek ini |
|---|---|
| 1 web app, domain `*.pythonanywhere.com` | Tiada domain sendiri (perlu akaun berbayar) |
| **100 CPU-saat / hari** | Cukup untuk demo & kelas kecil; laman statik tidak makan CPU, tetapi setiap request HTMX makan sedikit |
| 512 MB disk | Projek ini ~5 MB, lega |
| Outbound internet: allowlist sahaja | `git clone` GitHub OK; API luar yang bukan dalam senarai (cth. gateway pembayaran tertentu) akan gagal — semak [senarai allowlist](https://www.pythonanywhere.com/whitelist/) dulu |
| Web app luput jika tidak diperbaharui | Klik **"Run until 3 months from today"** pada tab Web; set peringatan kalendar |
| SQLite | Satu penulis sahaja — elok untuk demo. Untuk trafik sebenar, tukar ke MySQL/Postgres (berbayar) |

Tambahan: halaman admin Django di PythonAnywhere percuma boleh diakses sesiapa yang tahu URL,
jadi jangan simpan data pelajar sebenar di sini. Untuk data sebenar, gunakan pelan berbayar
atau VPS.

---

## Penyelesaian masalah

| Gejala | Punca & ubat |
|---|---|
| `DisallowedHost` | `ALLOWED_HOSTS` dalam WSGI tidak sepadan dengan domain. Mesti `USERNAME.pythonanywhere.com`. |
| Halaman kosong / 502 | Ralat pada import. Semak **Error log** di tab Web; selalunya `ModuleNotFoundError: kelaslive` → `path` dalam WSGI salah. |
| `/static/css/site.css` 404 | `collectstatic` belum dijalankan, atau virtualenv pada tab Web tidak sama dengan yang dipasang `whitenoise`. |
| Borang tempah → `403 CSRF` | `SITE_URL` mesti `https://USERNAME.pythonanywhere.com` (dengan `https`), dan `DEMO_MODE=0`. Jangan set `CSRF_COOKIE_SECURE` jika anda uji melalui `http://`. |
| Template lama selepas edit | PythonAnywhere cache template. Tekan **Reload** setiap kali ubah fail `.html`. |
| `database is locked` | Dua request menulis serentak pada SQLite. Kecilkan jumlah worker, atau tukar ke Postgres. |

---

## Selepas deploy

1. Tambah URL itu pada README repo (bahagian atas) dan pada bio GitHub anda.
2. Hantar `https://USERNAME.pythonanywhere.com/sitemap.xml` ke Google Search Console.
3. Uji dengan `curl` dari luar:
   ```bash
   curl -sI https://USERNAME.pythonanywhere.com | head -5
   curl -s https://USERNAME.pythonanywhere.com/api/kelas.json | head -20
   ```

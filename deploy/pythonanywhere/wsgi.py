"""
WSGI untuk PythonAnywhere.

Cara guna:
  1. Buka tab **Web** → *Add a new web app* → **Manual configuration** → pilih versi Python.
  2. Klik pautan `WSGI configuration file` (biasanya /var/www/USERNAME_pythonanywhere_com_wsgi.py).
  3. Padam SEMUA kandungan fail itu, tampal kandungan fail ini, kemudian tukar:
        USERNAME           → nama pengguna PythonAnywhere anda (ganti SEMUA tempat)
        TUKAR-KEPADA-...   → kunci rahsia sebenar (jana dengan arahan di bawah)
        WHATSAPP           → nombor WhatsApp anda (format 60XXXXXXXXX)
  4. Klik **Reload**.

Jana kunci rahsia dalam Bash console PythonAnywhere:
    python -c "import secrets; print(secrets.token_urlsafe(50))"
"""

import os
import sys

# --- 1. Letakkan projek dalam sys.path -------------------------------------
path = "/home/USERNAME/kelaslive"
if path not in sys.path:
    sys.path.insert(0, path)

# --- 2. Konfigurasi produksi ----------------------------------------------
os.environ["DJANGO_SETTINGS_MODULE"] = "kelaslive.settings"
os.environ["DJANGO_DEBUG"] = "0"
os.environ["DEMO_MODE"] = "0"                       # CSRF penuh dihidupkan
os.environ["DJANGO_SECRET_KEY"] = "TUKAR-KEPADA-KUNCI-PANJANG-RAWAK"
os.environ["ALLOWED_HOSTS"] = "USERNAME.pythonanywhere.com"
os.environ["SITE_URL"] = "https://USERNAME.pythonanywhere.com"
os.environ["WHATSAPP"] = "60123456789"
os.environ["SECURE_SSL_REDIRECT"] = "1"             # HTTP → HTTPS
os.environ["SECURE_HSTS_SECONDS"] = "31536000"      # HSTS 1 tahun

# --- 3. Aplikasi -----------------------------------------------------------
from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()

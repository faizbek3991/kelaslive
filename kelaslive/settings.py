"""Settings for KelasLive — demo booking app (Django + HTMX + SQLite)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-secret-key-kelaslive")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
# Mod demo: benarkan borang HTMX berfungsi melalui proksi pratonton yang membuang cookie.
# Set DEMO_MODE=0 dalam produksi supaya perlindungan CSRF penuh diaktifkan.
DEMO_MODE = os.environ.get("DEMO_MODE", "1") == "1"
# Hos yang dibenarkan: senarai dipisah koma, cth. "kelaslive.pythonanywhere.com,127.0.0.1".
_ALLOWED = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h.strip()]
ALLOWED_HOSTS = _ALLOWED or ["*"]

# Domain awam (untuk CSRF, pautan canonical, OG, JSON-LD). SITE_URL di bawah.
SITE_URL = os.environ.get("SITE_URL", "https://kelaslive.example.com").rstrip("/")

CSRF_TRUSTED_ORIGINS = [
    o for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o
] + [SITE_URL, "https://*.boxcompute.ai", "https://*.boxcompute.cloud"]

if not DEBUG:
    # PythonAnywhere / Render / Nginx menghantar header ini selepas TLS ditamatkan.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
# Pilihan produksi: SECURE_SSL_REDIRECT=1 (HTTP → HTTPS) dan SECURE_HSTS_SECONDS=31536000.
SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "0") == "1"
SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "0"))

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "kelas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "kelaslive.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "kelas.context.site_context",
            ],
        },
    }
]

WSGI_APPLICATION = "kelaslive.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "OPTIONS": {"timeout": 20},
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "ms"
TIME_ZONE = "Asia/Kuala_Lumpur"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage" if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
SITE_NAME = os.environ.get("SITE_NAME", "KelasLive")
TRAINER_NAME = os.environ.get("TRAINER_NAME", "Cikgu Faiz")
WHATSAPP = os.environ.get("WHATSAPP", "60123456789")

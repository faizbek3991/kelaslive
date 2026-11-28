from django.contrib import admin
from django.urls import include, path

from kelas import views as kv

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", kv.sitemap, name="sitemap"),
    path("robots.txt", kv.robots, name="robots"),
    path("llms.txt", kv.llms_txt, name="llms"),
    path("llms-full.txt", kv.llms_full, name="llms_full"),
    path("api/kelas.json", kv.api_kelas, name="api_kelas"),
    path("", include("kelas.urls")),
]

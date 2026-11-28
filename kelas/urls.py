from django.urls import path

from . import views

app_name = "kelas"

urlpatterns = [
    path("", views.utama, name="utama"),
    path("jadual/", views.jadual, name="jadual"),
    path("kursus/<slug:slug>/", views.kursus_detail, name="kursus"),
    path("soalan-lazim/", views.faq_page, name="faq"),
    path("tentang/", views.tentang, name="tentang"),
    path("tempahan/<str:rujukan>/", views.tempahan_siap, name="tempahan_siap"),
    # HTMX
    path("htmx/tapis/", views.htmx_tapis, name="htmx_tapis"),
    path("htmx/baki/<int:pk>/", views.htmx_baki, name="htmx_baki"),
    path("htmx/borang/<int:pk>/", views.htmx_borang, name="htmx_borang"),
    path("htmx/kupon/<int:pk>/", views.htmx_kupon, name="htmx_kupon"),
    path("htmx/tempah/<int:pk>/", views.htmx_tempah, name="htmx_tempah"),
    path("htmx/tunggu/<int:pk>/", views.htmx_tunggu, name="htmx_tunggu"),
    path("htmx/langgan/", views.htmx_langgan, name="htmx_langgan"),
]

from django.contrib import admin

from .models import (Kupon, Kursus, Langgan, SenaraiTunggu, Sesi, Soalan,
                     Tempahan, Testimoni)


@admin.register(Kursus)
class KursusAdmin(admin.ModelAdmin):
    list_display = ("tajuk", "level", "harga", "jam", "aktif")
    prepopulated_fields = {"slug": ("tajuk",)}
    list_editable = ("aktif",)


@admin.register(Sesi)
class SesiAdmin(admin.ModelAdmin):
    list_display = ("kod", "kursus", "mula", "kapasiti", "ditempah", "baki", "aktif")
    list_filter = ("kursus", "aktif")


@admin.register(Tempahan)
class TempahanAdmin(admin.ModelAdmin):
    list_display = ("rujukan", "nama", "emel", "sesi", "jumlah", "status", "dicipta")
    list_filter = ("status", "sesi__kursus")
    search_fields = ("nama", "emel", "rujukan")


admin.site.register([Kupon, Testimoni, Soalan, SenaraiTunggu, Langgan])
admin.site.site_header = "KelasLive — Panel Admin"

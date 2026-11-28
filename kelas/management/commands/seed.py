"""Isi pangkalan data dengan data demo yang realistik (tarikh sentiasa akan datang)."""
import random
from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from kelas.models import (Kupon, Kursus, Langgan, SenaraiTunggu, Sesi, Soalan,
                          Tempahan, Testimoni)

KURSUS = [
    dict(
        tajuk="Excel Produktif: Formula & Pivot Table",
        tagline="Siapkan laporan bulanan dalam 30 minit, bukan 3 jam.",
        level="Pemula", jam=3, harga=89, harga_asaldan=149, emoji="📊",
        warna="#1D6F42",
        untuk_siapa="Eksekutif, admin, guru, usahawan yang guna Excel setiap hari tetapi masih salin-tampal manual.",
        penerangan=(
            "Kelas ini direka untuk anda yang sudah tahu asas Excel tetapi masih berasa lambat. "
            "Kita bina semula satu laporan bulanan sebenar dari kosong: data mentah → formula bersih → "
            "Pivot Table → carta → cetak. Tiada teori berlebihan; setiap minit dihabiskan pada kerja yang "
            "anda akan buat semula pada hari Isnin."
        ),
        hasil=[
            "Tulis formula VLOOKUP/XLOOKUP yang tidak rosak bila data berubah",
            "Bina Pivot Table laporan jualan bulanan dalam 5 minit",
            "Guna SUMIFS, COUNTIFS dan IF bersarang tanpa error",
            "Sediakan template laporan yang boleh diguna semula setiap bulan",
            "Kemas data kotor (ruang, format tarikh, teks bercampur nombor)",
        ],
        silibus=[
            "Pemanasan: 10 formula yang menyelamatkan masa anda",
            "VLOOKUP vs XLOOKUP vs INDEX-MATCH — bila guna yang mana",
            "Membina Pivot Table pertama: jualan ikut cawangan & bulan",
            "Slicer, Timeline dan Pivot Chart untuk laporan interaktif",
            "Kemas data kotor dengan Text-to-Columns, TRIM, DATEVALUE",
            "Amali: bina laporan bulanan lengkap dari fail mentah",
            "Soal jawab terbuka + semakan kerja peserta",
        ],
    ),
    dict(
        tajuk="Power BI: Dashboard Pertama Anda",
        tagline="Dari fail Excel ke dashboard interaktif yang boleh dikongsi bos.",
        level="Pertengahan", jam=3, harga=149, harga_asaldan=229, emoji="📈",
        warna="#F2C811",
        untuk_siapa="Analis, eksekutif, pemilik perniagaan yang perlu memantau KPI tanpa minta laporan setiap minggu.",
        penerangan=(
            "Anda akan bina satu dashboard pengurusan sebenar dari awal hingga terbit: sambung data, "
            "bersihkan dalam Power Query, tulis 5 measure DAX penting, susun visual yang boleh dibaca dalam "
            "3 saat, kemudian terbit dan jadualkan muat semula automatik."
        ),
        hasil=[
            "Sambung data Excel/CSV ke Power BI Desktop",
            "Bersihkan dan gabung jadual dalam Power Query",
            "Tulis measure DAX asas: TOTALYTD, CALCULATE, SAMEPERIODLASTYEAR",
            "Reka dashboard yang boleh difahami dalam 3 saat",
            "Terbit ke Power BI Service dan tetapkan refresh automatik",
        ],
        silibus=[
            "Peta keseluruhan aliran kerja Power BI (5 langkah)",
            "Sambung & gabung data dalam Power Query",
            "Model bintang ringkas: fact vs dimension",
            "DAX asas: SUM, CALCULATE, filter context",
            "Reka bentuk visual: kad KPI, bar, matriks, trellis",
            "Interaksi, tooltip dan butang navigasi",
            "Terbit, kongsi dan jadualkan refresh",
        ],
    ),
    dict(
        tajuk="SQL untuk Analyst: Join, CTE & Window",
        tagline="Tulis SQL yang menjawab soalan perniagaan, bukan sekadar jalan.",
        level="Pertengahan", jam=4, harga=179, harga_asaldan=259, emoji="🗄️",
        warna="#336791",
        untuk_siapa="Eksekutif data, eksekutif IT, penulis laporan yang beralih dari Excel ke pangkalan data.",
        penerangan=(
            "Kelas praktikal ini menggunakan satu pangkalan data jualan contoh dan membawa anda dari SELECT "
            "asas hingga window function yang biasanya soalan temuduga. Setiap topik berakhir dengan soalan "
            "perniagaan sebenar yang perlu anda selesaikan sendiri."
        ),
        hasil=[
            "Sambung jadual dengan INNER/LEFT JOIN tanpa duplication yang salah",
            "Guna CTE untuk memecahkan soalan kompleks kepada langkah",
            "Tulis window function: ROW_NUMBER, LAG, running total",
            "Optimakan query mudah dan faham index",
            "Selesaikan 15 soalan gaya temuduga analis data",
        ],
        silibus=[
            "SELECT, WHERE, ORDER BY — asas yang sering disalah guna",
            "JOIN: dalaman, luaran, dan perangkap duplication",
            "GROUP BY + HAVING: agregat perniagaan",
            "Subquery vs CTE — bila guna yang mana",
            "Window functions: ranking, running total, perbandingan bulan lalu",
            "Kes praktikal: kohort pelanggan & analisis retensi",
            "Soal jawab + peta jalan latihan seterusnya",
        ],
    ),
    dict(
        tajuk="AI untuk Kerja Pejabat",
        tagline="Guna ChatGPT, Copilot & automasi untuk kerja 3 jam jadi 30 minit.",
        level="Pemula", jam=3, harga=99, harga_asaldan=159, emoji="🤖",
        warna="#8B5CF6",
        untuk_siapa="Sesiapa yang mahu lebih produktif dengan AI tetapi tidak mahu membaca 100 prompt di internet.",
        penerangan=(
            "Kelas tanpa jargon ini mengajar aliran kerja AI yang selamat dan boleh dipercayai untuk kerja "
            "harian: menulis e-mel, meringkaskan dokumen panjang, menyediakan minit mesyuarat, menganalisis "
            "data Excel dengan bantuan AI, dan mengautomasikan tugasan berulang — semuanya dengan kawalan "
            "privasi yang betul."
        ),
        hasil=[
            "Tulis prompt berstruktur yang memberi hasil konsisten",
            "Ringkaskan dokumen 30 halaman dalam 2 minit",
            "Analisis data Excel dengan bantuan AI tanpa bocor data sensitif",
            "Bina aliran kerja e-mel/minit mesyuarat berulang",
            "Kenal pasti bila AI boleh dipercayai dan bila tidak",
        ],
        silibus=[
            "Cara model AI sebenarnya bekerja (dalam bahasa manusia)",
            "Struktur prompt: peranan, konteks, format, contoh",
            "Amali: e-mel, laporan, minit mesyuarat, siaran media sosial",
            "AI + Excel: analisis, rumus, pembersihan data",
            "Privasi & PDPA: apa yang tidak boleh dimasukkan",
            "Automasi mudah: templat + alatan tanpa kod",
            "Semakan hasil AI: 5 ujian pantas",
        ],
    ),
    dict(
        tajuk="Excel Lanjutan: Power Query & Automasi",
        tagline="Buang kerja salin-tampal berulang selama-lamanya.",
        level="Lanjutan", jam=4, harga=199, harga_asaldan=289, emoji="⚡",
        warna="#C2410C",
        untuk_siapa="Pengguna Excel berpengalaman yang mahu automasi tanpa belajar pengaturcaraan.",
        penerangan=(
            "Fokus kelas ini satu perkara: menghentikan kerja manual berulang. Anda akan membina satu "
            "saluran data automatik — dari 12 fail cawangan → gabung → bersih → laporan — yang dikemas kini "
            "dengan satu klik setiap bulan."
        ),
        hasil=[
            "Gabung berbilang fail daripada satu folder secara automatik",
            "Bina langkah Power Query yang boleh diulang tanpa error",
            "Tulis formula M asas dan fungsi tersuai ringkas",
            "Guna Data Validation + Tables untuk borang yang selamat",
            "Automasikan laporan berulang dengan satu butang",
        ],
        silibus=[
            "Power Query: konsep 'sekali bina, selamanya guna'",
            "Gabung 12 fail cawangan dalam satu query",
            "Unpivot, merge, append dan custom column",
            "Formula M asas + parameter folder",
            "Jadual, nama dinamik dan struktur fail kerja",
            "Pengenalan makro ringkas untuk butang 'Refresh All'",
            "Amali: bina saluran laporan bulanan penuh",
        ],
    ),
    dict(
        tajuk="Data Storytelling: Slide Yang Meyakinkan",
        tagline="Angka yang sama, tetapi keputusan berpihak kepada cadangan anda.",
        level="Pertengahan", jam=3, harga=129, harga_asaldan=189, emoji="🎯",
        warna="#0EA5E9",
        untuk_siapa="Pengurus, eksekutif, perunding yang perlu membentang data kepada pihak pengurusan.",
        penerangan=(
            "Dashboard yang bagus tidak berguna jika slaid tidak meyakinkan. Kelas ini mengajar struktur "
            "naratif eksekutif: satu mesej utama, tiga bukti data, satu cadangan tindakan — serta cara "
            "memilih carta yang tidak mengelirukan."
        ),
        hasil=[
            "Bina struktur slaid: mesej → bukti → tindakan",
            "Pilih jenis carta yang betul untuk setiap soalan",
            "Tulis tajuk slaid yang menyatakan kesimpulan, bukan topik",
            "Kurangkan 'chart junk' dan sisa kognitif",
            "Bentang 5 minit dengan keyakinan dan data",
        ],
        silibus=[
            "Kenapa kebanyakan slaid data gagal",
            "Struktur naratif: SCQA ringkas untuk eksekutif",
            "Memilih carta: bar, garis, titik, heatmap",
            "Tajuk aktif vs tajuk pasif",
            "Reka bentuk: grid, warna, tipografi dalam PowerPoint",
            "Amali: bina 5 slaid daripada data sebenar",
            "Latihan bentang + maklum balas",
        ],
    ),
]

TESTIMONI = [
    ("Nurul Aisyah", "Eksekutif Kewangan, Shah Alam", "Sebelum kelas, laporan bulanan saya ambil 2 hari. Sekarang 40 minit. Formula XLOOKUP yang diajar terus selesaikan masalah VLOOKUP saya yang rosak.", 5, 0),
    ("Muhammad Haziq", "Analis Data, Kuala Lumpur", "Kelas SQL paling praktikal yang pernah saya hadiri. Window function yang saya tak faham 2 tahun, faham dalam 20 minit.", 5, 2),
    ("Siti Khadijah", "Guru, Johor Bahru", "Cikgu Faiz sabar dan jelas. Kelas kecil buat saya berani tanya soalan bodoh — rupanya ramai juga yang tak tahu.", 5, 0),
    ("Ravin A/L Kumar", "Pemilik PKS, Penang", "Dashboard Power BI pertama saya siap dalam kelas. Minggu berikutnya saya dah guna untuk pantau stok 3 cawangan.", 5, 1),
    ("Farah Nadia", "Eksekutif HR, Cyberjaya", "Rakaman seumur hidup sangat berbaloi. Saya ulang semula bahagian Power Query tiga kali sebelum betul-betul faham.", 5, 4),
    ("Ahmad Zaki", "Pegawai Kerajaan, Putrajaya", "Resit dan sijil terus dihantar, mudah untuk tuntutan HRD Corp. Kelas pula padat, tiada masa terbuang.", 4, 0),
]

SOALAN = [
    ("Berapa harga kelas KelasLive?", "Harga setiap kelas antara RM89 hingga RM249, sekali bayar — sudah termasuk sijil digital dan rakaman seumur hidup.", "Setiap kelas mempunyai harga tersendiri: Excel Produktif RM89, AI untuk Kerja Pejabat RM99, Data Storytelling RM129, Power BI RM149, SQL RM179 dan Excel Lanjutan RM199. Harga ini sekali bayar dan sudah termasuk sijil digital, rakaman penuh serta fail latihan. Tiada yuran tersembunyi.", "Harga", 1),
    ("Adakah kelas dijalankan secara live atau rakaman?", "Kelas dijalankan secara live di Zoom (3–4 jam) dan rakaman penuh dihantar kepada semua peserta dalam 24 jam.", "Semua kelas KelasLive adalah live di Zoom bersama tenaga pengajar, bukan rakaman. Saiz kelas terhad kepada 30 peserta supaya setiap orang boleh bertanya. Rakaman penuh, nota dan fail latihan dihantar dalam 24 jam selepas kelas dan boleh diakses seumur hidup.", "Format Kelas", 1),
    ("Adakah saya mendapat sijil selepas kelas?", "Ya. Setiap peserta menerima sijil penyertaan digital (PDF) dalam 24 jam selepas kelas.", "Sijil digital dalam format PDF dihantar ke e-mel anda dalam 24 jam selepas kelas. Sijil mengandungi nama penuh, tajuk kelas, tarikh dan nama tenaga pengajar — sesuai dimuat naik ke LinkedIn atau disertakan dalam tuntutan latihan majikan (termasuk HRD Corp).", "Sijil", 1),
    ("Perlukah saya buat akaun untuk menempah?", "Tidak. Tempahan mengambil masa kira-kira 30 saat dengan nama, e-mel dan nombor WhatsApp sahaja.", "Tiada akaun diperlukan. Anda hanya mengisi nama penuh, e-mel dan nombor WhatsApp pada borang tempahan. Selepas itu, tempat anda dikunci dan pautan pembayaran FPX/kad dihantar ke e-mel. Rujukan tempahan (contoh KL-A1B2C3) digunakan untuk sebarang pertanyaan.", "Tempahan", 1),
    ("Bilakah saya perlu bayar?", "Bayar selepas anda menghantar borang tempahan — pautan pembayaran dihantar serta-merta ke e-mel anda.", "Tempahan tidak memerlukan bayaran segera. Selepas borang dihantar, sistem menghantar pautan pembayaran FPX atau kad ke e-mel anda. Tempat anda dikunci selama 24 jam. Jika bayaran tidak diterima dalam tempoh itu, tempat dilepaskan kepada senarai tunggu.", "Bayaran", 1),
    ("Boleh saya minta bayaran balik?", "Boleh. Jika anda tidak berpuas hati selepas kelas pertama, kami pulangkan 100% yuran tanpa banyak soalan.", "Dasar bayaran balik KelasLive: beritahu kami dalam 48 jam selepas kelas pertama dan kami pulangkan 100% yuran. Tiada borang panjang — cukup satu e-mel atau mesej WhatsApp dengan nombor rujukan tempahan. Wang dikembalikan dalam 5 hari bekerja.", "Bayaran", 1),
    ("Apa berlaku jika saya tidak dapat hadir?", "Rakaman penuh, nota dan fail latihan tetap dihantar kepada anda dalam 24 jam.", "Kehadiran tidak wajib untuk mendapat manfaat. Semua peserta menerima rakaman penuh, nota dan fail latihan dalam 24 jam selepas kelas, dan akses rakaman tidak mempunyai tarikh luput. Anda juga boleh menyertai sesi soal jawab dalam batch berikutnya secara percuma.", "Format Kelas", 1),
    ("Adakah kelas sesuai untuk pemula sepenuhnya?", "Ya, kelas bertahap 'Pemula' bermula dari asas dan tidak menganggap anda tahu formula apa pun.", "Kelas Excel Produktif dan AI untuk Kerja Pejabat direka untuk pemula — kita mula dari asas dan setiap langkah ditunjuk pada skrin. Untuk kelas SQL, Power BI dan Excel Lanjutan, disyorkan anda sudah biasa dengan Excel asas (formula dan jadual). Jika ragu-ragu, hantar mesej WhatsApp dan kami bantu pilih tahap yang sesuai.", "Format Kelas", 1),
    ("Berapa saiz kelas dan siapa pengajarnya?", "Maksimum 30 peserta setiap batch, diajar sendiri oleh Cikgu Faiz — bukan jurulatih sambilan.", "Setiap batch dihadkan kepada 30 peserta supaya sesi soal jawab dan semakan kerja berkesan. Semua kelas diajar oleh Cikgu Faiz, jurulatih data dengan lebih 1,800 peserta terlatih dalam Excel, SQL, Power BI dan AI sejak 2022.", "Format Kelas", 1),
    ("Adakah resit disediakan untuk tuntutan majikan?", "Ya, resit rasmi dengan butiran syarikat dihantar bersama sijil untuk tuntutan latihan.", "Resit rasmi (PDF) dihantar bersama sijil selepas kelas. Ia mengandungi nama peserta, nama syarikat (jika dinyatakan semasa tempahan), tajuk kelas, tarikh, jumlah dan nombor resit — format yang diterima untuk tuntutan latihan majikan dan HRD Corp.", "Sijil", 1),
]


class Command(BaseCommand):
    help = "Isi data demo KelasLive"

    def handle(self, *args, **opts):
        random.seed(7)
        Tempahan.objects.all().delete()
        SenaraiTunggu.objects.all().delete()
        Sesi.objects.all().delete()
        Kursus.objects.all().delete()
        Soalan.objects.all().delete()
        Testimoni.objects.all().delete()
        Kupon.objects.all().delete()
        Langgan.objects.all().delete()

        hari_ini = timezone.localdate()
        kursus_obj = []
        for i, data in enumerate(KURSUS):
            k = Kursus.objects.create(susunan=i, **data)
            kursus_obj.append(k)

        # Batch: dua gelombang — Disember dan Januari
        gelombang = [
            (hari_ini + timedelta(days=6), time(20, 30)),
            (hari_ini + timedelta(days=13), time(9, 0)),
            (hari_ini + timedelta(days=27), time(20, 30)),
            (hari_ini + timedelta(days=41), time(14, 0)),
        ]
        tz = timezone.get_current_timezone()
        kod_awalan = ["EXC", "PBI", "SQL", "AI", "XLA", "DST"]
        n = 1
        for idx, k in enumerate(kursus_obj):
            for gel in range(2 if idx % 2 == 0 else 1):
                tarikh, jam = gelombang[(idx + gel * 2) % len(gelombang)]
                mula = timezone.make_aware(datetime.combine(tarikh, jam), tz)
                tamat = mula + timedelta(hours=k.jam)
                s = Sesi.objects.create(
                    kursus=k,
                    kod=f"{kod_awalan[idx]}-{mula:%d%m}",
                    mula=mula,
                    tamat=tamat,
                    platform="Zoom Live",
                    kapasiti=30,
                    pautan_kelas="https://zoom.us/j/contoh",
                    rekod=True,
                )
                n += 1
                # peserta demo untuk social proof
                isi = random.randint(16, 29) if gel == 0 else random.randint(6, 18)
                if idx == 5 and gel == 0:
                    isi = 30  # satu batch penuh untuk demo senarai tunggu
                for j in range(isi):
                    Tempahan.objects.create(
                        sesi=s,
                        nama=f"Peserta Demo {j+1}",
                        emel=f"peserta{j+1}.{s.kod.lower()}@contoh.my",
                        telefon="0123456789",
                        jumlah=k.harga,
                        status=Tempahan.SAH,
                    )

        Kupon.objects.create(kod="JIMAT10", peratus=10, had=50)
        Kupon.objects.create(kod="AWAL20", peratus=20, had=20)

        for i, (nama, jawatan, teks, bintang, kursus_idx) in enumerate(TESTIMONI):
            Testimoni.objects.create(
                nama=nama, jawatan=jawatan, teks=teks, bintang=bintang,
                kursus=kursus_obj[kursus_idx], susunan=i,
            )

        for i, (soalan, ringkas, penuh, kategori, susunan) in enumerate(SOALAN):
            Soalan.objects.create(
                soalan=soalan, jawapan_ringkas=ringkas, jawapan=penuh,
                kategori=kategori, susunan=susunan * 10 + i,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Selesai: {Kursus.objects.count()} kursus, {Sesi.objects.count()} sesi, "
            f"{Tempahan.objects.count()} tempahan, {Soalan.objects.count()} FAQ."
        ))

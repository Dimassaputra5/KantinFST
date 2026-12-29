# Lama Berada di Kantin FST: Hasil Kajian dan Simulasi

## UAS · Simulasi antrean dengan SimPy

Dalam **eksperimen sintetis** dengan 125 kedatangan per jam, penambahan penjual keenam menghemat rata-rata 63,7 detik waktu tunggu per orang. Jika enam penjual juga dapat mempersingkat durasi layanan 10%, waktu tunggu turun lagi sekitar 9,4 detik. Biaya perbaikan belum dimodelkan.

Untuk komparasi GUI gunakan eksperimen satu antrean dalam `skenario.py`. Model dua tahap konter dan penjual dalam `simpy_kantin.py` merupakan eksperimen terpisah dengan parameter dan alur berbeda.

| Skenario | Penjual | Layanan rata-rata (detik) | Tunggu ± CI 95% (menit) | Antrean (orang) | Utilisasi | Selesai/jam |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 5 | 120 | 1,372 ± 0,333 | 2,923 | 82,93% | 124,79 |
| S1 | 6 | 120 | 0,311 ± 0,058 | 0,660 | 69,23% | 125,02 |
| S2 | 6 | 108 | 0,155 ± 0,027 | 0,328 | 62,36% | 125,17 |

![Kinerja tiga skenario dalam 30 sesi sintetis](hasil/grafik_skenario.png)

### Menjalankan eksperimen

Jalankan dari direktori utama repositori dengan Python 3.12+ dan uv.

```bash
uv sync --locked
uv run --locked python src/simulasi/skenario.py
uv run --locked python -m unittest discover -s tests -v
```

Sebagai alternatif, jalankan sel **UAS** di akhir [notebook](src/simulasi/kantin.ipynb). Sel ini dapat dijalankan sendiri dari folder proyek atau folder notebook. Setiap eksekusi menulis ulang CSV sintetis dan hasil. Berkas observasi hanya dibaca.

### Fase 1 · Observasi dan asumsi

- [77 pengamatan](data/tabel_durasi.csv) mencatat lama kunjungan, hari dan kelompok jam. Berkas lama dengan 52 catatan merupakan bagian dari data ini. Jangan menggabungkan keduanya.
- [15.133 masukan sintetis](data/kunjungan_sintetis.csv) mewakili 30 sesi Senin–Jumat dari 4 November sampai 15 Desember 2026. Tanggal hanya label replikasi. Setiap baris memuat sumber, tanggal, nomor sesi, ID dalam sesi, detik kedatangan sejak pukul 10.00 dan lama layanan dasar dalam detik. Tidak ada penambahan ukuran sampel lapangan.
- S0 dan S1 memakai perkiraan 5–6 penjual. S2 mempertahankan 6 penjual dan mengalikan durasi layanan setiap orang dengan 0,9. Model mengasumsikan penjual setara, satu antrean FIFO, satu layanan per orang dan tidak ada pembatalan. Apabila pelanggan memilih warung tertentu, asumsi ini bisa membuat waktu tunggu terlalu rendah.
- Sela kedatangan eksponensial rata-rata 28,8 detik memberi beban nominal sekitar 83% pada 5 penjual dengan rata-rata pelayanan 120 detik. Kedua rerata adalah asumsi eksperimen. Model meminjam bentuk log-normal dari kunjungan asli (σ = 0,810095) dan menetapkan μ = ln(120) − σ²/2. Ini menghindari penggunaan seluruh waktu kunjungan sebagai waktu layanan. Bentuk layanan sebenarnya belum diketahui.

### Fase 2 · Model dan pengukuran

[Model SimPy](src/simulasi/model_kantin.py) memproses kedatangan, permintaan satu penjual melalui `simpy.Resource`, waktu layanan dan keluar. [Pengendali eksperimen](src/simulasi/skenario.py) menghitung σ dari CSV asli dan menjalankan ketiga skenario dengan masukan yang sama per sesi. Seed kedatangan adalah 20261215 + 2 × nomor sesi (1–30), seed layanan satu angka lebih besar.

Setiap sesi dimulai kosong tanpa pemanasan. Antrean dan utilisasi dihitung dari total detik menunggu dan detik sibuk dalam jendela 10.00–14.00, dibagi panjang sesi dan, untuk utilisasi, jumlah penjual. Throughput menghitung pengunjung yang selesai sebelum pukul 14.00 per jam. Pengunjung tersisa tetap dilayani agar waktu tunggu dan durasi kunjungan mencakup semua kedatangan sesi.

### Fase 3 · Verifikasi dan interpretasi

- [Pengujian](tests/test_kantin.py) mencakup FIFO, pelayanan paralel, batas jam tutup, validitas masukan, data, seed dan CI. Contoh satu penjual dengan waktu tiba 0, 2, 2 dan layanan 10, 8, 1 detik menghasilkan waktu tunggu 0, 8, 16 detik.
- [90 hasil sesi](hasil/hasil_replikasi.csv) dan [ringkasan](hasil/ringkasan_skenario.csv) memuat rerata serta setengah lebar CI 95% untuk waktu tunggu dan penghematan berpasangan terhadap S0. Rumus CI adalah rerata ± 2,04523 × simpangan baku sampel / √30. CI mengukur ketidakpastian simulasi pada asumsi yang dipilih.
- [Cek durasi](hasil/cek_durasi.csv) menunjukkan 201,89 detik pada S0 dibanding 153,23 detik pada data asli (+31,75%). Cakupan kunjungan lapangan dapat mencakup aktivitas tambahan. Ini pemeriksaan kewajaran terbatas karena bentuk distribusi berasal dari sampel yang sama. Validasi antrean memerlukan pengukuran waktu datang, mulai dan selesai layanan, serta jumlah penjual aktif.
- [Uji sensitivitas](hasil/sensitivitas.csv) menunjukkan waktu tunggu S0 naik dari 0,139 menjadi 41,427 menit ketika permintaan naik dari 80 ke 200 orang per jam. Pada 200 orang per jam, permintaan melampaui kapasitas nominal S0 (150 orang per jam). Ukur laju kedatangan sebelum memakai hasil untuk keputusan operasional.

### Fase 4 · Perbandingan GUI

Ikuti [panduan Warteschlangensimulator](PANDUAN_GUI.md) untuk menjalankan model pembanding dan mengisi tabel Bab 6. Hasil GUI perlu diperoleh dari aplikasi tersebut.

## Analisis awal · Durasi kunjungan hasil observasi

Kantin FST menjadi tempat mahasiswa, staf, dosen, dan pengunjung fakultas membeli makan. Area makan di tempatnya terbatas, dan sebagian besar orang yang diamati membeli makanan dalam bungkus untuk dibawa keluar dari area kantin. Kajian ini mengolah 77 catatan kunjungan untuk menjawab empat hal: berapa lama orang biasanya berada di sana, seperti apa pola kunjungannya, distribusi apa yang paling cocok dengan pola itu, dan apakah pola tersebut dapat dipakai untuk membuat simulasi.

## Temuan Singkat

- Setengah kunjungan berakhir dalam 1 menit 47 detik atau kurang. Sebanyak 56% berakhir dalam 2 menit dan 69% dalam 3 menit.
- Rata-rata kunjungan mencapai 2 menit 33 detik. Angka ini lebih tinggi karena enam kunjungan berlangsung antara 8 menit 2 detik dan 8 menit 50 detik.
- Kunjungan singkat jauh lebih banyak daripada kunjungan panjang. Jumlah kunjungan menurun ketika durasi bertambah, dengan celah kosong pada rentang 6 sampai 8 menit.
- Dari empat distribusi yang dibandingkan (normal, uniform, log-normal, dan eksponensial standar), **log-normal paling sesuai**: AIC 915,55 dan KS D 0,0647. Eksponensial memiliki AIC 930,92, uniform 965,90, dan normal 971,80.
- Simulasi 1.000 kunjungan dari model log-normal menghasilkan rata-rata sekitar 2 menit 29 detik dan median sekitar 1 menit 52 detik; proporsi kunjungan singkat tetap mendekati data asli.

## Latar Belakang

Kantin FST memiliki area makan di tempat yang cukup kecil. Pengunjungnya mayoritas mahasiswa, staf, dosen, dengan sedikit pengunjung dari luar fakultas. Sebagian besar orang yang diamati memilih membeli makanan dalam bungkus dan membawanya keluar dari area kantin. Pola ini membuat kunjungan lebih banyak terjadi di area pembelian dan pengambilan makanan, bukan di meja makan.

Pengelola kantin perlu tahu berapa lama orang berada di area kantin. Informasi itu membantu mengatur antrean, menata ruang, dan memperkirakan seberapa cepat area digunakan. Karena makanan umumnya dibawa keluar, lama kunjungan di sini lebih menggambarkan waktu memilih, membeli, dan menunggu makanan, bukan waktu duduk makan.

Data mencatat lama kunjungan, hari, dan jam pengamatan. Data itu tidak mencatat waktu kedatangan, jumlah orang yang datang bersamaan, atau berapa lama seseorang mengantre. Karena itu, kajian ini membatasi pertanyaannya pada lama tinggal dan pola kunjungan. Pertanyaan tentang jam ramai dan panjang antrean memerlukan data tambahan.

## Data yang Dianalisis

Data yang dianalisis ada di `data/tabel_durasi.csv` dan berisi 77 catatan kunjungan dari hari Senin, Selasa, Kamis, dan Jumat, pada pukul 10.00, 12.00, dan 15.00. Sebarannya belum merata: Kamis mendominasi dengan 41 catatan, lalu Selasa 25 catatan, Senin 6 catatan, dan Jumat 5 catatan. Menurut jam, tercatat 35 kunjungan pada pukul 10.00, 33 pada pukul 12.00, dan 9 pada pukul 15.00.

Setiap catatan berisi lama kunjungan dalam bentuk seperti "1 menit 50 detik". Durasi tersebut diubah menjadi detik agar bisa dihitung. Ringkasan datanya ada di Tabel 1.

**Tabel 1. Ringkasan lama kunjungan**

| Ukuran | Hasil |
| --- | --- |
| Jumlah kunjungan | 77 |
| Kunjungan tercepat | 14 detik |
| Kunjungan terlama | 8 menit 50 detik |
| Rata-rata | 2 menit 33 detik |
| Nilai tengah | 1 menit 47 detik |
| Kuartil bawah (Q1) | 1 menit 1 detik |
| Kuartil atas (Q3) | 3 menit 15 detik |
| Selesai dalam 2 menit | 55,8% |
| Selesai dalam 3 menit | 68,8% |
| Selesai dalam 5 menit | 84,4% |

Nilai tengah adalah durasi yang membagi data menjadi dua bagian sama banyak. Jika semua kunjungan diurutkan dari yang tercepat sampai yang terlama, kunjungan di posisi tengah berlangsung 1 menit 47 detik. Angka ini menggambarkan kunjungan yang biasa terjadi.

Rata-rata lebih tinggi daripada nilai tengah. Sebagian besar pengunjung keluar dalam waktu singkat, tetapi beberapa orang tinggal jauh lebih lama. Enam kunjungan berlangsung antara 8 menit 2 detik dan 8 menit 50 detik. Dengan batas kewajaran statistik Q3 + 1,5 × IQR, yaitu 6 menit 36 detik, keenam catatan itu tergolong pencilan. Catatan tersebut tetap dihitung karena memang terjadi. Tanpa keenamnya, rata-rata turun menjadi sekitar 2 menit 4 detik. Perbedaan ini menunjukkan bahwa rata-rata mudah terangkat oleh sedikit kunjungan panjang, sedangkan nilai tengah lebih stabil untuk menggambarkan kebiasaan sehari-hari.

## Pola Kunjungan

Kajian membandingkan empat kandidat distribusi: **normal**, **uniform**, **log-normal** dengan `loc=0`, dan **eksponensial standar** dengan `loc=0`. Log-normal dan eksponensial dibatasi `loc=0` agar keduanya tidak menggunakan pergeseran lokasi.

Kecocokan diperiksa melalui log-likelihood, AIC/BIC, dan statistik Kolmogorov–Smirnov (KS). AIC/BIC yang lebih kecil menunjukkan model yang lebih disukai dengan mempertimbangkan jumlah parameter; statistik KS `D` yang lebih kecil berarti kurva kumulatif model lebih dekat ke distribusi empiris. Nilai p KS pada tabel dihitung dengan **parametric bootstrap 2.000 replikasi**, dan parameter diestimasi ulang di setiap replikasi.

**Tabel 2. Perbandingan kecocokan empat distribusi**

| Model | Parameter hasil fit | KS D | p-value bootstrap KS |
| --- | --- | ---: | ---: |
| Log-normal (`loc=0`) | `shape = 0,8101`; `scale = 111,14` |  **0,0647** | 0,6037 |
| Eksponensial (`loc=0`) | `scale = 153,23`  | 0,1748 | 0,0010 |
| Uniform | `loc = 14`; `scale = 516` | 0,4188 | 0,0005 |
| Normal | `mean = 153,23`; `std = 129,73` |  0,1835 | 0,0005 |

**Interpretasi.** Log-normal paling sesuai dalam perbandingan ini karena mempunyai AIC terendah dan statistik KS D terkecil. Hasil bootstrap KS juga tidak menolak log-normal pada taraf 5% (`p = 0,6037`), sedangkan normal, uniform, dan eksponensial standar ditolak oleh pemeriksaan tersebut (`p < 0,05`). Ini merupakan dukungan relatif untuk log-normal di antara empat kandidat, bukan bukti bahwa distribusi data pasti log-normal.
Pola data tetap didominasi durasi singkat: 53 dari 77 kunjungan selesai dalam 3 menit atau kurang, sementara 12 kunjungan melewati 5 menit. Enam kunjungan berada di kisaran 8 menit dan termasuk pencilan menurut batas IQR 6 menit 36 detik. Kelompok tersebut berkontribusi pada ekor kanan yang panjang dan perlu dipertahankan dalam analisis karena memang diamati di lapangan.

**Catatan interpretasi uji.** p-value bootstrap yang tidak kecil bukan bukti bahwa model pasti benar. Dengan 77 catatan, hasil ini merupakan dukungan relatif terhadap bentuk distribusi, bukan kepastian mengenai mekanisme yang menghasilkan durasi.

## Hasil Simulasi

Simulasi memakai 1.000 durasi baru dari model log-normal (`shape ≈ 0,8101`, `loc = 0`, `scale ≈ 111,14` detik) dan membandingkannya dengan 77 kunjungan asli. Seed acak ditetapkan agar hasil dapat direproduksi.

**Tabel 3. Perbandingan data asli dan hasil simulasi log-normal**

| Ukuran | Data asli (77 kunjungan) | Simulasi log-normal (1.000 kunjungan) |
| --- | ---: | ---: |
| Rata-rata | 153,23 detik (2 menit 33 detik) | 149,26 detik (2 menit 29 detik) |
| Nilai tengah | 107 detik (1 menit 47 detik) | 111,70 detik (1 menit 52 detik) |
| Kunjungan tercepat | 14 detik | 5,78 detik |
| Kunjungan terlama | 530 detik (8 menit 50 detik) | 1.459,69 detik (24 menit 20 detik) |
| Selesai dalam 2 menit | 55,8% | 54,0% |
| Selesai dalam 3 menit | 68,8% | 75,1% |
| Selesai dalam 5 menit | 84,4% | 89,6% |

Rata-rata dan median hasil simulasi dekat dengan data asli. Proporsi yang selesai dalam 2–5 menit juga berada pada kisaran yang sama, meskipun selisihnya terlihat pada batas 3 dan 5 menit. Simulasi lebih besar daripada sampel asli sehingga nilai ekstrem lebih mungkin muncul; durasi maksimum 24 menit 20 detik adalah keluaran model, bukan pengamatan nyata.

Model log-normal dengan `loc=0` memiliki dukungan positif mulai dekat nol, sehingga simulasi dapat menghasilkan durasi di bawah minimum sampel 14 detik. Nilai minimum yang teramati adalah minimum **dalam sampel**, bukan bukti bahwa durasi di bawah 14 detik mustahil.

Simulasi ini hanya membangkitkan lama kunjungan. Ia tidak memodelkan waktu kedatangan, antrean, atau jumlah pengunjung yang berada di kantin pada saat bersamaan.

## Apa Artinya bagi Kantin

Sebagian besar pengunjung tidak berlama-lama di area kantin. Sekitar 56% kunjungan selesai dalam 2 menit, 69% dalam 3 menit, dan 84% dalam 5 menit. Karena makanan umumnya dibawa keluar, durasi ini lebih menggambarkan alur pembelian dan pengambilan makanan, bukan waktu makan di tempat.

Kelompok yang tinggal lama jumlahnya kecil, tetapi keberadaannya perlu diperhitungkan. Enam kunjungan berlangsung sekitar 8 menit, sementara kunjungan biasa hanya sekitar satu setengah sampai dua menit. Karena area makan di tempat kecil, beberapa kunjungan panjang sudah cukup membuat area terasa penuh.

Simulasi yang ada sekarang baru menghasilkan lama kunjungan. Untuk mengukur berapa banyak orang di kantin pada jam tertentu, berapa tempat duduk yang dibutuhkan, atau seberapa panjang antrean, kantin perlu mencatat waktu kedatangan pengunjung. Data lama kunjungan saja tidak cukup untuk menjawab pertanyaan tersebut.

## Keterbatasan

- Jumlah data 77 catatan dan belum merata antar hari maupun jam. Kamis menyumbang 41 catatan, sedangkan Jumat hanya 5 catatan dan pukul 15.00 hanya 9 catatan.
- Data berasal dari Kantin FST pada beberapa hari dan jam. Pengunjungnya didominasi mahasiswa, sehingga pola ini belum tentu menggambarkan kebiasaan staf dan dosen. Pola kunjungan juga bisa berbeda pada jam sibuk, hari libur, atau kantin lain.
- Enam kunjungan sekitar 8 menit tergolong pencilan menurut IQR dan cukup memengaruhi rata-rata. Karena itu, nilai tengah perlu dibaca bersama rata-rata.
- Data tidak mencatat waktu kedatangan. Kajian ini belum bisa menjelaskan jam ramai, jumlah pengunjung pada waktu yang sama, atau antrean.
- Log-normal lebih disukai berdasarkan AIC, statistik KS, dan p-value bootstrap pada perbandingan empat kandidat. Normal, uniform, dan eksponensial standar tidak sesuai menurut pemeriksaan KS bootstrap; hasil tetap perlu dievaluasi dengan lebih banyak data.

## Kesimpulan

Kunjungan ke Kantin FST didominasi durasi singkat. Nilai tengahnya 1 menit 47 detik, 55,8% kunjungan selesai dalam 2 menit, dan 84,4% selesai dalam 5 menit. Rata-rata 2 menit 33 detik lebih tinggi karena enam kunjungan berlangsung sekitar 8 menit.

Dari empat distribusi yang dibandingkan, **log-normal (`loc=0`) paling disukai** berdasarkan AIC (915,55), statistik KS (D = 0,0647), dan p-value bootstrap KS (0,6037). Eksponensial standar memiliki AIC 930,92; uniform 965,90; dan normal 971,80. Simulasi 1.000 kunjungan dari model log-normal menghasilkan rata-rata 2 menit 29 detik dan median 1 menit 52 detik.

Untuk perencanaan kapasitas, jam sibuk, dan antrean, kajian perlu dilengkapi pencatatan waktu kedatangan serta waktu layanan. Sampel yang lebih seimbang menurut hari dan jam juga diperlukan untuk memperkuat kesimpulan.

## Lampiran: Menjalankan Ulang

Perhitungan dan grafik lengkap ada di `src/simulasi/kantin.ipynb`, dengan data di `data/tabel_durasi.csv` (77 catatan). Proyek memakai Python 3.12.

Cara yang disarankan, memakai `pyproject.toml` dan `uv.lock`:

```bash
uv sync
```

Alternatifnya, memakai `requirements.txt` yang sudah berisi semua paket beserta versinya:

```bash
uv venv
uv pip install -r requirements.txt
```

Setelah itu, buka notebook di VS Code atau Jupyter, lalu pilih kernel atau interpreter dari `.venv`.

Jika dependensi di `pyproject.toml` berubah, perbarui `requirements.txt` dengan:

```bash
uv export --format requirements-txt --no-hashes --no-emit-project -o requirements.txt
```

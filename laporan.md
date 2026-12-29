# LAPORAN PROJECT UAS
**Mata Kuliah Pemodelan dan Simulasi**

**Judul:** Simulasi Antrean dan Pelayanan di Kantin Fakultas Sains dan Teknologi Menggunakan SimPy dan Warteschlangensimulator

*Komparasi Pendekatan Coding (SimPy) dan Tools Simulasi (Warteschlangensimulator)*

**Kelas:** [A / D] · **Kelompok:** [Nomor]

| No | Nama | NIM | Peran Utama |
| --- | --- | --- | --- |
| 1 | [Nama Anggota 1] | [NIM] | [Peran] |
| 2 | [Nama Anggota 2] | [NIM] | [Peran] |
| 3 | [Nama Anggota 3] | [NIM] | [Peran] |
| 4 | [Nama Anggota 4] | [NIM] | [Peran] |

Dosen Pengampu: Juri Pebrianto

**PROGRAM STUDI TEKNIK INFORMATIKA**
**FAKULTAS SAINS DAN TEKNOLOGI**
**UIN SYARIF HIDAYATULLAH JAKARTA**
**2026**

---

## Bab 1 Pendahuluan

### 1.1 Latar Belakang

Kantin Fakultas Sains dan Teknologi (FST) UIN Syarif Hidayatullah Jakarta melayani mahasiswa, staf, dosen, serta pengunjung fakultas pada jam perkuliahan dan jam istirahat. Area makan di tempat di kantin ini berukuran terbatas, sehingga sebagian besar pengunjung membeli makanan dalam bungkus lalu membawanya keluar area kantin. Kondisi tersebut menuntut kapasitas pelayanan penjual yang memadai agar antrean tidak menumpuk pada jam sibuk.

Berdasarkan observasi awal terhadap 77 kunjungan di Kantin FST (`data/tabel_durasi.csv`), lama kunjungan didominasi durasi singkat dengan nilai tengah 1 menit 47 detik (107 detik); sebanyak 55,8% kunjungan selesai dalam 2 menit dan 68,8% selesai dalam 3 menit. Namun, rata-rata lama kunjungan lebih tinggi, yaitu 2 menit 33 detik (153,23 detik), karena terdapat 12 kunjungan yang melewati 5 menit dan 6 kunjungan di kisaran 8 menit (482–530 detik). Pola menurut jam pengamatan juga menunjukkan durasi kunjungan pada pukul 12.00 (rata-rata 3 menit 16 detik; median 2 menit 17 detik) lebih panjang dibandingkan pukul 10.00 (rata-rata 2 menit 8 detik; median 1 menit 39 detik) maupun pukul 15.00 (rata-rata 1 menit 36 detik; median 1 menit 2 detik).

Data lama kunjungan saja belum cukup untuk mengukur panjang antrean, waktu tunggu, utilisasi penjual, maupun dampak penambahan jumlah penjual dan percepatan layanan. Oleh karena itu, kajian ini membangun model simulasi antrean satu baris bersama (FIFO) untuk membandingkan tiga skenario kapasitas dan efisiensi layanan: acuan 5 penjual (`S0`), penambahan menjadi 6 penjual (`S1`), serta 6 penjual dengan percepatan waktu layanan 10% (`S2`), beserta uji sensitivitas laju kedatangan. Model yang sama dibangun pada dua pendekatan berbeda, yaitu pendekatan *coding* menggunakan **SimPy** (Python) dan perangkat simulasi berbasis GUI menggunakan **Warteschlangensimulator**, guna membandingkan kesesuaian hasil serta proses pengembangannya.

### 1.2 Rumusan Masalah

1. Bagaimana karakteristik distribusi lama kunjungan pengunjung di Kantin FST berdasarkan data observasi?
2. Berapa estimasi waktu tunggu, panjang antrean, utilisasi penjual, dan *throughput* Kantin FST pada kondisi acuan 5 penjual (`S0`) dalam horizon operasi 4 jam (pukul 10.00–14.00)?
3. Seberapa efektif penambahan kapasitas menjadi 6 penjual (`S1`) dan percepatan durasi layanan sebesar 10% (`S2`) dalam menurunkan waktu tunggu dan antrean, serta bagaimana kepekaan sistem terhadap perubahan laju kedatangan (80, 125, 150, dan 200 pengunjung/jam)?
4. Bagaimana perbandingan hasil dan proses pengembangan model simulasi yang sama antara pendekatan *coding* (SimPy) dan perangkat GUI (Warteschlangensimulator)?

### 1.3 Tujuan

1. Mengidentifikasi distribusi probabilitas yang paling sesuai untuk menggambarkan bentuk sebaran durasi kunjungan di Kantin FST melalui pengujian kecocokan (*goodness-of-fit*).
2. Membangun model simulasi kejadian diskrit untuk mengevaluasi waktu tunggu, panjang antrean, utilisasi penjual, dan *throughput* pada skenario acuan `S0` (5 penjual).
3. Membandingkan efektivitas skenario perbaikan `S1` (6 penjual) dan `S2` (6 penjual dengan percepatan layanan 10%) serta menguji sensitivitas sistem pada empat tingkat laju kedatangan.
4. Membandingkan pendekatan berbasis kode (SimPy) dan perangkat simulasi GUI (Warteschlangensimulator) dari sisi akurasi hasil maupun pengalaman pengembangan model.

### 1.4 Batasan dan Asumsi

| Aspek | Batasan / Asumsi yang Ditetapkan |
| --- | --- |
| Lokasi & cakupan observasi | Pengamatan dilakukan di Kantin FST pada empat hari (Senin, Selasa, Kamis, Jumat) dan tiga jendela waktu (pukul 10.00, 12.00, dan 15.00) dengan total 77 catatan (`data/tabel_durasi.csv`). |
| Entitas yang dimodelkan | Pengunjung dianggap homogen (satu tipe pelanggan), tanpa pembedaan status pengunjung, jenis menu, prioritas khusus, ukuran *batch* (>1), maupun pembatalan antrean (*balking/reneging*). |
| Struktur antrean hipotetis | Model menggunakan **satu antrean bersama FIFO** (*single pooled queue*) berkapasitas tidak dibatasi dengan **satu penjual per pelanggan**. Di lapangan, penjual dapat memiliki menu dan antrean masing-masing sehingga model ini merupakan eksperimen kapasitas hipotetis. |
| Kapasitas pelayan & skenario | Tiga skenario utama yang diuji: `S0` (5 penjual, rerata layanan target 120 detik), `S1` (6 penjual, rerata layanan target 120 detik), dan `S2` (6 penjual, rerata layanan target 108 detik atau lebih cepat 10% dari `S1`). |
| Proses kedatangan (asumsi) | Karena dataset observasi tidak mencatat waktu kedatangan, sela antar-kedatangan dimodelkan berdistribusi eksponensial (proses Poisson) dengan rerata utama **28,8 detik** (`125` pengunjung/jam) dan uji sensitivitas pada **80, 125, 150, dan 200 pengunjung/jam** (sela rerata 45; 28,8; 24; dan 18 detik). |
| Waktu layanan (terpisah dari durasi kunjungan) | Dataset observasi hanya mencatat durasi total kunjungan (bukan waktu layanan murni). Karena itu, hanya parameter bentuk (`σ = 0,810095`, simpangan baku logaritma durasi) yang diturunkan dari observasi, sedangkan rerata waktu layanan diasumsikan terpisah sebesar **120 detik** (`S0` dan `S1`) atau **108 detik** (`S2`). Waktu persiapan, perpindahan, dan pascalayanan diasumsikan nol. |
| Horizon, aturan berhenti, & replikasi | Simulasi dimulai dalam keadaan kosong tanpa periode pemanasan (*warm-up = 0*) selama horizon **4 jam (`14.400` detik, pukul 10.00–14.00)**. Kedatangan dihentikan saat detik `14.400`, sedangkan pelanggan yang sudah masuk tetap dilayani sampai keluar. Dijalankan **30 replikasi independen** (diberi label tanggal sintetis hari kerja Senin–Jumat yang berakhir `2026-12-15`) dengan aliran bilangan acak berpasangan (*Common Random Numbers*) lintas skenario. |

---

## Bab 2 Deskripsi Sistem dan Model Konseptual

### 2.1 Sistem yang Diamati

| Komponen | Deskripsi |
| --- | --- |
| Lokasi & waktu | Kantin FST UIN Syarif Hidayatullah Jakarta; pengamatan pada Senin, Selasa, Kamis, dan Jumat (pukul 10.00, 12.00, dan 15.00); sesi simulasi merepresentasikan 4 jam operasi (10.00–14.00). |
| Entitas | Pengunjung kantin (satu tipe pelanggan: mahasiswa, staf, dosen, dan pengunjung fakultas). |
| Pelayan (*resource*) | Grup penjual berkapasitas **5 penjual** (`S0`) atau **6 penjual** (`S1` dan `S2`), dengan aturan satu penjual melayani satu pengunjung. |
| Antrean & disiplin | Satu antrean bersama dengan disiplin **FIFO** (*First-In, First-Out*) dan kapasitas antrean tak terbatas. |
| Kejadian (*event*) | Pengunjung datang (`datang`), mulai dilayani penjual (`mulai`), selesai layanan dan keluar sistem (`keluar`), serta penutupan kedatangan pada akhir sesi (`t = 14.400` detik). |
| Ukuran kinerja | (1) Rata-rata waktu tunggu dalam menit beserta CI 95% (Student-t, `df = 29`, `t = 2,04523`), mencakup nilai nol dan pengunjung yang mulai dilayani setelah tutup; (2) rata-rata panjang antrean berbobot waktu selama `14.400` detik (orang, tidak termasuk yang sedang dilayani); (3) utilisasi penjual (%) sampai jam tutup; (4) *throughput* (pengunjung yang keluar **sebelum** detik `14.400` dibagi 4 jam); serta (5) rata-rata durasi kunjungan total (detik) sebagai pemeriksaan kewajaran terhadap observasi. |

### 2.2 Model Konseptual

Alur perpindahan entitas pada sistem pelayanan Kantin FST dimodelkan sebagai sistem antrean multi-pelayan (*M/G/c*) satu antrean bersama, sebagaimana diimplementasikan pada `src/simulasi/model_kantin.py` dan direplikasi pada `PANDUAN_GUI.md`.

```mermaid
flowchart LR
    A["Source · Pengunjung Datang"] --> B["Antrean Bersama (FIFO)"]
    B --> C["Pelayanan Penjual (5 atau 6 penjual)"]
    C --> D["Exit · Selesai & Keluar"]
```

*Gambar 2.1 Diagram model konseptual antrean satu baris bersama (FIFO) Kantin FST*

Ringkasan rancangan skenario yang dimodelkan pada sistem tersebut:

| Skenario | Jumlah Penjual | Faktor Layanan | Rerata Target Layanan | Tujuan Evaluasi |
| --- | ---: | ---: | ---: | --- |
| `S0` | 5 | `1,0` | 120 detik | Kondisi acuan berdasarkan batas bawah perkiraan jumlah penjual. |
| `S1` | 6 | `1,0` | 120 detik | Menguji dampak penambahan kapasitas ke batas atas perkiraan (6 penjual). |
| `S2` | 6 | `0,9` | 108 detik | Menguji dampak kombinasi 6 penjual dan percepatan waktu layanan 10% dibanding `S1`. |

Selain ketiga skenario utama pada laju kedatangan `125` pengunjung/jam (`ANTAR_DATANG = 28,8` detik), rancangan eksperimen pada `src/simulasi/skenario.py` juga menyertakan uji sensitivitas untuk melihat perilaku `S0`, `S1`, dan `S2` pada laju kedatangan `80`, `125`, `150`, dan `200` pengunjung/jam.

### 2.3 Paradigma Simulasi

Penelitian ini menggunakan paradigma **Discrete-Event Simulation (DES)** atau simulasi kejadian diskrit. Pemilihan DES didasarkan pada sifat sistem Kantin FST sebagai berikut:

- **Perubahan status terjadi pada waktu diskrit:** Jumlah pengunjung yang mengantre dan jumlah penjual yang sibuk hanya berubah saat terjadi kejadian tertentu (kedatangan pengunjung, mulai pelayanan, selesai pelayanan, dan penutupan jam kedatangan).
- **Sesuai untuk analisis antrean dan kapasitas pelayan:** DES memungkinkan pencatatan waktu tunggu per pengunjung, integrasi panjang antrean berbobot waktu, utilisasi pelayan selama horizon 4 jam, serta penerapan teknik *Common Random Numbers* agar pembandingan `S0`, `S1`, dan `S2` memakai urutan kedatangan yang identik per replikasi.
- **Lebih tepat dibanding paradigma lain untuk kajian ini:** *Monte Carlo* statis hanya mensimulasikan sebaran durasi tanpa interaksi antrean; *System Dynamics* berfokus pada aliran kontinu tingkat makro; sedangkan *Agent-Based Modeling* membutuhkan data perilaku individu dan tata ruang detail yang belum tercatat dalam observasi.

---

## Bab 3 Data dan Pengolahan Data

### 3.1 Pengumpulan Data

| Aspek | Keterangan |
| --- | --- |
| Metode | Observasi langsung lama keberadaan pengunjung di area Kantin FST (pencatatan durasi dalam satuan menit dan detik). |
| Jadwal pengambilan | Empat hari pengamatan (Senin, Selasa, Kamis, dan Jumat) pada tiga jendela waktu: pukul 10.00, 12.00, dan 15.00 ([lengkapi tanggal observasi]). |
| Jumlah observasi | 52 catatan pada berkas awal (`data/data_durasi.csv`) dan 77 catatan pada berkas lengkap (`data/tabel_durasi.csv`). |
| Variabel yang dicatat | Lama kunjungan (`Durasi`), hari pengamatan (`Hari`), dan jendela jam pengamatan (`Jam` / `Waktu`). |
| Data masukan sintetis | Untuk keperluan simulasi 30 sesi berpasangan, `src/simulasi/skenario.py` juga menghasilkan berkas `data/kunjungan_sintetis.csv` (`sumber = "SINTETIS"`) yang terpisah dari 77 data observasi asli. |
| Catatan keterbatasan data | Waktu kedatangan per pengunjung, waktu tunggu aktual, waktu layanan murni, dan jenis pesanan tidak dicatat selama observasi. |
| Lokasi file di proyek / Drive | `data/data_durasi.csv`, `data/tabel_durasi.csv`, `src/simulasi/kantin.ipynb`, `src/simulasi/model_kantin.py`, dan `src/simulasi/skenario.py` ([tautan folder Drive]). |

### 3.2 Struktur Dataset Raw

Folder `data/` memuat dua berkas observasi asli: berkas pengumpulan awal `data/data_durasi.csv` (52 baris) dan berkas lengkap `data/tabel_durasi.csv` (77 baris) yang menambahkan 25 catatan hari Kamis (16 catatan pada `JAM 10` dan 9 catatan pada `JAM 12`). Pengolahan dan pemodelan input memakai `data/tabel_durasi.csv` dengan struktur kolom berikut:

| Kolom | Tipe Awal | Contoh Nilai | Keterangan |
| --- | --- | --- | --- |
| `Durasi` | `string` (`object`) | `53 detik`, `1 menit`, `1 menit 50 detik`, `5 menit 06 detik` | Lama kunjungan pengunjung di area kantin dalam teks bahasa Indonesia. |
| `Hari` | `string` (`object`) | `Senin`, `Selasa`, `Kamis`, `Jumat` | Hari pelaksanaan observasi. |
| `Waktu` | `string` (`object`) | `JAM 10`, `JAM 12`, `JAM 15` | Jendela jam pengamatan (pada berkas awal `data/data_durasi.csv` kolom ini bernama `Jam`). |

### 3.3 Data Cleaning dan Preprocessing

Pembersihan dan pemeriksaan data dilakukan pada `src/simulasi/kantin.ipynb` (analisis eksploratif & uji distribusi) serta diulang secara ketat pada fungsi `observasi()` di `src/simulasi/skenario.py` (validasi format penuh dengan *regex* dan pemeriksaan nilai durasi > 0).

| No | Masalah yang Ditemukan | Tindakan | Baris Terdampak |
| --- | --- | --- | --- |
| 1 | Data kosong (*missing values*) | Pemeriksaan `df.info()` pada seluruh kolom; tidak ditemukan nilai kosong sehingga tidak ada baris yang dihapus. | 0 dari 77 |
| 2 | Perbedaan nama kolom & kelengkapan berkas | Menyatukan analisis pada `data/tabel_durasi.csv` (77 baris, kolom `Waktu`) yang menggabungkan 52 baris awal (`data/data_durasi.csv`, kolom `Jam`) dengan 25 catatan tambahan hari Kamis. | 25 baris tambahan |
| 3 | Format teks durasi tidak seragam (`"53 detik"`, `"1 menit"`, `"5 menit 06 detik"`) | Parsing seluruh teks durasi menjadi bilangan bulat dalam satuan **detik** (`int64`, `menit * 60 + detik`) dengan validasi pola ketat dan memastikan setiap nilai > 0. | 77 dari 77 |
| 4 | Pencilan (*outlier*) pada ekor kanan | Deteksi dengan metode IQR (`Q1 = 61` dtk, `Q3 = 195` dtk, `IQR = 134` dtk, batas atas `Q3 + 1,5 × IQR = 396` dtk atau 6 menit 36 detik). Ditemukan 6 kunjungan antara 482–530 detik (8 menit 2 detik hingga 8 menit 50 detik). Keenam catatan **tetap dipertahankan** karena merupakan kejadian nyata di lapangan. | 6 baris (dipertahankan) |
| 5 | Ketiadaan kolom waktu antar-kedatangan dan waktu layanan terpisah | Tidak dapat diturunkan langsung dari observasi; ditangani dengan memisahkan parameter bentuk sebaran (`σ` dari data asli) dan asumsi rerata antar-kedatangan serta rerata waktu layanan pada tahap pemodelan. | – |

Ringkasan jumlah data: **77 baris raw → 77 baris bersih** (seluruh baris valid dan positif; kode pengolahan tersedia pada `src/simulasi/kantin.ipynb` dan fungsi `observasi()` pada `src/simulasi/skenario.py`).

Daftar 6 kunjungan yang melewati batas kewajaran IQR (`> 396` detik):

| Durasi (detik) | Durasi (menit & detik) | Hari | Waktu |
| ---: | --- | --- | --- |
| 530 | 8 menit 50 detik | Kamis | JAM 10 |
| 518 | 8 menit 38 detik | Kamis | JAM 12 |
| 508 | 8 menit 28 detik | Jumat | JAM 12 |
| 500 | 8 menit 20 detik | Kamis | JAM 12 |
| 492 | 8 menit 12 detik | Kamis | JAM 12 |
| 482 | 8 menit 2 detik | Selasa | JAM 12 |

### 3.4 Statistik Deskriptif

#### a. Ringkasan Keseluruhan (`n = 77`)

| Variabel | n | Rata-rata | Median | Std. dev (sampel) | Q1 | Q3 | Min | Maks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lama kunjungan (detik) | 77 | 153,23 | 107,00 | 130,59 | 61,00 | 195,00 | 14 | 530 |
| Lama kunjungan (menit) | 77 | 2,55 | 1,78 | 2,18 | 1,02 | 3,25 | 0,23 | 8,83 |

*(Catatan: simpangan baku populasi/MLE `ddof=0` pada estimasi distribusi normal bernilai 129,73 detik. Tanpa 6 pencilan sekitar 8 menit, rata-rata turun dari 2 menit 33 detik menjadi sekitar 2 menit 4 detik.)*

Proporsi kumulatif lama kunjungan:

| Batas Durasi | Jumlah Kunjungan | Proporsi |
| --- | ---: | ---: |
| ≤ 2 menit (120 detik) | 43 | 55,8% |
| ≤ 3 menit (180 detik) | 53 | 68,8% |
| ≤ 5 menit (300 detik) | 65 | 84,4% |
| > 5 menit (300 detik) | 12 | 15,6% |

Sebaran data menceng ke kanan (*right-skewed*): setengah kunjungan selesai dalam 1 menit 47 detik atau kurang, sedangkan ekor kanan memanjang hingga 8 menit 50 detik dengan celah kosong di rentang 6 hingga 8 menit.

#### b. Ringkasan Menurut Hari dan Jam Pengamatan

| Hari | Jumlah | Rata-rata (detik) | Median (detik) | Maks (detik) | Selesai ≤ 2 mnt | Kunjungan > 5 mnt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Senin | 6 | 50,17 | 46,0 | 103 | 100,0% | 0 |
| Selasa | 25 | 126,92 | 80,0 | 482 | 68,0% | 2 |
| Kamis | 41 | 183,98 | 137,0 | 530 | 39,0% | 9 |
| Jumat | 5 | 156,40 | 66,0 | 508 | 80,0% | 1 |

| Jam Pengamatan | Jumlah | Rata-rata (detik) | Median (detik) | Std. dev (detik) | Min (detik) | Maks (detik) | Selesai ≤ 2 mnt | Kunjungan > 5 mnt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| JAM 10 | 35 | 127,71 | 99,0 | 104,82 | 20 | 530 | 65,7% | 3 |
| JAM 12 | 33 | 195,79 | 137,0 | 152,27 | 42 | 518 | 39,4% | 8 |
| JAM 15 | 9 | 96,44 | 62,0 | 92,78 | 14 | 306 | 77,8% | 1 |

Jumlah catatan antar hari dan jam belum merata (Kamis 41 catatan, Selasa 25, Senin 6, Jumat 5; `JAM 10` 35, `JAM 12` 33, `JAM 15` 9), sehingga angka tersebut menunjukkan jumlah sampel observasi, bukan volume kedatangan. Sinyal terkuat dari data adalah `JAM 12` memiliki durasi lebih panjang serta memuat 8 dari 12 kunjungan > 5 menit dan 5 dari 6 pencilan sekitar 8 menit.

| *[Tempel histogram & boxplot distribusi lama kunjungan dari `src/simulasi/kantin.ipynb` di sini]* |
| --- |

*Gambar 3.1 Histogram dan boxplot lama kunjungan pengunjung Kantin FST (`n = 77`)*

### 3.5 Input Modeling (Fitting Distribusi)

#### a. Perbandingan Empat Kandidat Distribusi Durasi (`n = 77`)

Pengujian kecocokan dilakukan terhadap empat kandidat distribusi pada `src/simulasi/kantin.ipynb` menggunakan *Maximum Likelihood Estimation* (MLE), kriteria AIC/BIC, serta uji Kolmogorov–Smirnov (KS) dengan **parametric bootstrap 2.000 replikasi** (parameter diestimasi ulang pada tiap replikasi). Log-normal dan eksponensial dibatasi pada `loc = 0`.

| Distribusi | Parameter Hasil Fit | Log-likelihood | AIC | BIC | KS `D` | p-value Bootstrap KS |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Log-normal (`loc = 0`)** | `shape (σ) = 0,8101`; `scale = 111,14` dtk | **-455,77** | **915,55** | **920,24** | **0,0647** | **0,6037** |
| Eksponensial (`loc = 0`) | `scale = 153,23` dtk | -464,46 | 930,92 | 933,27 | 0,1748 | 0,0010 |
| Uniform | `loc = 14,00`; `scale = 516,00` dtk | -480,95 | 965,90 | 970,59 | 0,4188 | 0,0005 |
| Normal | `mean = 153,23`; `std = 129,73` dtk | -483,90 | 971,80 | 976,49 | 0,1835 | 0,0005 |

**Alasan pemilihan distribusi:**

- **Log-normal (`loc = 0`) terpilih** karena memiliki AIC terendah (`915,55`), BIC terendah (`920,24`), dan statistik KS `D` terkecil (`0,0647`).
- Pada taraf signifikansi 5%, uji bootstrap KS tidak menolak log-normal (`p = 0,6037`), sedangkan eksponensial (`p = 0,0010`), normal (`p = 0,0005`), dan uniform (`p = 0,0005`) ditolak.
- Bentuk log-normal yang bernilai positif dan menceng ke kanan sesuai dengan karakter data empiris. Hasil ini menjadi dukungan relatif terbaik di antara empat kandidat pada sampel `n = 77`, bukan kepastian mutlak atas distribusi populasi.

| *[Tempel grafik diagnostik perbandingan empat distribusi (PDF, CDF, Q–Q plot) dari `src/simulasi/kantin.ipynb` di sini]* |
| --- |

*Gambar 3.2 Perbandingan kurva diagnostik empat kandidat distribusi terhadap data observasi*

#### b. Parameter Input yang Digunakan pada Model Simulasi

Berdasarkan hasil *input modeling* di atas serta rancangan pada `src/simulasi/model_kantin.py`, `src/simulasi/skenario.py`, dan `PANDUAN_GUI.md`, parameter input untuk SimPy dan Warteschlangensimulator ditetapkan secara konsisten sebagai berikut:

| Variabel Input | Sumber | Distribusi | Parameter di Python (`model_kantin.py`) | Parameter di Warteschlangensimulator |
| --- | --- | --- | --- | --- |
| Bentuk sebaran layanan (`σ`) | Estimasi dari `data/tabel_durasi.csv` (`n = 77`) | Log-normal | `σ = pstdev(ln(durasi)) = 0,810095` | Tersirat pada simpangan baku log-normal |
| Waktu layanan `S0` & `S1` | Bentuk `σ` dari data + asumsi rerata layanan 120 dtk | Log-normal | `lognormvariate(μ, σ)` dengan `μ = ln(120) − σ²/2 = 4,459365`, `σ = 0,810095` | `LogNormalDist(120; 115,571772)` (rerata 120 dtk, std 115,571772 dtk) |
| Waktu layanan `S2` (percepatan 10%) | Faktor `0,9` dari layanan `S1` | Log-normal | `0,9 × layanan(S1)` (setara rerata 108 dtk, `σ = 0,810095`) | `LogNormalDist(108; 104,014595)` (rerata 108 dtk, std 104,014595 dtk) |
| Waktu antar-kedatangan utama | Asumsi laju 125 pengunjung/jam | Eksponensial | `expovariate(1 / 28,8)` (rerata `28,8` detik) | `ExpDist(28,8)` (rerata `28,8` detik) |
| Uji sensitivitas antar-kedatangan | Asumsi laju 80, 125, 150, dan 200 pengunjung/jam | Eksponensial | `expovariate(1 / antar)` dengan `antar` = `45`; `28,8`; `24`; `18` detik | `ExpDist(45)`, `ExpDist(28,8)`, `ExpDist(24)`, `ExpDist(18)` |

Penetapan parameter log-normal yang ekuivalen antara parameter skala logaritmik `(μ, σ)` di Python dan parameter skala asli `(rerata, simpangan baku)` di Warteschlangensimulator memastikan kedua perangkat menyimulasikan distribusi waktu layanan yang sama persis.

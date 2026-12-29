# LAPORAN PROJECT UAS
**Mata Kuliah Pemodelan dan Simulasi**

**Judul:** Simulasi Antrean dan Pelayanan di Kantin Fakultas Sains dan Teknologi Menggunakan SimPy dan [Nama Tool GUI]

*Komparasi Pendekatan Coding (SimPy) dan Tools Simulasi ([Nama Tool GUI])*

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

Kantin Fakultas Sains dan Teknologi (FST) UIN Syarif Hidayatullah Jakarta melayani mahasiswa, staf, dosen, serta pengunjung fakultas pada jam perkuliahan dan jam istirahat. Area makan di tempat di kantin ini berukuran terbatas, sehingga sebagian besar pengunjung membeli makanan dalam bungkus lalu membawanya keluar area kantin. Kondisi ini membuat kelancaran alur pelayanan di konter dan stan penjual menjadi faktor utama agar tidak terjadi penumpukan pengunjung.

Berdasarkan observasi awal terhadap 77 kunjungan di Kantin FST (`data/tabel_durasi.csv`), lama kunjungan didominasi durasi singkat dengan nilai tengah 1 menit 47 detik (107 detik); sebanyak 55,8% kunjungan selesai dalam 2 menit dan 68,8% selesai dalam 3 menit. Namun, rata-rata lama kunjungan lebih tinggi, yaitu 2 menit 33 detik (153,23 detik), karena terdapat 12 kunjungan yang melewati 5 menit dan 6 kunjungan di kisaran 8 menit (482–530 detik). Pola menurut jam pengamatan juga menunjukkan durasi kunjungan pada pukul 12.00 (rata-rata 3 menit 16 detik; median 2 menit 17 detik) jauh lebih panjang dibandingkan pukul 10.00 (rata-rata 2 menit 8 detik; median 1 menit 39 detik) maupun pukul 15.00 (rata-rata 1 menit 36 detik; median 1 menit 2 detik).

Data durasi kunjungan saja belum cukup untuk menilai panjang antrean, waktu tunggu, tingkat utilisasi pelayan, maupun dampak penambahan konter saat beban pengunjung meningkat. Oleh karena itu, diperlukan pemodelan dan simulasi antrean dua tahap (konter dan stan penjual) untuk mengevaluasi kinerja sistem pelayanan kantin pada berbagai skenario beban. Selain membangun model berbasis kode dengan SimPy (Python), kajian ini membandingkannya dengan pendekatan berbasis antarmuka grafis (*GUI simulation tool*) agar keunggulan dan keterbatasan kedua pendekatan dapat dinilai secara objektif.

### 1.2 Rumusan Masalah

1. Bagaimana karakteristik distribusi lama kunjungan pengunjung di Kantin FST berdasarkan data observasi?
2. Berapa estimasi waktu tunggu, panjang antrean, utilisasi konter dan penjual, serta *throughput* sistem pelayanan Kantin FST pada berbagai skenario jumlah konter dan beban kedatangan?
3. Seberapa efektif penambahan kapasitas konter (dari 1 konter menjadi 2 konter dengan 6 penjual) dalam menurunkan antrean dan waktu tunggu pada beban ramai?
4. Bagaimana perbandingan hasil dan proses pengembangan model simulasi yang sama antara pendekatan *coding* (SimPy) dan perangkat simulasi berbasis GUI ([Nama Tool GUI])?

### 1.3 Tujuan

1. Mengidentifikasi distribusi probabilitas yang paling sesuai untuk memodelkan durasi kunjungan di Kantin FST melalui pengujian kecocokan (*goodness-of-fit*).
2. Membangun model simulasi kejadian diskrit untuk mengukur waktu tunggu, panjang antrean, utilisasi pelayan, dan *throughput* pada sistem pelayanan konter dan stan penjual Kantin FST.
3. Mengevaluasi dampak perubahan kapasitas konter (1 konter vs 2 konter) dan perbedaan pola durasi antar jendela jam terhadap kinerja pelayanan kantin.
4. Membandingkan pendekatan berbasis kode (SimPy) dan perangkat simulasi GUI ([Nama Tool GUI]) dari sisi kesesuaian hasil maupun pengalaman pengembangan model.

### 1.4 Batasan dan Asumsi

| Aspek | Batasan / Asumsi yang Ditetapkan |
| --- | --- |
| Lokasi & cakupan data | Pengamatan dilakukan di Kantin FST pada empat hari (Senin, Selasa, Kamis, Jumat) dan tiga jendela waktu (pukul 10.00, 12.00, dan 15.00) dengan total 77 catatan (`data/tabel_durasi.csv`). |
| Entitas yang dimodelkan | Pengunjung dianggap homogen (tidak dibedakan antara mahasiswa, dosen, staf, atau tamu, maupun jenis pesanan dibungkus dan makan di tempat). |
| Alur & disiplin antrean | Setiap pengunjung mengikuti alur berurutan dari kedatangan, antrean konter, layanan konter, menuju penjual, layanan penjual, lalu keluar dengan disiplin antrean FIFO (*First-In, First-Out*). Tidak ada pengunjung yang membatalkan antrean (*balking/reneging*). |
| Kapasitas pelayan | Konter dimodelkan berkapasitas 1 atau 2 pelayan identik; stan penjual dimodelkan sebanyak 6 pelayan identik dalam satu antrean bersama (FIFO). |
| Proses kedatangan | Karena dataset observasi hanya mencatat total durasi kunjungan dan belum mencatat waktu kedatangan aktual, kedatangan pengunjung dimodelkan sebagai proses Poisson (waktu antar-kedatangan berdistribusi eksponensial) dengan laju skenario per jam. |
| Pembagian durasi layanan | Total durasi kunjungan hasil *fitting* distribusi dari dataset dipakai sebagai proksi waktu layanan gabungan, lalu dibagi secara proporsional antara konter dan stan penjual sesuai parameter skenario karena waktu tunggu dan waktu layanan tidak tercatat terpisah saat observasi. |
| Horizon simulasi | Simulasi bersifat *terminating simulation* dengan jendela operasi 2 jam per replikasi dan dijalankan dalam beberapa replikasi independen. |

---

## Bab 2 Deskripsi Sistem dan Model Konseptual

### 2.1 Sistem yang Diamati

| Komponen | Deskripsi |
| --- | --- |
| Lokasi & waktu pengamatan | Kantin FST UIN Syarif Hidayatullah Jakarta; pengamatan pada hari Senin, Selasa, Kamis, dan Jumat pada jendela pukul 10.00, 12.00, dan 15.00. |
| Entitas | Pengunjung kantin (mayoritas mahasiswa, disertai staf, dosen, dan pengunjung fakultas). |
| Pelayan (*resource*) | Konter pelayanan (1 atau 2 konter) dan stan penjual makanan/minuman (6 penjual). |
| Antrean & disiplin | Dua titik antrean berurutan (antrean konter dan antrean menuju penjual), masing-masing berkapasitas tidak dibatasi dengan disiplin FIFO. |
| Kejadian (*event*) | Pengunjung datang (`arrival`), masuk antrean konter (`antre_konter`), mulai dilayani konter (`dilayani_konter`), selesai dari konter (`selesai_konter`), menuju/mengantre penjual (`menuju_penjual`), mulai dilayani penjual (`dilayani_penjual`), selesai dilayani penjual (`selesai_penjual`), dan keluar kantin (`depart`). |
| Ukuran kinerja | Rata-rata waktu tunggu konter beserta interval kepercayaan 95% (menit), rata-rata waktu tunggu penjual (menit), rata-rata panjang antrean konter, utilisasi konter (%), utilisasi penjual (%), dan *throughput* (pengunjung/jam). |

### 2.2 Model Konseptual

Alur perpindahan entitas di dalam sistem pelayanan Kantin FST terdiri atas enam tahap berurutan dari kedatangan hingga keluar area kantin.

```mermaid
flowchart LR
    A["1. Datang"] --> B["2. Antri Konter (FIFO)"]
    B --> C["3. Dilayani Konter (1–2 konter)"]
    C --> D["4. Menuju Penjual (FIFO)"]
    D --> E["5. Dilayani Penjual (6 stan)"]
    E --> F["6. Pergi"]
```

*Gambar 2.1 Diagram model konseptual alur pelayanan Kantin FST*

Ringkasan peran tiap tahap pada model konseptual:

1. **Datang:** Pengunjung memasuki area kantin berdasarkan waktu antar-kedatangan yang dibangkitkan oleh proses kedatangan.
2. **Antri Konter:** Pengunjung menunggu giliran dengan urutan FIFO apabila seluruh konter sedang melayani pengunjung lain.
3. **Dilayani Konter:** Pengunjung dilayani oleh salah satu dari 1 atau 2 konter yang tersedia selama porsi waktu layanan konter.
4. **Menuju Penjual:** Setelah selesai di konter, pengunjung berpindah menuju area stan penjual dan menunggu apabila keenam penjual sedang sibuk.
5. **Dilayani Penjual:** Pengunjung dilayani oleh salah satu dari 6 stan penjual selama sisa porsi waktu layanan.
6. **Pergi:** Setelah pelayanan selesai, pengunjung meninggalkan sistem dan tercatat sebagai entitas selesai (*throughput*).

### 2.3 Paradigma Simulasi

Penelitian ini menggunakan paradigma **Discrete-Event Simulation (DES)** atau simulasi kejadian diskrit. Pemilihan DES didasarkan pada karakteristik sistem pelayanan Kantin FST sebagai berikut:

- **Perubahan status terjadi pada titik waktu diskrit:** Jumlah orang dalam antrean dan status ketersediaan konter atau penjual hanya berubah ketika terjadi kejadian spesifik (kedatangan, mulai layanan, dan selesai layanan), bukan secara kontinu setiap pecahan detik.
- **Fokus pada antrean dan sumber daya terbatas:** DES dirancang secara langsung untuk memodelkan perebutan sumber daya berkapasitas tetap (*resource*) seperti konter dan stan penjual serta menghitung waktu tunggu, panjang antrean, utilisasi, dan *throughput*.
- **Lebih tepat dibanding paradigma lain untuk rumusan masalah ini:** *System Dynamics* lebih cocok untuk aliran agregat kontinu tingkat makro, *Monte Carlo* statis hanya membangkitkan sampel durasi tanpa memodelkan interaksi antrean antar pengunjung, sedangkan *Agent-Based Modeling* memerlukan aturan interaksi spasial individu yang belum didukung oleh data observasi yang tersedia.

---

## Bab 3 Data dan Pengolahan Data

### 3.1 Pengumpulan Data

| Aspek | Keterangan |
| --- | --- |
| Metode | Observasi langsung lama keberadaan pengunjung di area Kantin FST (pencatatan durasi dalam format menit dan detik). |
| Jadwal pengambilan | Empat hari pengamatan (Senin, Selasa, Kamis, dan Jumat) pada tiga jendela waktu: pukul 10.00, 12.00, dan 15.00 ([lengkapi tanggal observasi]). |
| Jumlah observasi | 52 catatan pada berkas awal (`data/data_durasi.csv`) dan 77 catatan pada berkas lengkap (`data/tabel_durasi.csv`). |
| Variabel yang dicatat | Lama kunjungan (`Durasi`), hari pengamatan (`Hari`), dan jendela jam pengamatan (`Jam` / `Waktu`). |
| Catatan keterbatasan data | Waktu kedatangan per individu, waktu mulai/selesai layanan terpisah, dan kategori pengunjung (makan di tempat vs bungkus) tidak dicatat. |
| Lokasi file di proyek / Drive | `data/data_durasi.csv`, `data/tabel_durasi.csv`, dan notebook pengolahan `src/simulasi/kantin.ipynb` ([tautan folder Drive]). |

### 3.2 Struktur Dataset Raw

Proyek memuat dua berkas CSV di folder `data/`: berkas pengumpulan awal `data/data_durasi.csv` (52 baris) dan berkas gabungan lengkap `data/tabel_durasi.csv` (77 baris) yang menambahkan 25 catatan pada hari Kamis (16 catatan pada `JAM 10` dan 9 catatan pada `JAM 12`). Analisis utama menggunakan `data/tabel_durasi.csv` dengan struktur kolom berikut:

| Kolom | Tipe Awal | Contoh Nilai | Keterangan |
| --- | --- | --- | --- |
| `Durasi` | `string` (`object`) | `53 detik`, `1 menit`, `1 menit 50 detik`, `5 menit 06 detik` | Lama kunjungan pengunjung di area kantin dalam teks bahasa Indonesia. |
| `Hari` | `string` (`object`) | `Senin`, `Selasa`, `Kamis`, `Jumat` | Hari pelaksanaan observasi. |
| `Waktu` | `string` (`object`) | `JAM 10`, `JAM 12`, `JAM 15` | Jendela jam pengamatan (pada berkas awal `data/data_durasi.csv` kolom ini bernama `Jam`). |

### 3.3 Data Cleaning dan Preprocessing

Pengolahan data dilakukan pada `src/simulasi/kantin.ipynb` menggunakan Python (`pandas`, `numpy`, `re`) serta digunakan ulang pada fungsi `konversi_durasi()` di `src/simulasi/simpy_kantin.py`.

| No | Masalah yang Ditemukan | Tindakan | Baris Terdampak |
| --- | --- | --- | --- |
| 1 | Data kosong (*missing values*) | Pemeriksaan `df.info()` pada seluruh kolom; tidak ditemukan nilai kosong sehingga tidak ada baris yang dihapus. | 0 dari 77 |
| 2 | Perbedaan nama kolom & kelengkapan berkas | Menyatukan analisis pada `data/tabel_durasi.csv` (77 baris, kolom `Waktu`) yang menggabungkan 52 baris awal (`data/data_durasi.csv`, kolom `Jam`) dan 25 catatan tambahan hari Kamis. | 25 baris tambahan |
| 3 | Format teks durasi tidak seragam (`"53 detik"`, `"1 menit"`, `"5 menit 06 detik"`) | Konversi seluruh teks durasi menjadi angka bulat dalam satuan **detik** (`int64`) memakai ekspresi reguler (`menit * 60 + detik`) melalui fungsi `konversi_durasi()`. | 77 dari 77 |
| 4 | Pencilan (*outlier*) pada ekor kanan | Deteksi dengan metode IQR (`Q1 = 61` dtk, `Q3 = 195` dtk, `IQR = 134` dtk, batas atas `Q3 + 1,5 × IQR = 396` dtk atau 6 menit 36 detik). Ditemukan 6 kunjungan antara 482–530 detik (8 menit 2 detik hingga 8 menit 50 detik). Keenam data **tetap dipertahankan** karena merupakan kejadian nyata di lapangan, bukan kesalahan pencatatan. | 6 baris (dipertahankan) |
| 5 | Tidak adanya kolom waktu antar-kedatangan dan pemisahan waktu layanan | Tidak dapat diturunkan langsung dari dataset; dicatat secara eksplisit sebagai batasan data dan ditangani lewat parameter skenario pada tahap pemodelan. | – |

Ringkasan jumlah data: **77 baris raw → 77 baris bersih** (seluruh baris valid dan positif setelah konversi ke detik; kode pengolahan lengkap tersedia di `src/simulasi/kantin.ipynb`).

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

Sebaran data menceng ke kanan (*right-skewed*): mayoritas kunjungan berlangsung singkat (setengahnya selesai dalam 1 menit 47 detik), tetapi ekor kanan memanjang hingga 8 menit 50 detik dengan celah kosong di rentang 6 hingga 8 menit.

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

Sebaran sampel antar hari dan jam belum merata: Kamis menyumbang 41 catatan (24 di antaranya pada `JAM 12`), sedangkan Jumat hanya 5 catatan dan `JAM 15` hanya 9 catatan (6 di antaranya seluruh data hari Senin). Karena itu, jumlah catatan menunjukkan ukuran sampel observasi, bukan volume kedatangan. Sinyal terkuat dari data adalah `JAM 12` memiliki durasi kunjungan lebih panjang serta memuat 8 dari 12 kunjungan > 5 menit dan 5 dari 6 pencilan sekitar 8 menit.

| *[Tempel histogram & boxplot distribusi lama kunjungan dari `src/simulasi/kantin.ipynb` di sini]* |
| --- |

*Gambar 3.1 Histogram dan boxplot lama kunjungan pengunjung Kantin FST (`n = 77`)*

### 3.5 Input Modeling (Fitting Distribusi)

#### a. Perbandingan Empat Kandidat Distribusi Durasi (`n = 77`)

Pengujian kecocokan dilakukan terhadap empat kandidat distribusi menggunakan *Maximum Likelihood Estimation* (MLE), kriteria informasi AIC/BIC, serta uji Kolmogorov–Smirnov (KS) dengan **parametric bootstrap 2.000 replikasi** (parameter diestimasi ulang pada tiap replikasi). Log-normal dan eksponensial dibatasi pada `loc = 0` agar tidak menggunakan pergeseran lokasi.

| Distribusi | Parameter Hasil Fit | Log-likelihood | AIC | BIC | KS `D` | p-value Bootstrap KS |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Log-normal (`loc = 0`)** | `shape (σ) = 0,8101`; `scale = 111,14` dtk | **-455,77** | **915,55** | **920,24** | **0,0647** | **0,6037** |
| Eksponensial (`loc = 0`) | `scale = 153,23` dtk | -464,46 | 930,92 | 933,27 | 0,1748 | 0,0010 |
| Uniform | `loc = 14,00`; `scale = 516,00` dtk | -480,95 | 965,90 | 970,59 | 0,4188 | 0,0005 |
| Normal | `mean = 153,23`; `std = 129,73` dtk | -483,90 | 971,80 | 976,49 | 0,1835 | 0,0005 |

**Alasan pemilihan distribusi:**

- **Log-normal (`loc = 0`) terpilih** karena menghasilkan nilai AIC terendah (`915,55`), BIC terendah (`920,24`), dan jarak kumulatif KS `D` terkecil (`0,0647`).
- Pada taraf signifikansi 5%, uji bootstrap KS tidak menolak distribusi log-normal (`p = 0,6037`), sedangkan eksponensial (`p = 0,0010`), normal (`p = 0,0005`), dan uniform (`p = 0,0005`) ditolak.
- Bentuk distribusi log-normal yang bernilai positif dan menceng ke kanan selaras dengan karakteristik empiris data (dominan kunjungan singkat dengan ekor kanan panjang). Nilai `p` bootstrap yang tidak kecil diartikan sebagai dukungan relatif terbaik di antara empat kandidat pada sampel `n = 77`, bukan bukti mutlak bahwa mekanisme nyata pasti mengikuti log-normal.

| *[Tempel grafik diagnostik perbandingan empat distribusi (PDF, CDF, Q–Q plot) dari `src/simulasi/kantin.ipynb` di sini]* |
| --- |

*Gambar 3.2 Perbandingan kurva diagnostik empat kandidat distribusi terhadap data observasi*

#### b. Ringkasan Parameter Input untuk Pemodelan Simulasi

Selain parameter gabungan (`n = 77`), parameter log-normal (`loc = 0`) juga diestimasi secara terpisah untuk dua jendela waktu dengan sampel memadai (`JAM 10` dan `JAM 12`; `JAM 15` tidak dimodelkan tersendiri karena hanya memiliki 9 catatan).

| Variabel Input | Sumber | Distribusi Terpilih | Parameter |
| --- | --- | --- | --- |
| Durasi kunjungan gabungan (`n = 77`) | Fit dari `data/tabel_durasi.csv` | Log-normal (`loc = 0`) | `shape = 0,8101`; `scale = 111,14` dtk (`μ = ln(111,14) = 4,7108`) |
| Durasi subset `JAM 10` (`n = 35`) | Fit subset `Waktu == "JAM 10"` | Log-normal (`loc = 0`) | `shape = 0,7370`; `scale = 97,15` dtk (`μ = 4,5763`) |
| Durasi subset `JAM 12` (`n = 33`) | Fit subset `Waktu == "JAM 12"` | Log-normal (`loc = 0`) | `shape = 0,7578`; `scale = 147,53` dtk (`μ = 4,9940`) |
| Waktu antar-kedatangan | Asumsi skenario (proses Poisson) | Eksponensial | `λ = 80`, `150`, dan `200` pengunjung/jam (`rata-rata = 3600 / λ` detik) |
| Pembagian waktu konter vs penjual | Asumsi skenario proporsional | Proporsi dari durasi log-normal | Porsi konter `15%`, `25%`, `30%`; sisanya (`85%`, `75%`, `70%`) di stan penjual |

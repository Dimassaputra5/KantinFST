# Replikasi Kantin FST di Warteschlangensimulator

Gunakan model yang sama untuk ketiga skenario. Ini eksperimen kapasitas hipotetis dengan satu antrean bersama. Di lapangan, penjual bisa memiliki menu dan antrean masing-masing. Konfirmasi pola tersebut sebelum menarik kesimpulan tentang kebutuhan tenaga kerja.

## 1. Susun model

```mermaid
flowchart LR
    A["Source · Pengunjung"] --> B["Process · Antrean FIFO dan layanan"]
    B --> C["Exit · Selesai"]
    D["Grup Penjual · 5 / 6 orang"] -. satu per pelanggan .-> B
```

Gunakan satuan **detik**. Buat satu tipe pelanggan dan satu grup operator Penjual. Di [referensi stasiun](https://a-herzog.github.io/Warteschlangensimulator/Warteschlangensimulator-Reference-en.html), stasiun Process sudah mencakup antrean serta pelayanan.

| Elemen | Pengaturan |
|---|---|
| Source | Satu kedatangan per kejadian. Sela eksponensial dengan rerata 28,8 detik. Ambil sampel sela pertama sejak detik 0. |
| Process | Satu baris FIFO, kapasitas antrean tak dibatasi, tanpa prioritas khusus atau pembatalan. Ukuran batch 1. |
| Operators | **Satu operator per pelanggan**. Ubah ukuran grup Penjual sesuai skenario. |
| Processing times | Untuk S0 dan S1 gunakan log-normal, rerata 120 detik dan simpangan baku 115,571772 detik. Waktu persiapan, perpindahan dan pascalayanan nol. |
| Exit | Pengunjung keluar setelah satu layanan. |
| Sesi | Mulai kosong tanpa pemanasan. Terima kedatangan selama 14.400 detik, lalu layani sisanya tanpa kedatangan baru. Ulangi 30 sesi independen per skenario. |

Bila memilih masukan ekspresi, gunakan `ExpDist(28.8)` dan `LogNormalDist(120;115.571772)` sesuai [referensi fungsi distribusi](https://a-herzog.github.io/Warteschlangensimulator/Warteschlangensimulator-Scripting-en.pdf). Sesuaikan pemisah desimal dengan bahasa antarmuka. Kedua argumen log-normal tersebut adalah rerata dan simpangan baku dalam detik. Di Python, `lognormvariate` menerima rerata dan simpangan baku **logaritma** durasi, yaitu 4,459365 dan 0,810095 untuk S0 dan S1. Untuk S2 gunakan `LogNormalDist(108;104.014595)` agar rerata dan simpangan baku sama-sama turun 10%.

## 2. Cek model sebelum menjalankan seluruh sesi

Coba 1 operator dan dua pelanggan yang tiba pada detik 0 dan 2. Tetapkan layanan 5 detik per orang. Pelanggan pertama keluar pada detik 5. Pelanggan kedua menunggu 3 detik dan keluar pada detik 10. Rerata waktu tunggu harus 1,5 detik. Kembalikan pengaturan ke tabel di atas.

| Skenario | Ukuran grup | Tujuan |
|---|---:|---|
| S0 | 5 | Acuan berdasarkan batas bawah perkiraan |
| S1 | 6 | Uji batas atas perkiraan |
| S2 | 6 | Persingkat durasi layanan 10% dibanding S1 |

Catat versi aplikasi, seed, durasi, jumlah replikasi dan aturan berhenti. Seed yang sama di dua aplikasi belum tentu menghasilkan angka acak yang sama. Untuk uji sensitivitas, ubah hanya sela rata-rata menjadi 45 detik (80/jam), 24 detik (150/jam) atau 18 detik (200/jam).

## 3. Samakan pengukuran

- Waktu tunggu tiap pengunjung dihitung dari tiba sampai mulai dilayani, termasuk nilai nol. Hitung rata-rata per sesi lalu bagi 60 untuk menit. Sertakan juga orang yang mulai dilayani setelah jam tutup.
- Ambil rata-rata panjang antrean berbobot waktu selama 14.400 detik. Keluarkan orang yang sedang dilayani dari panjang antrean.
- Utilisasi adalah waktu sibuk gabungan sampai tutup dibagi (14.400 × jumlah operator), dikali 100%.
- Throughput adalah jumlah yang keluar **sebelum** detik 14.400 dibagi 4 jam. Keluarnya pengunjung setelah tutup tidak menambah angka ini.
- Jika statistik GUI mencakup waktu pengosongan, ambil statistik antrean, kesibukan dan jumlah selesai tepat saat tutup atau hitung ulang dari catatan waktu kejadian. Bila tidak tersedia, dokumentasikan perbedaan tersebut di Bab 6.
- Rata-ratakan 30 hasil per skenario. Simpan tangkapan layar blok, pengaturan, animasi dan tabel hasil. Simpan model GUI agar hasil dapat diperiksa kembali.

## 4. Tabel kerja Bab 6

Isi kolom GUI dari percobaan terpisah. Gunakan selisih relatif absolut terhadap SimPy, yaitu `100 × |GUI − SimPy| / SimPy`. Jika penyebut nol, laporkan selisih absolut dengan satuannya.

| Ukuran S0 | SimPy | GUI | Selisih (%) | Observasi |
|---|---:|---:|---:|---:|
| Waktu tunggu (menit) | 1,372 | — | — | Tidak diukur |
| Panjang antrean (orang) | 2,923 | — | — | Tidak diukur |
| Utilisasi (%) | 82,93 | — | — | Tidak diukur |
| Selesai per jam | 124,79 | — | — | Tidak diukur |
| Durasi kunjungan (detik) | 201,89 | — | — | 153,23 |

Hasil SimPy lengkap tersedia di [ringkasan](hasil/ringkasan_skenario.csv). Untuk perbandingan proses pengembangan, catat jam kerja, jumlah blok, kesulitan pengaturan, fleksibilitas, visualisasi, pengujian dan kebutuhan perangkat selama pengerjaan.

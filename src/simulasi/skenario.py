"""Eksperimen UAS Kantin FST. Jalankan dari CLI atau notebook."""
import csv
import math
import re
from pathlib import Path
from statistics import mean, pstdev, stdev

from model_kantin import (
    ANTAR_DATANG, LAYANAN, Pengunjung, REPLIKASI, SEED, SKENARIO, bangkitkan, simulasi, tanggal_sesi,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
HASIL = ROOT / "hasil"
METRIK = {
    "tunggu_menit": "Waktu tunggu (menit)",
    "antrean_orang": "Panjang antrean (orang)",
    "utilisasi_persen": "Utilisasi penjual (%)",
    "throughput_per_jam": "Pengunjung selesai per jam",
}


def observasi():
    """Gunakan hanya pengamatan asli untuk menghitung bentuk distribusi."""
    durasi = []
    with (DATA / "tabel_durasi.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            teks = row["Durasi"].strip().lower()
            cocok = re.fullmatch(r"(?:(\d+)\s*menit\s*)?(?:(\d+)\s*detik)?", teks)
            if not cocok:
                raise ValueError(f"Durasi tidak dikenali: {teks}")
            menit, detik = map(int, cocok.groups("0"))
            if menit * 60 + detik <= 0:
                raise ValueError("Durasi harus positif")
            durasi.append(menit * 60 + detik)
    return durasi


def simpan(path, baris):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=baris[0], lineterminator="\n")
        writer.writeheader()
        for row in baris:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v
                             for k, v in row.items()})


def ci95(nilai):
    # Kuantil Student-t 0,975 untuk 29 derajat bebas. Unit sampel = satu sesi.
    if len(nilai) != 30:
        raise ValueError("Kuantil ini hanya berlaku untuk 30 replikasi")
    return 2.045229642 * stdev(nilai) / math.sqrt(len(nilai))


def eksperimen(sigma, antar=ANTAR_DATANG, ekspor=False):
    hasil = []
    masukan = []
    for rep, tanggal in enumerate(tanggal_sesi(), 1):
        data = bangkitkan(rep, sigma, antar)
        if ekspor:
            masukan.extend({
                "sumber": "SINTETIS", "tanggal": tanggal, "replikasi": rep,
                "id": i, "detik_sejak_1000": p.datang, "layanan_detik": p.layanan,
            } for i, p in enumerate(data, 1))
        for kode, (kapasitas, faktor) in SKENARIO.items():
            pelanggan = [Pengunjung(p.datang, p.layanan * faktor) for p in data]
            hasil.append({
                "skenario": kode, "penjual": kapasitas, "layanan_target_detik": LAYANAN * faktor, "replikasi": rep,
                "tanggal_sintetis": tanggal, "seed_datang": SEED + 2 * rep,
                "seed_layanan": SEED + 2 * rep + 1, **simulasi(pelanggan, kapasitas),
            })
    if ekspor:
        simpan(DATA / "kunjungan_sintetis.csv", masukan)
        simpan(HASIL / "hasil_replikasi.csv", hasil)
    return hasil


def ringkas(hasil):
    ringkasan = []
    baseline = {r["replikasi"]: r["tunggu_menit"] for r in hasil if r["skenario"] == "S0"}
    for kode, (kapasitas, faktor) in SKENARIO.items():
        grup = [r for r in hasil if r["skenario"] == kode]
        selisih = [baseline[r["replikasi"]] - r["tunggu_menit"] for r in grup]
        ringkasan.append({
            "skenario": kode, "penjual": kapasitas, "layanan_target_detik": LAYANAN * faktor,
            **{k: mean(r[k] for r in grup) for k in (*METRIK, "kunjungan_detik")},
            "ci95_tunggu_pm": ci95([r["tunggu_menit"] for r in grup]),
            "hemat_vs_s0_menit": mean(selisih), "ci95_hemat_pm": ci95(selisih),
        })
    return ringkasan


def grafik(rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    fig.subplots_adjust(top=.81, bottom=.13, hspace=.52, wspace=.25)
    fig.text(.07, .925, "Antrean Kantin FST", fontsize=21, weight="bold", color="#15324a")
    fig.text(.07, .876, f"SimPy  /  {REPLIKASI} sesi sintetis  /  "
             f"{3600 / ANTAR_DATANG:g} kedatangan per jam  /  10.00–14.00", color="#42586c")
    for ax, (k, judul) in zip(axes.flat, METRIK.items()):
        nilai = [r[k] for r in rows]
        err = [r["ci95_tunggu_pm"] if k == "tunggu_menit" else 0 for r in rows]
        bars = ax.bar([f"{r['skenario']} · {r['penjual']} / {r['layanan_target_detik']:g} s" for r in rows], nilai,
                      color=["#344966", "#087e83", "#d57434"], width=.58,
                      yerr=err if any(err) else None, capsize=4)
        for i, v in enumerate(nilai):
            ax.annotate(f"{v:.3f}".replace(".", ","), (i, v + err[i]),
                        xytext=(0, 5), textcoords="offset points", ha="center")
        ax.set_title(judul, loc="left", fontweight="bold", pad=10)
        ax.set_ylim(0, max(1, max(v + e for v, e in zip(nilai, err)) * 1.28))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=.2)
    fig.text(.07, .035, "Label menunjukkan skenario, jumlah penjual dan rerata target layanan. Garis galat menunjukkan "
             "CI 95% waktu tunggu.", fontsize=10, color="#42586c")
    fig.savefig(HASIL / "grafik_skenario.png", dpi=160)
    plt.close(fig)


def jalankan():
    HASIL.mkdir(exist_ok=True)
    asli = observasi()
    sigma = pstdev(map(math.log, asli))
    utama = ringkas(eksperimen(sigma, ekspor=True))
    simpan(HASIL / "ringkasan_skenario.csv", utama)
    s0 = utama[0]["kunjungan_detik"]
    simpan(HASIL / "cek_durasi.csv", [{
        "n_observasi": len(asli), "rerata_asli_detik": mean(asli),
        "rerata_s0_detik": s0, "selisih_persen": 100 * (s0 / mean(asli) - 1),
        "catatan": "Cek kewajaran durasi total saja. Antrean belum tervalidasi.",
    }])
    sensitivitas = []
    for laju in (80, 125, 150, 200):
        rows = utama if 3600 / laju == ANTAR_DATANG else ringkas(eksperimen(sigma, 3600 / laju))
        sensitivitas.extend({"datang_per_jam": laju, **r} for r in rows)
    simpan(HASIL / "sensitivitas.csv", sensitivitas)
    grafik(utama)
    return utama


if __name__ == "__main__":
    for r in jalankan():
        print(f"{r['skenario']} ({r['penjual']} penjual)  "
              f"tunggu {r['tunggu_menit']:.3f} ± {r['ci95_tunggu_pm']:.3f} menit  "
              f"utilisasi {r['utilisasi_persen']:.1f}%")

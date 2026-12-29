"""Model satu antrean FIFO. Semua waktu internal dalam detik."""
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import mean

import simpy

# (jumlah penjual, faktor durasi layanan)
SKENARIO = {"S0": (5, 1.0), "S1": (6, 1.0), "S2": (6, 0.9)}
HORIZON = 4 * 3600
SEED = 20261215
AKHIR = date(2026, 12, 15)
REPLIKASI = 30
ANTAR_DATANG = 28.8  # asumsi 125 orang/jam
LAYANAN = 120.0  # asumsi, terpisah dari durasi kunjungan
BATAS = 10000


@dataclass(frozen=True)
class Pengunjung:
    datang: float
    layanan: float


def tanggal_sesi():
    """Tanggal hanya label replikasi sintetis, Senin sampai Jumat."""
    hari = AKHIR
    sesi = []
    while len(sesi) < REPLIKASI:
        if hari.weekday() < 5:
            sesi.append(hari)
        hari -= timedelta(days=1)
    return sesi[::-1]


def bangkitkan(rep, sigma, antar=ANTAR_DATANG):
    """Dua aliran acak terpisah. Urutan pelanggan dipakai ulang lintas kapasitas."""
    if not math.isfinite(antar) or antar <= 0:
        raise ValueError("Rerata antar-kedatangan harus positif")
    kedatangan = random.Random(SEED + 2 * rep)
    pelayanan = random.Random(SEED + 2 * rep + 1)
    mu = math.log(LAYANAN) - sigma**2 / 2
    t = 0.0
    data = []
    for _ in range(BATAS):
        t += kedatangan.expovariate(1 / antar)
        if t >= HORIZON:
            return data
        data.append(Pengunjung(t, pelayanan.lognormvariate(mu, sigma)))
    raise RuntimeError("Batas pengunjung tercapai, periksa parameter kedatangan")


def simulasi(data, kapasitas, horizon=HORIZON):
    """Hentikan kedatangan saat tutup. Ikuti pelanggan terakhir sampai keluar."""
    if not (0 < len(data) <= BATAS and 0 < horizon < math.inf):
        raise ValueError("Periksa banyak pengunjung dan horizon")
    if not isinstance(kapasitas, int) or kapasitas < 1:
        raise ValueError("Kapasitas harus bilangan bulat positif")
    sebelumnya = 0.0
    for p in data:
        if not (sebelumnya <= p.datang < horizon and 0 < p.layanan < math.inf):
            raise ValueError("Urutkan waktu datang dalam sesi dan periksa durasi layanan")
        sebelumnya = p.datang

    env = simpy.Environment()
    penjual = simpy.Resource(env, capacity=kapasitas)
    mulai = [None] * len(data)

    def kunjungan(i, p):
        yield env.timeout(p.datang)
        with penjual.request() as giliran:
            yield giliran
            mulai[i] = env.now
            yield env.timeout(p.layanan)

    # Setiap proses dimulai di t=0, maksimal dua timeout dan satu permintaan.
    for i, p in enumerate(data):
        env.process(kunjungan(i, p))
    env.run()

    tunggu = [m - p.datang for m, p in zip(mulai, data)]
    keluar = [m + p.layanan for m, p in zip(mulai, data)]
    # Luas di bawah kurva panjang antrean dan jumlah penjual sibuk.
    antre = sum(min(m, horizon) - p.datang for m, p in zip(mulai, data))
    sibuk = sum(min(k, horizon) - min(m, horizon) for m, k in zip(mulai, keluar))
    selesai = sum(k < horizon for k in keluar)
    return {
        "datang": len(data),
        "selesai": selesai,
        "tersisa": len(data) - selesai,
        "tunggu_menit": mean(tunggu) / 60,
        "antrean_orang": antre / horizon,
        "utilisasi_persen": 100 * sibuk / (kapasitas * horizon),
        "throughput_per_jam": selesai * 3600 / horizon,
        "kunjungan_detik": mean(k - p.datang for k, p in zip(keluar, data)),
    }

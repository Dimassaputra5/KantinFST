import math
import sys
import unittest
from pathlib import Path
from statistics import mean, pstdev

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "simulasi"))
from model_kantin import SKENARIO, Pengunjung, bangkitkan, simulasi, tanggal_sesi
from skenario import ci95, observasi


class TestKantin(unittest.TestCase):
    def test_fifo_satu_penjual(self):
        # Dua orang tiba bersamaan pada detik 2. Urutan layanan 10, 8, 1.
        data = [Pengunjung(0, 10), Pengunjung(2, 8), Pengunjung(2, 1)]
        r = simulasi(data, 1, 20)
        self.assertAlmostEqual(r["tunggu_menit"], (0 + 8 + 16) / 3 / 60)
        self.assertAlmostEqual(r["antrean_orang"], 24 / 20)
        self.assertEqual(r["utilisasi_persen"], 95)
        self.assertEqual(r["throughput_per_jam"], 540)
        self.assertEqual(r["kunjungan_detik"], (10 + 16 + 17) / 3)

    def test_paralel(self):
        r = simulasi([Pengunjung(0, 5), Pengunjung(0, 7)], 2, 10)
        self.assertEqual(r["tunggu_menit"], 0)
        self.assertEqual(r["antrean_orang"], 0)
        self.assertEqual(r["utilisasi_persen"], 60)

    def test_batas_tutup(self):
        # Selesai tepat detik 10 dikecualikan. Antrean setelah tutup tetap dilayani.
        data = [Pengunjung(0, 10), Pengunjung(4, 2), Pengunjung(9, 5)]
        r = simulasi(data, 1, 10)
        self.assertEqual(r["tersisa"], 3)
        self.assertEqual(r["selesai"], 0)
        self.assertEqual(r["utilisasi_persen"], 100)
        self.assertAlmostEqual(r["antrean_orang"], 0.7)
        self.assertAlmostEqual(r["tunggu_menit"], 3 / 60)

    def test_tolak_input_salah(self):
        for data in ([], [Pengunjung(10, 2)], [Pengunjung(0, -1)],
                     [Pengunjung(3, 1), Pengunjung(1, 3)]):
            with self.assertRaises(ValueError):
                simulasi(data, 1, 10)

    def test_data_dan_sesi(self):
        x = observasi()
        self.assertEqual(len(x), 77)
        self.assertAlmostEqual(mean(x), 153.233766, places=5)
        self.assertAlmostEqual(pstdev(map(math.log, x)), 0.810095, places=5)
        sesi = tanggal_sesi()
        self.assertEqual(len(set(sesi)), 30)
        self.assertTrue(all(d.weekday() < 5 for d in sesi))
        self.assertEqual(sesi[-1].isoformat(), "2026-12-15")

    def test_seed_dan_kapasitas(self):
        data = bangkitkan(1, 0.81)
        self.assertEqual(data, bangkitkan(1, 0.81))
        self.assertNotEqual(data, bangkitkan(2, 0.81))
        hasil = [simulasi([Pengunjung(p.datang, p.layanan * faktor) for p in data], c)
                 for c, faktor in SKENARIO.values()]
        for r in hasil:
            self.assertEqual(r["selesai"] + r["tersisa"], len(data))
            self.assertTrue(0 <= r["utilisasi_persen"] <= 100)
        self.assertGreaterEqual(hasil[0]["tunggu_menit"], hasil[1]["tunggu_menit"])
        self.assertGreaterEqual(hasil[1]["tunggu_menit"], hasil[2]["tunggu_menit"])

    def test_perbandingan_skenario(self):
        from skenario import eksperimen
        rows = eksperimen(0.81)
        self.assertEqual(len(rows), 90)
        for i in range(0, len(rows), 3):
            grup = rows[i:i + 3]
            self.assertEqual([r["penjual"] for r in grup], [5, 6, 6])
            self.assertEqual([r["layanan_target_detik"] for r in grup], [120, 120, 108])
            self.assertEqual(len({r["datang"] for r in grup}), 1)
            for r in grup:
                r["layanan"] = r["kunjungan_detik"] - 60 * r["tunggu_menit"]
            self.assertAlmostEqual(grup[0]["layanan"], grup[1]["layanan"])
            self.assertAlmostEqual(grup[1]["layanan"] * 0.9, grup[2]["layanan"])

    def test_ci_sesi(self):
        self.assertEqual(ci95([7] * 30), 0)
        self.assertAlmostEqual(ci95(range(30)), 2.045229642 * math.sqrt(31 / 12))
        with self.assertRaises(ValueError):
            ci95([1, 2])

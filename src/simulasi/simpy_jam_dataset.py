"""2 simulasi berbasis subset dataset (JAM 10 vs JAM 12), 1 konter dan 6 penjual."""

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simpy_kantin as sk

OUTPUT_GRAFIK = sk.OUTPUT_DIR / "grafik_jam10_vs_jam12.png"

SKENARIO_JAM = [
    {"waktu": "JAM 10", "nama": "Jam 10 (n=35 · 1 konter, 6 penjual)", "start_time": "10:00:00", "file": "animasi_jam10_k1.html"},
    {"waktu": "JAM 12", "nama": "Jam 12 (n=33 · 1 konter, 6 penjual)", "start_time": "12:00:00", "file": "animasi_jam12_k1.html"},
]


def buat_grafik_jam(ringkasan: list[dict], output_png: Path = OUTPUT_GRAFIK) -> Path:
    """Simpan grafik PNG perbandingan simulasi JAM 10 vs JAM 12."""
    df = pd.DataFrame(ringkasan)
    label = ["Jam 10\n(n=35)", "Jam 12\n(n=33)"]
    warna = ["#0F766E", "#D97706"]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.4), dpi=200, facecolor="#FFFFFF")
    panels = [
        ("Waktu Tunggu Konter (mnt, ± CI 95%)", "tunggu_k", "tunggu_ci", "{:.2f}", None),
        ("Utilisasi Konter (%)", "Util konter (%)", None, "{:.1f}%", 100),
        ("Utilisasi 6 Penjual (%)", "Util penjual (%)", None, "{:.1f}%", 100),
    ]

    for ax, (judul, col, err_col, fmt, ymax) in zip(axes, panels):
        y = df[col].to_numpy(float)
        err = df[err_col].to_numpy(float) if err_col else None
        bars = ax.bar(label, y, width=0.52, yerr=err, error_kw={"ecolor": "#0F172A", "capsize": 4, "elinewidth": 1.1}, color=warna)
        top = float(np.max(y + (err if err is not None else 0)))
        ax.set_ylim(0, ymax if ymax else top * 1.28)
        pad = ax.get_ylim()[1] * 0.03
        for i, bar in enumerate(bars):
            val = bar.get_height()
            off = float(err[i]) if err is not None else 0.0
            ax.text(bar.get_x() + bar.get_width() / 2, val + off + pad, fmt.format(val), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0F172A")
        ax.set_title(judul, fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
        ax.tick_params(axis="x", labelsize=9.5, colors="#334155")
        ax.tick_params(axis="y", labelsize=8.5, colors="#475569")
        ax.grid(axis="y", color="#E2E8F0", linewidth=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#CBD5E1")

    fig.suptitle("Simulasi Dataset Kantin FST — Jam 10 vs Jam 12 (1 Konter, 6 Penjual)", fontsize=12.5, fontweight="bold", color="#0F172A", y=0.99)
    fig.text(
        0.5, 0.905,
        f"Fit log-normal (loc=0) per jendela jam · Laju {sk.KEDATANGAN_PER_JAM:.0f} org/jam · Porsi konter {int(sk.PORSI_KONTER * 100)}% · 30 replikasi",
        ha="center", fontsize=9.2, color="#475569",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.87])
    output_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_png, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_png


def main() -> None:
    hasil, info_fit = [], []
    for s in SKENARIO_JAM:
        shape, scale, n = sk.fit_lognormal(waktu=s["waktu"])
        rata_fit = scale * np.exp(0.5 * shape**2)
        info_fit.append((s["waktu"], n, shape, scale, rata_fit))
        ringkasan, trial = sk.jalankan_skenario(shape, scale, s["nama"], jumlah_konter=1)
        hasil.append((s, ringkasan, trial))

    # Self-check subset dataset: JAM 10 (n=35) vs JAM 12 (n=33) lebih padat & lama.
    assert info_fit[0][1] == 35 and info_fit[1][1] == 33
    assert info_fit[1][3] > info_fit[0][3]
    assert hasil[1][1]["tunggu_k"] > hasil[0][1]["tunggu_k"]
    assert hasil[1][1]["Util konter (%)"] > hasil[0][1]["Util konter (%)"]

    print("Fit log-normal (loc=0) dari data/tabel_durasi.csv:")
    for waktu, n, shape, scale, rata_fit in info_fit:
        print(f"  {waktu} (n={n}): shape={shape:.4f} | scale={scale:.2f} dtk | rata-rata fit={rata_fit:.2f} dtk")
    print(f"\nSimulasi 1 konter, {sk.JUMLAH_PENJUAL} penjual (laju={sk.KEDATANGAN_PER_JAM:.0f}/jam, porsi konter={int(sk.PORSI_KONTER * 100)}%, 30 replikasi):\n")

    ringkasan_list = [r for _, r, _ in hasil]
    tabel = pd.DataFrame(ringkasan_list).set_index("Skenario").drop(columns=["tunggu_k", "tunggu_ci", "jumlah_konter", "beban"])
    print(tabel.round(2).to_string())

    sk.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    grafik = buat_grafik_jam(ringkasan_list, OUTPUT_GRAFIK)
    print(f"\nGrafik: {grafik}")

    for s, _, trial in hasil:
        fig = sk.buat_animasi_rapi(trial, s["nama"], jumlah_konter=1, start_time=s["start_time"])
        assert len(fig.frames) > 0
        tujuan = sk.OUTPUT_DIR / s["file"]
        fig.write_html(tujuan, config={"displayModeBar": False, "responsive": True})
        print(f"Animasi {s['waktu']}: {tujuan} ({len(fig.frames)} frame)")


if __name__ == "__main__":
    main()

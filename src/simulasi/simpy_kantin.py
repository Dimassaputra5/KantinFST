"""Simulasi antrean Kantin FST 2 tahap (konter -> penjual) berbasis SimPy + Vidigi."""

from pathlib import Path
import re
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import scipy.stats as stats
import simpy
from vidigi.analysis import activity_occupancy_stats
from vidigi.logging import EventLogger, TrialLogger
from vidigi.resources import VidigiStore
from vidigi.utils import EventPosition, create_event_position_df

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "tabel_durasi.csv"
OUTPUT_DIR = ROOT / "output"
OUTPUT_GRAFIK = OUTPUT_DIR / "grafik_skenario_simpy.png"

JUMLAH_PENJUAL = 6
KEDATANGAN_PER_JAM = 80.0
# shortcut: porsi 15% waktu konter & 85% penjual dari durasi total;
# upgrade saat waktu layanan konter, jalan, dan penjual tercatat terpisah.
PORSI_KONTER = 0.15
STEP_ANIMASI_DTK = 30

SKENARIO = [
    {"nama": "Konter 1 · 80/jam · 15%", "jumlah_konter": 1, "kedatangan_per_jam": 80.0, "porsi_konter": 0.15, "file": "animasi_k1_80_p15.html"},
    {"nama": "Konter 1 · 150/jam · 25%", "jumlah_konter": 1, "kedatangan_per_jam": 150.0, "porsi_konter": 0.25, "file": "animasi_k1_150_p25.html"},
    {"nama": "Konter 1 · 200/jam · 30%", "jumlah_konter": 1, "kedatangan_per_jam": 200.0, "porsi_konter": 0.30, "file": "animasi_k1_200_p30.html"},
    {"nama": "Konter 2 · 80/jam · 15%", "jumlah_konter": 2, "kedatangan_per_jam": 80.0, "porsi_konter": 0.15, "file": "animasi_k2_80_p15.html"},
    {"nama": "Konter 2 · 150/jam · 25%", "jumlah_konter": 2, "kedatangan_per_jam": 150.0, "porsi_konter": 0.25, "file": "animasi_k2_150_p25.html"},
    {"nama": "Konter 2 · 200/jam · 30%", "jumlah_konter": 2, "kedatangan_per_jam": 200.0, "porsi_konter": 0.30, "file": "animasi_k2_200_p30.html"},
]

POSISI = create_event_position_df(
    [
        EventPosition(event="arrival", x=71, y=255, label="Datang"),
        EventPosition(event="antre_konter", x=176, y=255, label="Antri Konter"),
        EventPosition(event="dilayani_konter", x=255, y=118, label="Dilayani Konter", resource="jumlah_konter"),
        # EventPosition(event="menuju_penjual", x=496, y=255, label="Menuju Penjual"),
        EventPosition(event="dilayani_penjual", x=505, y=118, label="Dilayani Penjual", resource="jumlah_penjual"),
        EventPosition(event="depart", x=926, y=118, label="Pergi"),
    ]
)

ZONA_LAYOUT = [
    # (x0, y0, x1, y1, fill, border, judul, tx, ty, warna_judul)
    (16, 434, 984, 488, "#F8FAFC", "#CBD5E1", "", 0, 0, "#0F172A"),
    (16, 28, 126, 408, "#F1F5F9", "#CBD5E1", "1. Datang", 71, 390, "#334155"),
    (152, 224, 442, 408, "#FFFBEB", "#FCD34D", "2. Antri Konter", 297, 390, "#92400E"),
    (152, 28, 442, 198, "#FEF3C7", "#F59E0B", "3. Dilayani Konter", 297, 180, "#92400E"),
    # (468, 224, 842, 408, "#F0FDF4", "#86EFAC", "4. Menuju Penjual", 655, 390, "#166534"),
    (468, 28, 842, 198, "#DCFCE7", "#22C55E", "5. Dilayani Penjual (6 Stan)", 655, 180, "#166534"),
    (868, 28, 984, 408, "#F1F5F9", "#CBD5E1", "6. Pergi", 926, 390, "#334155"),
]

PANAH_ALUR = [
    # (ax, ay, x, y) dari -> ke
    (128, 316, 150, 316),
    (297, 222, 297, 200),
    (444, 118, 466, 118),
    (844, 118, 866, 118),
]


def konversi_durasi(teks: str) -> int:
    """Ubah teks durasi ('1 menit 50 detik') menjadi detik."""
    teks = str(teks).lower().strip()
    menit = re.search(r"(\d+)\s*menit", teks)
    detik = re.search(r"(\d+)\s*detik", teks)
    if not menit and not detik:
        raise ValueError(f"Format durasi tidak dikenali: {teks!r}")
    return (int(menit.group(1)) * 60 if menit else 0) + (int(detik.group(1)) if detik else 0)


def fit_lognormal(csv_path: Path = DATA_PATH, waktu: str | None = None) -> tuple[float, float, int]:
    """Fit distribusi log-normal (loc=0) dari tabel durasi (opsional filter kolom Waktu)."""
    df = pd.read_csv(csv_path, encoding="utf-8")
    if waktu is not None:
        df = df[df["Waktu"] == waktu]
    durasi = df["Durasi"].map(konversi_durasi).to_numpy(float)
    if len(durasi) == 0 or np.any(durasi <= 0):
        raise ValueError(f"Data durasi kosong atau memuat nilai <= 0 (waktu={waktu!r}).")
    shape, _, scale = stats.lognorm.fit(durasi, floc=0)
    return float(shape), float(scale), len(durasi)


def simulasi_sekali(
    shape: float,
    scale: float,
    jumlah_konter: int,
    jumlah_penjual: int = JUMLAH_PENJUAL,
    kedatangan_per_jam: float = KEDATANGAN_PER_JAM,
    porsi_konter: float = PORSI_KONTER,
    durasi_jam: float = 2.0,
    seed: int | np.random.SeedSequence = 42,
    run_number: int = 1,
) -> EventLogger:
    """Jalankan satu replikasi alur datang -> konter -> penjual -> pergi."""
    if shape <= 0 or scale <= 0 or kedatangan_per_jam <= 0 or jumlah_konter < 1 or jumlah_penjual < 1 or durasi_jam <= 0:
        raise ValueError("Semua parameter simulasi harus positif.")
    if not 0.0 < porsi_konter < 1.0:
        raise ValueError("porsi_konter harus di antara 0 dan 1.")

    rng = np.random.default_rng(seed)
    mu, antar_dtk = float(np.log(scale)), 3600.0 / kedatangan_per_jam
    env = simpy.Environment()
    info = {"jumlah_konter": jumlah_konter, "jumlah_penjual": jumlah_penjual}
    logger = EventLogger(env=env, run_number=run_number, scenario=info)
    konter = VidigiStore(env, num_resources=jumlah_konter, label="konter", logger=logger)
    penjual = VidigiStore(env, num_resources=jumlah_penjual, label="penjual", logger=logger)

    def pengunjung(eid: int):
        durasi_total = float(rng.lognormal(mean=mu, sigma=shape))
        logger.log_arrival(entity_id=eid)
        logger.log_queue(entity_id=eid, event="antre_konter")
        with konter.request(entity_id=eid, start_event="dilayani_konter", end_event="selesai_konter") as req:
            yield req
            yield env.timeout(durasi_total * porsi_konter)

        logger.log_queue(entity_id=eid, event="menuju_penjual")
        with penjual.request(entity_id=eid, start_event="dilayani_penjual", end_event="selesai_penjual") as req:
            yield req
            yield env.timeout(durasi_total * (1.0 - porsi_konter))

        logger.log_departure(entity_id=eid)

    def sumber():
        eid = 0
        while True:
            yield env.timeout(float(rng.exponential(antar_dtk)))
            eid += 1
            env.process(pengunjung(eid))

    env.process(sumber())
    env.run(until=durasi_jam * 3600.0)
    return logger


def jalankan_skenario(
    shape: float,
    scale: float,
    nama: str,
    jumlah_konter: int,
    jumlah_penjual: int = JUMLAH_PENJUAL,
    kedatangan_per_jam: float = KEDATANGAN_PER_JAM,
    porsi_konter: float = PORSI_KONTER,
    durasi_jam: float = 2.0,
    replikasi: int = 30,
    seed: int = 42,
) -> tuple[dict[str, float | str], TrialLogger]:
    """Jalankan multi-replikasi dan hitung metrik kinerja konter & penjual."""
    if replikasi < 1:
        raise ValueError("replikasi harus >= 1.")

    durasi_dtk = int(durasi_jam * 3600)
    seeds = np.random.SeedSequence(seed).spawn(replikasi)
    logs = [
        simulasi_sekali(shape, scale, jumlah_konter, jumlah_penjual, kedatangan_per_jam, porsi_konter, durasi_jam, s, i)
        for i, s in enumerate(seeds, 1)
    ]
    info = {"jumlah_konter": jumlah_konter, "jumlah_penjual": jumlah_penjual}
    trial = TrialLogger(logs, scenario=info, label=nama)
    df = trial.to_dataframe()

    # Abaikan warning penyensoran layanan yang masih berjalan saat jendela simulasi berakhir.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=r".*resource_use row\(s\) were still open.*")
        util = (
            trial.get_resource_utilisation(
                resource_capacities={"dilayani_konter": jumlah_konter, "dilayani_penjual": jumlah_penjual},
                limit_duration=durasi_dtk,
            )
            .groupby("event")["utilisation"]
            .mean()
            * 100.0
        )
        occ = activity_occupancy_stats(df, every_x_time_units=10, limit_duration=durasi_dtk).set_index("event")

    ci_k = trial.get_event_duration_ci("antre_konter", "dilayani_konter")
    ci_p = trial.get_event_duration_ci("menuju_penjual", "dilayani_penjual")
    tk, cik = float(ci_k.mean) / 60.0, float(ci_k.half_width) / 60.0
    tp = float(ci_p.mean) / 60.0
    ringkasan = {
        "Skenario": nama,
        "Tunggu konter (mnt)": f"{tk:.2f} ± {cik:.2f}" if np.isfinite(cik) else f"{tk:.2f}",
        "tunggu_k": tk,
        "tunggu_ci": cik if np.isfinite(cik) else 0.0,
        "jumlah_konter": jumlah_konter,
        "beban": f"{kedatangan_per_jam:.0f}/jam\n({int(porsi_konter * 100)}%)",
        "Tunggu penjual (mnt)": tp,
        "Antre konter rata": float(occ["mean_occupancy"].get("antre_konter", 0.0)),
        "Util konter (%)": float(util.get("dilayani_konter", 0.0)),
        "Util penjual (%)": float(util.get("dilayani_penjual", 0.0)),
        "Throughput (/jam)": float((df["event"] == "depart").sum()) / (replikasi * durasi_jam),
    }
    return ringkasan, trial


def _hitung_hud_per_frame(df_run: pd.DataFrame, jumlah_konter: int, jumlah_penjual: int, step_dtk: int, n_frame: int) -> list[list[str]]:
    """Hitung jumlah pelanggan aktif di konter, penjual, antrean, dan selesai tiap frame."""
    ev = df_run.pivot_table(index="entity_id", columns="event", values="time", aggfunc="first")

    def aktif(mulai: str, selesai: str, t: float) -> int:
        if mulai not in ev:
            return 0
        t0 = ev[mulai].to_numpy(float)
        t1 = ev[selesai].fillna(np.inf).to_numpy(float) if selesai in ev else np.full(len(t0), np.inf)
        return int(np.sum((t0 <= t) & (t < t1)))

    t_depart = ev["depart"].to_numpy(float) if "depart" in ev else np.array([], float)
    baris = []
    for i in range(n_frame):
        t = float(i * step_dtk)
        nk = aktif("dilayani_konter", "selesai_konter", t)
        np_ = aktif("dilayani_penjual", "selesai_penjual", t)
        na = aktif("antre_konter", "dilayani_konter", t)
        ns = int(np.sum(t_depart <= t))
        baris.append(
            [
                f"<b>Sedang Dilayani: {nk + np_} org</b>",
                f"Konter: <b>{nk} / {jumlah_konter}</b>",
                f"Penjual: <b>{np_} / {jumlah_penjual}</b>",
                f"Antri Konter: <b>{na}</b>   ·   Selesai: <b>{ns}</b>",
            ]
        )
    return baris


def buat_animasi_rapi(
    trial: TrialLogger,
    nama: str,
    jumlah_konter: int,
    jumlah_penjual: int = JUMLAH_PENJUAL,
    kedatangan_per_jam: float = KEDATANGAN_PER_JAM,
    porsi_konter: float = PORSI_KONTER,
    durasi_jam: float = 2.0,
    step_dtk: int = STEP_ANIMASI_DTK,
    start_time: str = "12:00:00",
) -> go.Figure:
    """Bangun animasi Vidigi dengan tata letak zona, penghitung realtime, dan slider waktu jelas."""
    durasi_dtk = int(durasi_jam * 3600)
    jam_awal = int(start_time.split(":")[0])
    rentang_jam = f"{jam_awal:02d}:00–{(jam_awal + int(round(durasi_jam))) % 24:02d}:00"
    posisi = POSISI.copy()
    posisi.loc[posisi["event"] == "dilayani_konter", "x"] = 297 if jumlah_konter == 1 else 268
    fig = trial.animate_activity_log(
        posisi,
        run_number=1,
        simulation_time_unit="seconds",
        every_x_time_units=step_dtk,
        limit_duration=durasi_dtk,
        time_display_units="%H:%M:%S",
        start_time=start_time,
        display_stage_labels=False,
        queue_direction="right",
        gap_between_entities=26,
        gap_between_queue_rows=36,
        wrap_queues_at=10,
        step_snapshot_max=30,
        gap_between_resources=58,
        wrap_resources_at=6,
        entity_icon_size=22,
        resource_icon_size=20,
        entity_resource_offset_y=-24,
        override_x_max=1000,
        override_y_max=500,
        plotly_width=1160,
        plotly_height=680,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#F8FAFC",
    )

    # Hilangkan marker placeholder agar tidak muncul titik ungu di pojok kiri atas.
    if len(fig.data) > 0:
        fig.data[0].mode = "text"
        for fr in fig.frames:
            if len(fr.data) > 0:
                fr.data[0].mode = "text"

    for x0, y0, x1, y1, fill, border, judul, tx, ty, warna in ZONA_LAYOUT:
        fig.add_shape(
            type="rect", x0=x0, y0=y0, x1=x1, y1=y1, layer="below",
            fillcolor=fill, line={"color": border, "width": 1.2},
        )
        if judul:
            fig.add_annotation(
                x=tx, y=ty, text=f"<b>{judul}</b>", showarrow=False,
                font={"size": 13, "color": warna, "family": "Segoe UI, Inter, sans-serif"},
            )

    for ax, ay, x, y in PANAH_ALUR:
        fig.add_annotation(
            x=x, y=y, ax=ax, ay=ay, xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=1.6, arrowcolor="#94A3B8",
        )

    # Trace HUD realtime yang ikut ter-update di setiap frame animasi.
    df_run = trial.to_dataframe()
    df_run = df_run[df_run["run_number"] == 1] if "run_number" in df_run else df_run
    hud_teks = _hitung_hud_per_frame(df_run, jumlah_konter, jumlah_penjual, step_dtk, len(fig.frames))
    hud_x, hud_y = [150, 390, 600, 835], [461, 461, 461, 461]
    hud_font = {"size": 14, "color": "#0F172A", "family": "Segoe UI, Inter, sans-serif"}
    hud_idx = len(fig.data)
    fig.add_trace(
        go.Scatter(x=hud_x, y=hud_y, mode="text", text=hud_teks[0], textfont=hud_font, hoverinfo="skip", showlegend=False)
    )
    for fr, teks in zip(fig.frames, hud_teks):
        fr.data = (*fr.data, go.Scatter(x=hud_x, y=hud_y, mode="text", text=teks, textfont=hud_font, hoverinfo="skip"))
        fr.traces = [0, hud_idx]

    fig.update_layout(
        title={
            "text": (
                f"<b>Simulasi Kantin FST — {nama}</b>"
                f"<br><span style='font-size:12px;color:#475569'>"
                f"Penjual {jumlah_penjual} stan · Waktu konter {int(porsi_konter * 100)}% vs penjual {int((1 - porsi_konter) * 100)}% "
                f"· Laju {kedatangan_per_jam:.0f} org/jam · Jendela 2 jam ({rentang_jam})</span>"
            ),
            "x": 0.03,
            "y": 0.96,
            "font": {"size": 18, "color": "#0F172A", "family": "Segoe UI, Inter, sans-serif"},
        },
        margin={"l": 24, "r": 24, "t": 76, "b": 115},
    )

    if fig.layout.sliders:
        fig.layout.sliders[0].update(
            y=-0.04,
            pad={"t": 18, "b": 8},
            bgcolor="#E2E8F0",
            activebgcolor="#0F172A",
            bordercolor="#CBD5E1",
            borderwidth=1,
            font={"size": 11, "color": "#475569", "family": "Segoe UI, Inter, sans-serif"},
            currentvalue={
                "visible": True,
                "prefix": f"Waktu Simulasi (2 Jam, langkah {step_dtk} dtk): ",
                "xanchor": "left",
                "font": {"size": 14, "color": "#0F172A", "family": "Segoe UI, Inter, sans-serif"},
            },
        )
    if fig.layout.updatemenus:
        fig.layout.updatemenus[0].update(
            y=-0.04,
            pad={"t": 22, "r": 12},
            bgcolor="#FFFFFF",
            bordercolor="#CBD5E1",
            font={"size": 13, "color": "#0F172A"},
        )
    return fig


def buat_grafik_skenario(ringkasan_list: list[dict], output_png: Path = OUTPUT_GRAFIK) -> Path:
    """Simpan grafik PNG perbandingan Konter 1 vs Konter 2 untuk Bab 4.4."""
    df = pd.DataFrame(ringkasan_list)
    beban = list(dict.fromkeys(df["beban"]))
    k1 = df[df["jumlah_konter"] == 1].set_index("beban").reindex(beban)
    k2 = df[df["jumlah_konter"] == 2].set_index("beban").reindex(beban)

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.9), dpi=200, facecolor="#FFFFFF")
    x, w = np.arange(len(beban)), 0.36
    panels = [
        ("Waktu Tunggu Konter (mnt, ± CI 95%)", "tunggu_k", "tunggu_ci", "{:.2f}", None),
        ("Utilisasi Konter (%)", "Util konter (%)", None, "{:.1f}%", 118),
        ("Throughput Selesai (org/jam)", "Throughput (/jam)", None, "{:.1f}", None),
    ]

    for ax, (judul, col, err_col, fmt, ymax) in zip(axes, panels):
        y1, y2 = k1[col].to_numpy(float), k2[col].to_numpy(float)
        e1 = k1[err_col].to_numpy(float) if err_col else None
        e2 = k2[err_col].to_numpy(float) if err_col else None
        err_kw = {"ecolor": "#0F172A", "capsize": 3, "elinewidth": 1.1}
        b1 = ax.bar(x - w / 2, y1, w, yerr=e1, error_kw=err_kw, color="#D97706", label="Konter 1 (6 penjual)")
        b2 = ax.bar(x + w / 2, y2, w, yerr=e2, error_kw=err_kw, color="#0F766E", label="Konter 2 (6 penjual)")

        top = max(np.max(y1 + (e1 if e1 is not None else 0)), np.max(y2 + (e2 if e2 is not None else 0)))
        ax.set_ylim(0, ymax if ymax else top * 1.22)
        pad = ax.get_ylim()[1] * 0.025
        for bars, errs in ((b1, e1), (b2, e2)):
            for i, bar in enumerate(bars):
                val = bar.get_height()
                off = float(errs[i]) if errs is not None else 0.0
                ax.text(bar.get_x() + bar.get_width() / 2, val + off + pad, fmt.format(val), ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F172A")

        if col == "Util konter (%)":
            ax.axhline(80, ls="--", color="#DC2626", lw=1.0, alpha=0.75)
            ax.text(-0.48, 82.5, "Batas padat 80%", fontsize=8, color="#DC2626", ha="left")

        ax.set_title(judul, fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
        ax.set_xticks(x, beban, fontsize=9, color="#334155")
        ax.tick_params(axis="y", labelsize=8.5, colors="#475569")
        ax.grid(axis="y", color="#E2E8F0", linewidth=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#CBD5E1")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle("Perbandingan Kinerja Simulasi SimPy — Konter 1 vs Konter 2 (6 Penjual)", fontsize=13, fontweight="bold", color="#0F172A", y=0.99)
    fig.text(0.5, 0.915, "30 replikasi independen · Jendela 2 jam · Distribusi log-normal (loc=0)", ha="center", fontsize=9.5, color="#475569")
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.885), ncol=2, frameon=False, fontsize=9.5)
    fig.tight_layout(rect=[0, 0, 1, 0.84])
    output_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_png, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_png


def cek_simulasi(shape: float, scale: float) -> None:
    """Self-check parser, alur 6 tahap, determinisme, monotonisitas, dan animasi."""
    assert (konversi_durasi("53 detik"), konversi_durasi("1 menit"), konversi_durasi("5 menit 06 detik")) == (53, 60, 306)
    assert 0.80 < shape < 0.82 and 110.0 < scale < 112.0

    l1 = simulasi_sekali(shape, scale, 1, seed=7).to_dataframe()
    l2 = simulasi_sekali(shape, scale, 1, seed=7).to_dataframe()
    assert l1.equals(l2), "Simulasi tidak deterministik."
    assert {"arrival", "antre_konter", "dilayani_konter", "menuju_penjual", "dilayani_penjual", "depart"} <= set(l1["event"])
    assert (l1["event"] == "depart").sum() <= (l1["event"] == "arrival").sum()

    r1, _ = jalankan_skenario(shape, scale, "k1", 1, replikasi=10, seed=99)
    r2, tr2 = jalankan_skenario(shape, scale, "k2", 2, replikasi=10, seed=99)
    assert 0.0 <= r2["Util konter (%)"] < r1["Util konter (%)"] <= 100.0
    assert 0.0 <= r2["Util penjual (%)"] <= 100.0
    assert 0.0 <= r2["tunggu_k"] < r1["tunggu_k"]

    fig_uji = buat_animasi_rapi(tr2, "uji", 2, durasi_jam=0.5, step_dtk=60)
    assert len(fig_uji.frames) > 0 and "Waktu Simulasi" in fig_uji.layout.sliders[0].currentvalue.prefix
    assert "Sedang Dilayani:" in fig_uji.frames[-1].data[1].text[0]


def main() -> None:
    shape, scale, n = fit_lognormal()
    cek_simulasi(shape, scale)

    print(f"Log-normal (loc=0, n={n}): shape={shape:.4f}, scale={scale:.2f} dtk | penjual={JUMLAH_PENJUAL} stan\n")
    hasil = [
        jalankan_skenario(shape, scale, s["nama"], s["jumlah_konter"], kedatangan_per_jam=s["kedatangan_per_jam"], porsi_konter=s["porsi_konter"])
        for s in SKENARIO
    ]
    tabel = pd.DataFrame([r for r, _ in hasil]).set_index("Skenario").drop(columns=["tunggu_k", "tunggu_ci", "jumlah_konter", "beban"])
    print(tabel.round(2).to_string())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    grafik_path = buat_grafik_skenario([r for r, _ in hasil], OUTPUT_GRAFIK)
    print(f"\nGrafik Bab 4.4: {grafik_path}")
    for sken, (_, trial) in zip(SKENARIO, hasil):
        fig = buat_animasi_rapi(
            trial,
            sken["nama"],
            sken["jumlah_konter"],
            kedatangan_per_jam=sken["kedatangan_per_jam"],
            porsi_konter=sken["porsi_konter"],
        )
        tujuan = OUTPUT_DIR / sken["file"]
        fig.write_html(tujuan, config={"displayModeBar": False, "responsive": True})
        print(f"Animasi {sken['nama']}: {tujuan} ({len(fig.frames)} frame)")


if __name__ == "__main__":
    main()

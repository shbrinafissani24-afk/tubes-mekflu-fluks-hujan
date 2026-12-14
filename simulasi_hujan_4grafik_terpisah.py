import os
import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# 1. PARAMETER FISIKA & GEOMETRI TUBUH
# =====================================================================
R_mm_h = 30.0          # Intensitas hujan deras (mm/jam)
v_r = 6.0              # Kecepatan terminal jatuhnya tetes hujan (m/s)
A_top = 0.14           # Luas penampang atas: kepala & bahu (m^2)
A_front = 0.65         # Luas penampang depan: dada, perut, kaki (m^2)
L = 100.0              # Jarak tempuh menuju tempat berteduh (m)

# Rapat massa air cair di udara (gram/m^3)
rho_w = ((R_mm_h / 1000.0) / 3600.0) / v_r * 1e6  # ~1.389 g/m^3

def massa_air(v, w=0.0, L_jarak=L):
    """Menghitung massa air dari atas, depan, dan total (gram)."""
    m_atas = rho_w * L_jarak * (v_r * A_top) / v
    m_depan = rho_w * L_jarak * A_front * np.abs(v - w) / v
    return m_atas, m_depan, m_atas + m_depan

# Buat folder output agar rapi
folder_out = "hasil_grafik_hujan"
os.makedirs(folder_out, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3})

v_arr = np.linspace(0.5, 8.0, 400)
w_ambang = (v_r * A_top) / A_front  # ~1.29 m/s

# =====================================================================
# GRAFIK 1: Total Air Tertangkap vs Kecepatan Lari (Variasi Angin)
# =====================================================================
fig1, ax1 = plt.subplots(figsize=(7, 5))
skenario_angin = [
    (-3.0, "Angin berlawanan 3 m/s (w = -3)", "#1f77b4"),
    (0.0,  "Tanpa angin (w = 0)", "#ff7f0e"),
    (1.0,  "Angin searah 1 m/s (w = +1)", "#2ca02c"),
    (3.0,  "Angin searah 3 m/s (w = +3)", "#d62728"),
    (5.0,  "Angin searah 5 m/s (w = +5)", "#9467bd"),
]
for w_val, label, warna in skenario_angin:
    _, _, m_tot = massa_air(v_arr, w=w_val)
    ax1.plot(v_arr, m_tot, label=label, color=warna, lw=2)
    if w_val > w_ambang:
        _, _, m_opt = massa_air(w_val, w=w_val)
        ax1.plot(w_val, m_opt, "ko", markersize=6)

ax1.set_title("1. Pengaruh Kecepatan Lari & Arah Angin (L = 100 m)")
ax1.set_xlabel("Kecepatan Gerak Manusia v (m/s)")
ax1.set_ylabel("Total Massa Air Tertangkap (gram)")
ax1.set_ylim(0, 450)
ax1.legend(fontsize=9)
fig1.tight_layout()
fig1.savefig(f"{folder_out}/grafik1_variasi_angin.png", dpi=200)

# =====================================================================
# GRAFIK 2: Dekomposisi Kontribusi Atas vs Depan (Stacked Bar)
# =====================================================================
fig2, ax2 = plt.subplots(figsize=(7, 5))
aktivitas = [("Jalan Santai", 1.4), ("Jogging", 3.0), ("Lari", 4.5), ("Sprint", 7.0)]
x_pos = np.arange(len(aktivitas))
m_a = [massa_air(a[1], 0.0)[0] for a in aktivitas]
m_d = [massa_air(a[1], 0.0)[1] for a in aktivitas]

ax2.bar(x_pos, m_a, label="Dari Atas (Kepala & Bahu)", color="#6baed6")
ax2.bar(x_pos, m_d, bottom=m_a, label="Dari Depan (Torso & Kaki)", color="#fd8d3c")
ax2.set_title("2. Dekomposisi Sumber Kebasahan (Tanpa Angin)")
ax2.set_xticks(x_pos, [f"{a[0]}\n({a[1]} m/s)" for a in aktivitas])
ax2.set_ylabel("Massa Air Tertangkap (gram)")
ax2.legend(fontsize=9)
fig2.tight_layout()
fig2.savefig(f"{folder_out}/grafik2_dekomposisi_sumber.png", dpi=200)

# =====================================================================
# GRAFIK 3: Paradoks Laju Fluks Sesaat (dm/dt) vs Total Massa Air (m)
# =====================================================================
fig3, ax3 = plt.subplots(figsize=(7, 5))
ax3_twin = ax3.twinx()

laju_fluks = rho_w * (v_r * A_top + A_front * v_arr)  # gram/detik (w = 0)
_, _, total_m = massa_air(v_arr, w=0.0)              # gram

l1 = ax3.plot(v_arr, laju_fluks, color="#e31a1c", lw=2, label="Laju Fluks Massa dm/dt (g/detik)")
l2 = ax3_twin.plot(v_arr, total_m, color="#1f78b4", lw=2, ls="--", label="Total Air Tertangkap m (gram)")

ax3.set_title("3. Paradoks Fluks Sesaat vs Akumulasi Total (w = 0)")
ax3.set_xlabel("Kecepatan Gerak Manusia v (m/s)")
ax3.set_ylabel("Laju Air Mengenai Tubuh (g/detik)", color="#e31a1c")
ax3_twin.set_ylabel("Total Air pada L=100 m (gram)", color="#1f78b4")
ax3_twin.grid(False)

lines = l1 + l2
ax3.legend(lines, [l.get_label() for l in lines], loc="center right", fontsize=9)
fig3.tight_layout()
fig3.savefig(f"{folder_out}/grafik3_paradoks_fluks.png", dpi=200)

# =====================================================================
# GRAFIK 4: Peta Kontur (Heatmap) Kebasahan 2D (v vs w)
# =====================================================================
fig4, ax4 = plt.subplots(figsize=(7, 5))
V_grid, W_grid = np.meshgrid(np.linspace(0.5, 8.0, 200), np.linspace(-4.0, 6.0, 200))
_, _, M_grid = massa_air(V_grid, w=W_grid)

cf = ax4.contourf(V_grid, W_grid, M_grid, levels=np.linspace(0, 400, 21), cmap="YlGnBu", extend="max")
cbar = fig4.colorbar(cf, ax=ax4)
cbar.set_label("Total Air Tertangkap (gram)")

w_line = np.linspace(w_ambang, 6.0, 100)
ax4.plot(w_line, w_line, "r--", lw=2, label="Garis Optimum (v = w)")
ax4.set_title("4. Peta Kontur 2D: Kecepatan Lari (v) vs Angin (w)")
ax4.set_xlabel("Kecepatan Gerak Manusia v (m/s)")
ax4.set_ylabel("Komponen Kecepatan Angin w (m/s)")
ax4.legend(loc="lower right", fontsize=9)
fig4.tight_layout()
fig4.savefig(f"{folder_out}/grafik4_peta_kontur_2d.png", dpi=200)

print(f"Selesai! Keempat grafik terpisah berhasil disimpan di folder: {os.path.abspath(folder_out)}")
plt.show()

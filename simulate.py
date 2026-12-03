import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import galois
from channel import measure_ber
from handshaking import send_payload, transmission_time_hours, rng

M, sigma, n_samples, n = 100, 5.0, 128, 255
KEY_SIZES = {"X25519": (32, 32), "RSA-2048": (294, 256), "ML-KEM-768": (1184, 1088)}
R_SWEEP = np.linspace(0.4, 1.4, 10)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
plt.subplots_adjust(bottom=0.32, wspace=0.3)
r_sl = Slider(plt.axes([0.15, 0.20, 0.55, 0.03]), "r (m)", 0.4, 1.4, valinit=0.7, valstep=0.05)
d_sl = Slider(plt.axes([0.15, 0.14, 0.55, 0.03]), "d (m)", 0.05, 0.4, valinit=0.2, valstep=0.05)
k_sl = Slider(plt.axes([0.15, 0.08, 0.55, 0.03]), "k (msg bytes)", 63, 253, valinit=191, valstep=2)
btn = Button(plt.axes([0.80, 0.11, 0.12, 0.06]), "Run")

R0, D0, K0 = 0.7, 0.2, 191   # baseline configuration

base_bers = [measure_ber(M, rr, D0, sigma, n_samples, 3000) for rr in R_SWEEP]
base_p = measure_ber(M, R0, D0, sigma, n_samples, 10000)
base_enc = galois.ReedSolomon(n, K0)
base_rates, base_hours = [], []
for name, (fwd, rep) in KEY_SIZES.items():
    fp = rng.integers(0, 256, fwd)
    rp = rng.integers(0, 256, rep)
    wins = sum(send_payload(fp, base_p, base_enc) and send_payload(rp, base_p, base_enc) for _ in range(20))
    base_rates.append(wins / 20)
    base_hours.append(transmission_time_hours(fwd, n, K0, n_samples) + transmission_time_hours(rep, n, K0, n_samples))

def run(_):
    r, d, k = r_sl.val, d_sl.val, int(k_sl.val)
    ax1.set_title("running...")
    fig.canvas.draw()
    fig.canvas.flush_events()

    # left: BER vs distance (your measure_ber), with the current r marked
    bers = [measure_ber(M, rr, d, sigma, n_samples, 3000) for rr in R_SWEEP]
    p = measure_ber(M, r, d, sigma, n_samples, 10000)
    ax1.clear()
    ax1.plot(R_SWEEP, base_bers, "--", color="gray", label=f"baseline curve (d={D0})")
    ax1.axvline(R0, color="gray", linestyle=":")
    ax1.scatter([R0], [base_p], color="gray", zorder=3, label=f"baseline r={R0}: p={base_p:.4f}")
    ax1.plot(R_SWEEP, bers, "o-")
    ax1.axvline(r, color="red", linestyle="--")
    ax1.scatter([r], [p], color="red", zorder=3)
    ax1.set_xlabel("Distance r (m)")
    ax1.set_ylabel("Bit error rate p")
    ax1.legend()
    ax1.set_title(f"BER vs distance (d = {d} m). Red: p = {p:.4f}")

    # right: handshake success + hours
    encoder = galois.ReedSolomon(n, k)
    rates, hours = [], []
    for name, (fwd, rep) in KEY_SIZES.items():
        fp = rng.integers(0, 256, fwd)
        rp = rng.integers(0, 256, rep)
        wins = sum(send_payload(fp, p, encoder) and send_payload(rp, p, encoder) for _ in range(20))
        rates.append(wins / 20)
        hours.append(transmission_time_hours(fwd, n, k, n_samples) + transmission_time_hours(rep, n, k, n_samples))
    ax2.clear()
    bars = ax2.bar(KEY_SIZES.keys(), rates)
    ax2.scatter(list(KEY_SIZES.keys()), base_rates, marker="_", s=900, color="black", zorder=3, label=f"baseline (k={K0})")
    ax2.legend(loc="lower left")
    for b, h, bh in zip(bars, hours, base_hours):
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{h:.0f} h (base {bh:.0f})", ha="center", fontsize=8)
    ax2.set_ylim(0, 1.15)
    ax2.set_ylabel("Handshake success rate")
    ax2.set_title(f"RS(255,{k}), rate {k/n:.2f}  (labels = hours)")
    fig.canvas.draw_idle()

btn.on_clicked(run)
plt.show()
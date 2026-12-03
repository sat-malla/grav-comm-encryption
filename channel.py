import numpy as np
import matplotlib.pyplot as plt
from physics import delta_g, to_microgal

rng = np.random.default_rng()

def simulate_bit(bit, M, r, d, sigma, n_samples):
    signal = to_microgal(delta_g(M, r, d))
    true_val = signal if bit == 1 else 0
    avg_noisy_readings = np.mean(np.random.normal(true_val, sigma, n_samples))
    return 1 if avg_noisy_readings > 0.5 * signal else 0

# BER - bit error rate. Ex: 0.05 means 5% of bits flip
def measure_ber(M, r, d, sigma, n_samples, n_bits):
    count_diffs = 0 # How many times output differs from what was sent
    for _ in range(n_bits):
        bit = rng.integers(2) # pick a random bit: 0 or 1
        new_bit = simulate_bit(bit, M, r, d, sigma, n_samples)
        if bit != new_bit:
            count_diffs += 1
    return count_diffs / n_bits

# BSC - Binary Symmetric Channel: Passes bits into a channel with probability p of flipping a bit
# So 1-p probability of returning the same bit
def bsc(bits, p):
    return bits ^ (rng.random(len(bits)) < p)

def main():
    # # fixed settings (change these to experiment)
    # M = 100          # kg
    # d = 0.2          # m, how far the mass moves
    # sigma = 5.0      # µGal, noise per single reading
    # n_bits = 2000    # bits sent per data point

    # # Sweep 1: BER vs distance (n_samples fixed)
    # r_values = np.linspace(0.4, 2.0, 12)
    # n_fixed = 60
    # ber_vs_r = [measure_ber(M, r, d, sigma, n_fixed, n_bits) for r in r_values]

    # # Sweep 2: BER vs bit duration (r fixed)
    # n_values = [1, 4, 16, 64, 256, 1024, 4096]
    # r_fixed = 0.7
    # ber_vs_n = [measure_ber(M, r_fixed, d, sigma, n, n_bits) for n in n_values]

    # # Plot both
    # fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))

    # ax1.plot(r_values, ber_vs_r, "o-")
    # ax1.set_xlabel("Distance r (m)")
    # ax1.set_ylabel("Bit error rate")
    # ax1.set_title(f"BER vs distance ({n_fixed} readings/bit)")
    # ax1.axhline(0.5, color="gray", linestyle="--")

    # ax2.plot(n_values, ber_vs_n, "o-")
    # ax2.set_xscale("log")
    # ax2.set_xlabel("Readings averaged per bit")
    # ax2.set_ylabel("Bit error rate")
    # ax2.set_title(f"BER vs bit duration (r = {r_fixed} m)")
    # ax2.axhline(0.5, color="gray", linestyle="--")

    # plt.tight_layout()
    # plt.savefig("ber_plots.png", dpi=200)
    # plt.show()
    
    # --- BSC Tests ---
    # Test 1: 10,000 zeros at p = 0.1 -> about 10% should become 1
    zeros = np.zeros(10_000, dtype=int)
    out = bsc(zeros, 0.1)
    print("p=0.1, fraction flipped:", out.mean())

    # Test 2: p = 0 -> nothing changes
    out = bsc(zeros, 0.0)
    print("p=0, any change?:", (out != zeros).any())

    # Test 3: p = 0.5 -> output looks random
    out = bsc(zeros, 0.5)
    print("p=0.5, fraction of 1s:", out.mean())

    # Test 4: random bits, measure actual flip rate vs p
    for p in [0.01, 0.05, 0.15, 0.3]:
        sent = rng.integers(0, 2, 100_000)
        received = bsc(sent, p)
        print(f"p={p}: measured flip rate =", (sent != received).mean())

if __name__ == "__main__":
    main()
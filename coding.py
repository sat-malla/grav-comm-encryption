import numpy as np
import galois
import matplotlib.pyplot as plt
from channel import bsc

rng = np.random.default_rng()
GF = galois.GF(2**8) # working under 2^8 Galois field 0-255

def transmit_block(p, encoder, msg):
   # msg = rng.integers(0, 256, encoder.k)
    
    # encode msg
    encoded = encoder.encode(GF(msg))
    encoded = np.unpackbits(np.array(encoded, dtype=np.uint8))
    new_bits = bsc(encoded, p)
    new_bits = GF(np.packbits(new_bits))
    try:
        decoded = encoder.decode(new_bits)
    except Exception:
        return False
    return np.array_equal(decoded, msg)

def transmit_block_random(p, encoder):
    msg = rng.integers(0, 256, encoder.k)
    
    # encode msg
    encoded = encoder.encode(GF(msg))
    encoded = np.unpackbits(np.array(encoded, dtype=np.uint8))
    new_bits = bsc(encoded, p)
    new_bits = GF(np.packbits(new_bits))
    try:
        decoded = encoder.decode(new_bits)
    except Exception:
        return False
    return np.array_equal(decoded, msg)

def block_failure_rate(p, n, k, n_trials):
    encoder = galois.ReedSolomon(n, k)
    runs = [transmit_block_random(p, encoder) for _ in range(n_trials)]
    return 1 - (np.sum(runs) / len(runs))

def main():
    p_values = [0.001, 0.005, 0.01, 0.02, 0.05]
    codes = [(255, 239), (255, 223), (255, 191), (255, 127)]  # (n, k) choices
    n_trials = 20

    plt.figure(figsize=(7, 5))

    for n, k in codes:
        rate = k / n # fraction of sent bytes that are real message
        t = (n - k) // 2 # wrong bytes this code can fix
        failures = [block_failure_rate(p, n, k, n_trials) for p in p_values]

        print(f"\nRS({n},{k})  code rate={rate:.2f}  fixes up to {t} bad bytes")
        for p, f in zip(p_values, failures):
            print(f"  p={p:<6} block failure rate = {f:.3f}")

        plt.plot(p_values, failures, "o-", label=f"RS({n},{k}), rate {rate:.2f}")

    plt.xscale("log")
    plt.xlabel("Bit flip probability p")
    plt.ylabel("Block failure rate (message still wrong after decoding)")
    plt.title("Reed-Solomon: protection vs. cost")
    plt.legend()
    plt.tight_layout()
    plt.savefig("rs_sweep.png", dpi=200)
    plt.show()

if __name__ == "__main__":
    main()
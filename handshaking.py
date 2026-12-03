import numpy as np
import math
import galois
from coding import transmit_block
from channel import measure_ber

KEY_SIZES = {"X25519": (32, 32), "RSA-2048": (294, 256), "ML-KEM-768": (1184, 1088)}
rng = np.random.default_rng()

def split_into_chunks(payload, k):
    split = math.ceil(len(payload) / k)
    padded = np.pad(payload, (0, (k * split) - len(payload)))
    chunks = padded.reshape(split, k)
    return chunks

def send_payload(payload, p, encoder):
    chunks = split_into_chunks(payload, encoder.k)
    return all(transmit_block(p, encoder, chunk) for chunk in chunks)

def send_payload_chunks(payload, p, encoder, chunk_size):
    chunks = split_into_chunks(payload, chunk_size)
    return all(transmit_block(p, encoder, chunk) for chunk in chunks)

def transmission_time_hours(payload_len, n, k, n_samples):
    total_bits_sent = math.ceil(payload_len / k) * n * 8 # 1 byte = 8 bits converison
    time_seconds = total_bits_sent * n_samples # n_samples = seconds/bit
    return time_seconds / 3600

def main():
    KEY_SIZES = {
        "X25519":     (32, 32),
        "RSA-2048":   (294, 256),
        "ML-KEM-768": (1184, 1088),
    }
    PARITY = {"X25519": 16, "RSA-2048": 16, "ML-KEM-768": 48}

    M, r, d, sigma = 100, 0.6, 0.2, 5.0
    n_samples = 128
    n_trials = 50

    def pick_code(size, parity):
        blocks = math.ceil(size / (255 - parity))
        return math.ceil(size / blocks)

    p = measure_ber(M, r, d, sigma, n_samples, n_bits=20000)
    print(f"r={r} m, {n_samples} s/bit -> measured p = {p:.4f}\n")
    print(f"{'Scheme':<12}{'Fwd blk':>9}{'Rep blk':>9}{'Blocks':>8}{'Success':>10}{'Hours':>10}")

    for name, (fwd, rep) in KEY_SIZES.items():
        par = PARITY[name]
        encoder = galois.ReedSolomon(255, 255 - par)
        chunk_f = pick_code(fwd, par)
        chunk_r = pick_code(rep, par)

        fwd_payload = rng.integers(0, 256, fwd)
        rep_payload = rng.integers(0, 256, rep)

        wins = 0
        for _ in range(n_trials):
            if (send_payload_chunks(fwd_payload, p, encoder, chunk_f) and send_payload_chunks(rep_payload, p, encoder, chunk_r)):
                wins += 1

        blocks = math.ceil(fwd / chunk_f) + math.ceil(rep / chunk_r)
        hours = (transmission_time_hours(fwd, chunk_f + par, chunk_f, n_samples) + transmission_time_hours(rep, chunk_r + par, chunk_r, n_samples))

        print(f"{name:<12}{chunk_f + par:>9}{chunk_r + par:>9}{blocks:>8}"
              f"{wins / n_trials:>10.2f}{hours:>10.1f}")

if __name__ == "__main__":
    main()
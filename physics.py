# Constants
G = 6.674e-11

# Newton's Law = g(r) = GM/r^2
def g(M, r):
    return (G * M) / (r ** 2)

# Signal - How much Bob's reading on gravimeter jump when Alice sends 1 instead of 0
def delta_g(M, r, d):
    return g(M, r-d) - g(M, r)

# Approximation of signal as a derivative: dg/dr = -2GM/r^3, so delta g approx (2GMd)/r^3
def delta_g_approx(M, r, d):
    return (2 * G * M * d) / (r ** 3)

# Gravimeter unit conversion
def to_microgal(accel_ms2):
    return accel_ms2 * (10 ** 8)

def main():
    # Closer the object is to bob -> 1, Farther -> 0
    signal = delta_g(100, 0.7, 0.2)
    signal_approx = delta_g_approx(100, 0.7, 0.2)
    print("Signal in microgal", to_microgal(signal))
    print("Signal approx in microgal", to_microgal(signal_approx))

if __name__ == "__main__":
    main()


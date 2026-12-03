# Gravitational Communication Simulator

I came across an interesting article in the time of surging AI and its impact in cryptography,
placing an important on crytographic methods ever than before. This does not mean I want to 
pursue cryptography, but it is certainly a very interesting topic that at least caught my attention
when studying Computer Science. Of course, I decided to implement this during a very convenient time (2 weeks before finals 🙂).

This article is nothing too crazy or ground-breaking, but certainly answers a very intriguing question: **If you could send messages with gravity, what would it cost to do a cryptographic key exchange over it?**

I decided to dive into the paper to understand what's going on, and run some simulations to see what happens in real-time, and find the most optimal parameters for high success rate (and virtually 0 corruption rate of bits passing through channels) as well as the time it takes for different encrypted key exchanges.

This project simulates a gravity-based communication channel, protects it with Reed-Solomon error correction, and measures how long and how reliably RSA-2048, X25519, and ML-KEM-768 key exchanges would get through.

It's a side project built for fun and learning, not a claim about real systems. See [Assumptions](#assumptions).

## Background

Groszek et al., ["Unblockable Communication With Gravity"](https://arxiv.org/abs/2511.16710) (arXiv:2511.16710; also published in [Science Advances](https://www.science.org/doi/10.1126/sciadv.aee0802)), proposes sending a binary message by moving a mass back and forth while a receiver reads a gravimeter. Gravity can't be shielded like electromagnetic signals, but the signal is tiny: the authors demonstrated about 0.7 m through a brick wall at 1 bit per minute.

At a rate that slow, error correction and key size stop being details and start deciding whether a handshake takes hours or weeks.

## The pipeline

```
1. Physics        mass M, distance r, move distance d  ->  signal (jump in gravity Bob feels)
        |
2. Noise          sensor noise + averaging n_samples readings per bit  ->  bit error rate p
        |
3. BSC            drop the physics; flip each bit with probability p
        |
4. Reed-Solomon   add parity bytes over GF(2^8) so Bob can repair bad bytes
        |
5. Key exchange   split each key into blocks, send through the coded channel,
                  measure success rate and transmission time
```

1. **Physics.** Alice moves a mass `d` meters toward Bob. Bob's gravity reading changes by `g(r - d) - g(r)`, where `g(r) = GM/r^2`. For small `d` this is about `2GMd/r^3`, so the signal falls about 8x each time the distance doubles.
2. **Noise and averaging.** Each gravimeter reading is the true value plus Gaussian noise. Bob averages `n_samples` readings per bit (one reading per second, so this is also the seconds per bit) and compares the average to a threshold halfway between the "0" and "1" levels. Averaging N readings shrinks the noise by a factor of sqrt(N). The fraction of wrong bits is the bit error rate (BER).
3. **Binary symmetric channel (BSC).** Once you know the BER, the physics no longer matters to the error-correcting code. A BSC flips each bit independently with probability `p`.
4. **Reed-Solomon coding.** Messages are cut into bytes, which are treated as elements of GF(2^8), and encoded with parity bytes. A code with `n - k` parity bytes corrects up to `(n - k) / 2` bad bytes per block. One flipped bit ruins its whole byte, so byte error rate is `1 - (1 - p)^8`.
5. **Key exchange.** RSA-2048, X25519, and ML-KEM-768 keys (and the replies in each direction) are split into blocks and sent. A handshake only succeeds if every block decodes correctly. Time is computed from the number of bits sent and the seconds per bit.

## Results

**Signal vs. noise (Step 2).** Bit error rate stays near zero up close, then climbs to a coin flip (0.5) as distance grows. More readings per bit pushes it back down.

![BER plots](figures/ber_plots.png)

**Reed-Solomon protection vs. cost (Step 4).** Stronger codes (lower rate) survive a higher `p`, but every extra parity byte adds transmission time.

![Reed-Solomon sweep](figures/rs_sweep.png)

**Handshake over the channel (Step 5).** With r = 0.7 m, d = 0.2 m, M = 100 kg, sensor noise 5 uGal, 256 s per bit, and RS(255,191), counting both directions of the handshake:

| Scheme | Fwd B | Rep B | Blocks | Success | Hours |
|---|---|---|---|---|---|
| X25519 | 32 | 32 | 2 | 0.22 | 290 |
| RSA-2048 | 294 | 256 | 4 | 0.02 | 580 |
| ML-KEM-768 | 1184 | 1088 | 13 | 0.00 | 1886 |

### Takeaways

- **Distance decides whether the handshake works at all.** Moving the receiver from 0.7 m to 0.6 m dropped `p` from about 0.02 to about 0.0001, and the same settings went from near-zero success to 100% on every scheme. The cost in hours didn't change, because hours depend on key size, parity, and seconds per bit, not on distance. What distance changes is how strong your settings need to be.
- **Key size dominates cost.** The key exchange takes hours to weeks, and ML-KEM's larger keys cost roughly 6x more than X25519 here. The math behind the scheme matters less than how many bytes it has to send.
- **Error correction has a cliff.** A Reed-Solomon code works until the average number of bad bytes per block approaches its limit, then fails fast. Longer keys have more blocks, so they hit the cliff first.
- **There are two ways to buy reliability, and both cost time:** hold each bit longer (more readings to average), or add more parity bytes.
- **Gravity can't be blocked, but it isn't secret.** Anyone close enough could still read the bits, so encryption is still needed on top.

## Files

| File | What it does |
|---|---|
| `physics.py` | Newton's law, exact and approximate signal change, unit conversion to uGal |
| `channel.py` | Noisy gravimeter readings, threshold detection, BER measurement and sweep plots |
| `coding.py` | Binary symmetric channel and Reed-Solomon encode/transmit/decode (via `galois`) |
| `handshaking.py` | Splits keys into blocks, sends them, reports success rate and hours per scheme |
| `simulate.py` | Interactive sliders for distance, move size, and code rate |
| `figures/` | Saved plots used in this README |

## Running it

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python channel.py       # BER vs distance and bit duration
python coding.py        # Reed-Solomon sweep
python handshaking.py   # key exchange table
python simulate.py      # interactive explorer (click Run after moving sliders)
```

Requirements: `numpy`, `matplotlib`, `galois`.

The first run is slow because `galois` compiles its math routines on first use.

## Assumptions

These are choices I made, not measurements:

- Mass of 100 kg, move distance of 0.2 m, and distances in the 0.4 to 2 m range.
- Gravimeter noise of 5 uGal per reading, one reading per second, and Gaussian noise. Real sensors also drift, and I didn't model that.
- Keys are random bytes of the correct size, not real keys. The channel only cares how many bytes there are.
- Both parties are assumed to have a mass and a gravimeter, so the reply travels over the same channel as the forward message.
- A handshake counts as successful only if every block of both messages decodes exactly.
- The simulation reduces the physics to a bit error rate and treats bit flips as independent, which is a simplification.

## Possible next steps (if I get time lol - this is meant to be a small exploration project not full-scale research. That's the author's jobs.)

- Search for the cheapest combination of seconds per bit and parity that still gets near 100% success at each distance.
- Model sensor drift and vibration noise.
- Use real RSA, X25519, and ML-KEM key material.
- Add a nearby eavesdropper and study how much worse their channel is, since the signal falls off as 1/r^3.

## Credit

Based on the idea in Groszek, Woffinden, Harvey, White, and Davis, "Unblockable Communication With Gravity." All code here is my own simulation and is not affiliated with the authors.
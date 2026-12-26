# Week 7 Lab — Chord DHT Simulator

Zero external dependencies (Python 3 standard library only).

## Run Command

```bash
python3 weeks/week07_p2p_dht/labs/chord_dht_sim.py
```

## What It Verifies
1. Builds finger tables using `start = (n + 2^(i-1)) mod 2^m` and `successor(start)`.
2. Traces exact multi-hop clockwise lookups on the worked `m=4`, `{1, 5, 9, 12}` ring.
3. Measures average and max hop counts for `N = 16..512`, confirming `Avg Hops ≈ 0.5 * log2(N)` ($O(\log N)$ scaling).

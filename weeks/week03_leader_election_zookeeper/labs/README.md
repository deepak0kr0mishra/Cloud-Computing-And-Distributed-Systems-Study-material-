# Week 3 Lab — Leader Election Simulator (LCR, HS, Bully)

Zero external dependencies (Python 3 standard library only).

## Run Command

```bash
python3 weeks/week03_leader_election_zookeeper/labs/leader_election_sim.py
```

## What It Verifies
1. **LCR trace** on `[40, 30, 20, 10]` showing exactly `n(n+1)/2 = 10` messages.
2. **Bully trace** comparing worst-case (lowest-ID initiator) vs near-best-case (second-highest-ID initiator).
3. **Empirical scaling table** for `n = 8..128` verifying `LCR / n^2 -> 0.50` ($O(n^2)$) vs `HS / (n log2 n)` bounded constant ($O(n \log n)$).

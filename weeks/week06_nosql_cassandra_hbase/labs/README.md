# Week 6 Lab — Cassandra Internals Simulator

Zero external dependencies (Python 3 standard library only).

## Run Command

```bash
python3 weeks/week06_nosql_cassandra_hbase/labs/cassandra_internals_sim.py
```

## What It Verifies
1. **Consistent Hashing Ring** with vnodes and clockwise `RF=3` replica placement.
2. **Bloom Filter** confirming `0` false negatives and comparing empirical vs theoretical false-positive rate $p \approx (1 - e^{-kn/m})^k$.
3. **Quorum (`N, R, W`) Simulator** demonstrating stale reads when `R + W <= N` and zero stale reads whenever `R + W > N`.

# Week 4 Labs — Logical Clocks, Chandy-Lamport & Mutex Comparator

Zero external dependencies (Python 3 standard library only).

## Run Commands

```bash
python3 weeks/week04_clocks_snapshots_mutex/labs/clocks_and_snapshots.py
python3 weeks/week04_clocks_snapshots_mutex/labs/mutex_sim.py
```

## What They Verify
- `clocks_and_snapshots.py`: Shows Lamport timestamp false-positive causality vs exact Vector clock causality, then verifies global conservation (`$200`) during a Chandy–Lamport snapshot with an in-transit message.
- `mutex_sim.py`: Compares exact message counts per CS entry across Centralized (`3`), Lamport (`3(N-1)`), Ricart–Agrawala (`2(N-1)`), and Maekawa (`3√N`–`5√N`) for `N = 4..100`.

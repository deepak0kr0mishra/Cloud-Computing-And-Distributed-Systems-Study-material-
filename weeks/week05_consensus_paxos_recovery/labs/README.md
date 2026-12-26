# Week 5 Labs — Single-Decree Paxos & Byzantine Generals (LSP)

Zero external dependencies (Python 3 standard library only).

## Run Commands

```bash
python3 weeks/week05_consensus_paxos_recovery/labs/paxos_sim.py
python3 weeks/week05_consensus_paxos_recovery/labs/byzantine_check.py
```

## What They Verify
- `paxos_sim.py`: Simulates 5 acceptors (`f=2`), packet drops, and two competing proposers (`P1` and `P2`), asserting that Paxos safety holds when `P2` adopts the highest previously accepted value.
- `byzantine_check.py`: Demonstrates why `n=3, f=1` fails while `n=4, f=1` (`OM(1)`) succeeds, and prints the `f+1` / `2f+1` / `3f+1` threshold table.

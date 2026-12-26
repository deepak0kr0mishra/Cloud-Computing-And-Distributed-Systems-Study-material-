#!/usr/bin/env python3
"""
Week 4 Lab A: Logical Clocks (Lamport & Vector) + Chandy-Lamport Snapshot Trace
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)
"""

from collections import deque
from typing import Dict, List, Tuple


def compare_vectors(va: List[int], vb: List[int]) -> str:
    """Exact causality test using Vector Clocks."""
    if va == vb:
        return "equal"
    le = all(a <= b for a, b in zip(va, vb))
    ge = all(a >= b for a, b in zip(va, vb))
    if le and not ge:
        return "happens-before (->)"
    if ge and not le:
        return "happened-after (<-)"
    return "concurrent (||)"


def demo_clocks() -> None:
    print("=== 1. Lamport vs. Vector Clock Causality Demo ===")
    n = 3
    L = [0] * n
    V = [[0] * n for _ in range(n)]

    events: Dict[str, Tuple[int, List[int]]] = {}

    def local(p: int, label: str) -> None:
        L[p] += 1
        V[p][p] += 1
        events[label] = (L[p], list(V[p]))

    def send(src: int, dst: int, label_s: str, label_r: str) -> None:
        L[src] += 1
        V[src][src] += 1
        msg_L, msg_V = L[src], list(V[src])
        events[label_s] = (msg_L, list(msg_V))

        L[dst] = max(L[dst], msg_L) + 1
        V[dst] = [max(V[dst][k], msg_V[k]) for k in range(n)]
        V[dst][dst] += 1
        events[label_r] = (L[dst], list(V[dst]))

    local(0, "a")
    send(0, 1, "b", "c")
    local(2, "d")
    send(1, 2, "e", "f")
    local(0, "g")

    for name, (lt, vt) in events.items():
        print(f"  Event {name}: Lamport={lt}, Vector={vt}")

    print("\nCausality Checks (notice Lamport trap on a vs d!):")
    pairs = [("a", "f"), ("a", "d"), ("g", "e")]
    for x, y in pairs:
        lx, vx = events[x]
        ly, vy = events[y]
        print(f"  {x} vs {y}: L({x})={lx}, L({y})={ly}  |  Vector says: {x} {compare_vectors(vx, vy)} {y}")


def demo_chandy_lamport() -> None:
    print("\n=== 2. Chandy-Lamport Global Snapshot Trace (FIFO Channels) ===")
    # Two-bank-account transfer system: P0 starts with $100, P1 starts with $100 (Total = $200)
    balance = {"P0": 100, "P1": 100}
    channels: Dict[Tuple[str, str], deque] = {("P0", "P1"): deque(), ("P1", "P0"): deque()}
    recorded_state: Dict[str, int] = {}
    recorded_channel: Dict[Tuple[str, str], List[int]] = {("P0", "P1"): [], ("P1", "P0"): []}

    # Step 1: P0 sends $30 to P1 (still in transit!)
    balance["P0"] -= 30
    channels[("P0", "P1")].append(("APP", 30))
    print("[t1] P0 sends $30 to P1 (in-transit). Balances: P0=$70, P1=$100")

    # Step 2: P0 initiates snapshot -> records local state & sends MARKER
    recorded_state["P0"] = balance["P0"]
    channels[("P0", "P1")].append(("MARKER", None))
    print(f"[t2] P0 records local state = ${recorded_state['P0']} and sends MARKER -> P1")

    # Step 3: P1 sends $20 to P0 before seeing P0's marker
    balance["P1"] -= 20
    channels[("P1", "P0")].append(("APP", 20))
    print("[t3] P1 sends $20 to P0 (before receiving MARKER). Balances: P0=$70, P1=$80")

    # Step 4: P0 receives $20 on channel (P1->P0) while still waiting for P1's MARKER -> RECORD IT!
    kind, amt = channels[("P1", "P0")].popleft()
    if kind == "APP":
        balance["P0"] += amt
        recorded_channel[("P1", "P0")].append(amt)
        print(f"[t4] P0 receives ${amt} on (P1->P0) BEFORE marker -> saved in channel state!")

    # Step 5: P1 receives $30 on (P0->P1) BEFORE marker -> updates local state
    kind, amt = channels[("P0", "P1")].popleft()
    balance["P1"] += amt
    print(f"[t5] P1 receives ${amt} from P0. P1 balance is now ${balance['P1']}")

    # Step 6: P1 receives MARKER on (P0->P1) -> records state=$110, channel(P0->P1)=[], sends MARKER -> P0
    kind, _ = channels[("P0", "P1")].popleft()
    recorded_state["P1"] = balance["P1"]
    recorded_channel[("P0", "P1")] = []
    channels[("P1", "P0")].append(("MARKER", None))
    print(f"[t6] P1 receives MARKER -> records local state=${recorded_state['P1']}, ch(P0->P1)=[]")

    # Step 7: P0 receives MARKER on (P1->P0) -> stops recording
    channels[("P1", "P0")].popleft()
    print(f"[t7] P0 receives MARKER -> stops recording ch(P1->P0)={recorded_channel[('P1', 'P0')]}")

    total_snapshot = (
        recorded_state["P0"]
        + recorded_state["P1"]
        + sum(recorded_channel[("P0", "P1")])
        + sum(recorded_channel[("P1", "P0")])
    )
    print(f"\nSnapshot Verification: P0(${recorded_state['P0']}) + P1(${recorded_state['P1']}) + in-transit(${sum(recorded_channel[('P1','P0')])}) = ${total_snapshot} (Expected: $200)")
    assert total_snapshot == 200, "Money conservation violated!"


if __name__ == "__main__":
    demo_clocks()
    demo_chandy_lamport()

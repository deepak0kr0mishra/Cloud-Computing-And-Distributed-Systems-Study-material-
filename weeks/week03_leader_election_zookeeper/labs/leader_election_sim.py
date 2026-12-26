#!/usr/bin/env python3
"""
Week 3 Lab: Leader Election Algorithms Simulator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Implements and compares:
1. LCR (Le Lann-Chang-Roberts) — Unidirectional Ring, O(n^2) worst-case messages
2. HS  (Hirschberg-Sinclair)   — Bidirectional Ring, O(n log n) worst-case messages
3. Bully Algorithm             — Fully connected, O(n^2) worst-case / O(n) best-case
"""

from typing import List, Tuple


def simulate_lcr(uids: List[int], verbose: bool = False) -> Tuple[int, int, int]:
    """Simulate synchronous LCR on a unidirectional clockwise ring."""
    n = len(uids)
    send = list(uids)
    status = ["unknown"] * n
    rounds = 0
    messages = 0
    leader = -1

    while leader == -1:
        rounds += 1
        next_send: List[int] = [-1] * n
        for i in range(n):
            if send[i] != -1:
                nxt = (i + 1) % n
                msg = send[i]
                messages += 1
                if verbose:
                    print(f"  [LCR r{rounds}] node {uids[i]} -> node {uids[nxt]} : UID={msg}")
                if msg == uids[nxt]:
                    status[nxt] = "leader"
                    leader = uids[nxt]
                elif msg > uids[nxt]:
                    next_send[nxt] = msg
                # else discard
        send = next_send
        if rounds > n + 2:
            break
    return leader, messages, rounds


def simulate_hs(uids: List[int], verbose: bool = False) -> Tuple[int, int, int]:
    """Simulate Hirschberg-Sinclair (HS) on a bidirectional ring."""
    n = len(uids)
    messages = 0
    rounds = 0
    phase = 0
    active = set(range(n))
    leader = -1

    while leader == -1 and active:
        dist = 2 ** phase
        phase_survivors = set()
        for idx in sorted(active):
            origin_uid = uids[idx]
            replies = 0
            for direction, label in [(1, "CW"), (-1, "CCW")]:
                # Walk OUT up to dist hops
                reached_full = True
                pos = idx
                for hop in range(1, dist + 1):
                    nxt = (pos + direction) % n
                    messages += 1
                    if verbose:
                        print(f"  [HS p{phase} {label} OUT h{hop}] {uids[pos]}->{uids[nxt]} (id={origin_uid})")
                    if nxt == idx:
                        leader = origin_uid
                        reached_full = False
                        break
                    if uids[nxt] < origin_uid:
                        pos = nxt
                    else:
                        # Swallowed by larger UID
                        reached_full = False
                        break
                if leader != -1:
                    break
                if reached_full:
                    # Send IN reply back along the same path
                    for hop in range(dist):
                        nxt = (pos - direction) % n
                        messages += 1
                        if verbose:
                            print(f"  [HS p{phase} {label} IN ] {uids[pos]}->{uids[nxt]} (id={origin_uid})")
                        pos = nxt
                    replies += 1
            if leader != -1:
                break
            if replies == 2:
                phase_survivors.add(idx)
        rounds += 2 * dist
        active = phase_survivors
        phase += 1
    return leader, messages, rounds


def simulate_bully(node_ids: List[int], initiator: int, verbose: bool = False) -> Tuple[int, int]:
    """Simulate Bully algorithm when coordinator (> max live) has failed."""
    live = sorted(node_ids)
    queue = [initiator]
    started = {initiator}
    messages = 0

    while queue:
        curr = queue.pop(0)
        higher = [x for x in live if x > curr]
        if not higher:
            # Broadcast COORDINATOR to all lower live nodes
            for low in live:
                if low < curr:
                    messages += 1
                    if verbose:
                        print(f"  [Bully] {curr} -> {low} : COORDINATOR")
            return curr, messages

        for h in higher:
            messages += 1  # ELECTION
            if verbose:
                print(f"  [Bully] {curr} -> {h} : ELECTION")
        for h in higher:
            messages += 1  # OK reply
            if verbose:
                print(f"  [Bully] {h} -> {curr} : OK")
            if h not in started:
                started.add(h)
                queue.append(h)

    return max(live), messages


def main() -> None:
    print("=== 1. Step-by-Step Trace (n=4, Worst-Case Descending Ring) ===")
    ring4 = [40, 30, 20, 10]
    l_leader, l_msgs, l_rounds = simulate_lcr(ring4, verbose=True)
    print(f"LCR Result: leader={l_leader}, messages={l_msgs}, rounds={l_rounds}  (formula n(n+1)/2 = {4*5//2})\n")

    print("=== 2. Bully Trace (n=5, Initiator=1 vs Initiator=4) ===")
    nodes5 = [1, 2, 3, 4, 5]
    b_w_leader, b_w_msgs = simulate_bully(nodes5, initiator=1, verbose=True)
    print(f"Bully Worst-Case (initiator=1): leader={b_w_leader}, messages={b_w_msgs}")
    b_b_leader, b_b_msgs = simulate_bully(nodes5, initiator=4, verbose=False)
    print(f"Bully Near-Best (initiator=4):  leader={b_b_leader}, messages={b_b_msgs}\n")

    print("=== 3. Empirical Scaling Verification: LCR O(n^2) vs HS O(n log n) ===")
    print(f"{'n':>5} {'LCR Msgs':>10} {'LCR/n^2':>9} {'HS Msgs':>10} {'HS/(n log2 n)':>15}")
    print("-" * 55)
    import math
    for n in [8, 16, 32, 64, 128]:
        worst_ring = list(range(n, 0, -1))
        _, lm, _ = simulate_lcr(worst_ring, verbose=False)
        _, hm, _ = simulate_hs(worst_ring, verbose=False)
        print(f"{n:>5} {lm:>10} {lm/(n*n):>9.3f} {hm:>10} {hm/(n*math.log2(n)):>15.3f}")


if __name__ == "__main__":
    main()

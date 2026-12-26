#!/usr/bin/env python3
"""
Week 4 Lab B: Distributed Mutual Exclusion Message-Count Comparator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Compares messages per Critical Section (CS) entry across:
1. Centralized Coordinator : 3 messages (REQ, GRANT, RELEASE)
2. Lamport Mutex           : 3(N-1) messages (REQ, ACK, RELEASE)
3. Ricart-Agrawala         : 2(N-1) messages (REQ, REPLY)
4. Maekawa Quorum          : 3*ceil(sqrt(N)) best-case (no deadlock), 5*ceil(sqrt(N)) with deadlock resolution
"""

import math


def central_msgs() -> int:
    # REQUEST + GRANT + RELEASE
    return 3


def lamport_msgs(n: int) -> int:
    # (N-1) REQUEST + (N-1) REPLY/ACK + (N-1) RELEASE
    return 3 * (n - 1)


def ricart_agrawala_msgs(n: int) -> int:
    # (N-1) REQUEST + (N-1) REPLY
    return 2 * (n - 1)


def maekawa_msgs(n: int) -> tuple[int, int]:
    k = math.ceil(math.sqrt(n))
    # Best case: k*(REQ + GRANT + RELEASE) = 3k
    # With deadlock handling (FAILED + INQUIRE + YIELD overhead): ~5k
    return 3 * k, 5 * k


def main() -> None:
    print("=== Distributed Mutual Exclusion: Messages per CS Entry ===")
    print(f"{'N':>5} {'Central':>9} {'Lamport':>10} {'Ricart-Ag.':>12} {'Maekawa(min)':>14} {'Maekawa(max)':>14}")
    print("-" * 70)
    for n in [4, 9, 16, 25, 49, 100]:
        c = central_msgs()
        lm = lamport_msgs(n)
        ra = ricart_agrawala_msgs(n)
        m_min, m_max = maekawa_msgs(n)
        print(f"{n:>5} {c:>9} {lm:>10} {ra:>12} {m_min:>14} {m_max:>14}")

    print("\nTakeaway:")
    print("  - For N=100: Ricart-Agrawala sends 198 msgs vs Maekawa's 30-50 msgs!")
    print("  - Centralized sends only 3 msgs, but coordinator is a Single Point of Failure.")


if __name__ == "__main__":
    main()

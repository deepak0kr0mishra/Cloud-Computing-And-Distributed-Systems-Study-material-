#!/usr/bin/env python3
"""
Week 7 Lab: Chord DHT Ring & Finger-Table Routing Simulator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Verifies:
1. Finger table generation: start = (n + 2^(i-1)) mod 2^m, node = successor(start)
2. Step-by-step greedy clockwise lookup trace
3. Empirical average hop count scaling vs O(log2 N)
"""

import bisect
import math
import random
from typing import Dict, List, Tuple


class ChordRing:
    def __init__(self, m: int, node_ids: List[int]) -> None:
        self.m = m
        self.ring_size = 1 << m
        self.nodes = sorted(set(node_ids))
        self.fingers: Dict[int, List[Tuple[int, int]]] = {}
        self._build_finger_tables()

    def successor(self, key: int) -> int:
        k = key % self.ring_size
        idx = bisect.bisect_left(self.nodes, k)
        return self.nodes[idx % len(self.nodes)]

    def _build_finger_tables(self) -> None:
        for n in self.nodes:
            table: List[Tuple[int, int]] = []
            for i in range(1, self.m + 1):
                start = (n + (1 << (i - 1))) % self.ring_size
                table.append((start, self.successor(start)))
            self.fingers[n] = table

    @staticmethod
    def _in_interval(x: int, a: int, b: int, inclusive_right: bool = False) -> bool:
        """Check whether x lies in clockwise interval (a, b) or (a, b] on a circle."""
        if a < b:
            return (a < x <= b) if inclusive_right else (a < x < b)
        # Wrap-around interval (a > b or a == b)
        if inclusive_right:
            return x > a or x <= b
        return x > a or x < b

    def lookup(self, start_node: int, key: int) -> Tuple[int, List[int]]:
        """Route lookup(key) starting from start_node; return (owner, path)."""
        k = key % self.ring_size
        curr = start_node
        path = [curr]

        for _ in range(len(self.nodes) + 2):
            succ = self.fingers[curr][0][1]
            if curr == succ or self._in_interval(k, curr, succ, inclusive_right=True):
                path.append(succ)
                return succ, path

            # Find closest preceding finger in (curr, k)
            next_hop = succ
            for _, f_node in reversed(self.fingers[curr]):
                if f_node != curr and self._in_interval(f_node, curr, k, inclusive_right=False):
                    next_hop = f_node
                    break
            curr = next_hop
            path.append(curr)

        return self.successor(k), path


def main() -> None:
    print("=== 1. Worked Example: m=4 (Ring 0..15), Nodes={1, 5, 9, 12} ===")
    small = ChordRing(m=4, node_ids=[1, 5, 9, 12])
    print("Finger table for Node 1:")
    for i, (start, target) in enumerate(small.fingers[1], 1):
        print(f"  i={i}: start=(1 + 2^{i-1}) mod 16 = {start:2d}  ->  successor = {target}")

    print("\nSample Lookups from Node 1:")
    for key in [0, 7, 11, 14]:
        owner, path = small.lookup(1, key)
        print(f"  key={key:2d} -> owner={owner:2d} | path={path} | hops={len(path)-1}")

    print("\n=== 2. Empirical Hop-Count Scaling: Verifying O(log2 N) ===")
    random.seed(123)
    m_big = 12  # 4096-slot ring
    print(f"{'N (nodes)':>10} {'log2(N)':>9} {'Avg Hops':>10} {'Max Hops':>10} {'Avg/log2(N)':>13}")
    print("-" * 57)
    for n in [16, 32, 64, 128, 256, 512]:
        ids = random.sample(range(1 << m_big), n)
        ring = ChordRing(m=m_big, node_ids=ids)
        hops = []
        for _ in range(300):
            src = random.choice(ring.nodes)
            key = random.randrange(1 << m_big)
            owner, path = ring.lookup(src, key)
            assert owner == ring.successor(key)
            hops.append(len(path) - 1)
        avg_h = sum(hops) / len(hops)
        lg = math.log2(n)
        print(f"{n:>10} {lg:>9.2f} {avg_h:>10.2f} {max(hops):>10} {avg_h/lg:>13.2f}")


if __name__ == "__main__":
    main()

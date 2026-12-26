#!/usr/bin/env python3
"""
Week 6 Lab: Apache Cassandra Internals Simulator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Implements:
1. Consistent Hashing Ring with Virtual Nodes (vnodes) + replication factor N
2. Bloom Filter with theoretical vs empirical False Positive Rate calculation
3. Quorum (N, R, W) Strong vs Eventual Consistency simulator
"""

import bisect
import hashlib
import math
import random
from typing import Dict, List, Tuple


def hash_int(key: str, mod: int = 2**32) -> int:
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") % mod


class ConsistentHashRing:
    def __init__(self, nodes: List[str], vnodes_per_node: int = 3) -> None:
        self.ring: List[Tuple[int, str]] = []
        for node in nodes:
            for v in range(vnodes_per_node):
                token = hash_int(f"{node}#v{v}")
                self.ring.append((token, node))
        self.ring.sort(key=lambda x: x[0])
        self.tokens = [t for t, _ in self.ring]

    def get_replicas(self, key: str, rf: int) -> List[str]:
        """Walk clockwise from hash(key) and collect `rf` distinct physical nodes."""
        key_hash = hash_int(key)
        idx = bisect.bisect_left(self.tokens, key_hash)
        replicas: List[str] = []
        seen = set()
        for step in range(len(self.ring)):
            node = self.ring[(idx + step) % len(self.ring)][1]
            if node not in seen:
                seen.add(node)
                replicas.append(node)
                if len(replicas) == rf:
                    break
        return replicas


class BloomFilter:
    def __init__(self, m_bits: int, k_hashes: int) -> None:
        self.m = m_bits
        self.k = k_hashes
        self.bits = bytearray(m_bits)
        self.inserted = 0

    def _positions(self, item: str) -> List[int]:
        h1 = int.from_bytes(hashlib.md5(item.encode()).digest()[:8], "big")
        h2 = int.from_bytes(hashlib.sha1(item.encode()).digest()[:8], "big")
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def add(self, item: str) -> None:
        for pos in self._positions(item):
            self.bits[pos] = 1
        self.inserted += 1

    def might_contain(self, item: str) -> bool:
        return all(self.bits[pos] == 1 for pos in self._positions(item))

    def theoretical_fp_rate(self) -> float:
        return (1.0 - math.exp(-self.k * self.inserted / self.m)) ** self.k


def simulate_quorum(n: int, r: int, w: int, trials: int = 200) -> Tuple[int, bool]:
    """Simulate writing v=2 to W random replicas, then reading from R random replicas."""
    random.seed(7)
    stale_reads = 0
    for _ in range(trials):
        # All N replicas start with stale version 1
        versions: Dict[int, int] = {i: 1 for i in range(n)}
        # Write version 2 to W random replicas
        for rep in random.sample(range(n), w):
            versions[rep] = 2
        # Read highest version among R random replicas
        read_vals = [versions[rep] for rep in random.sample(range(n), r)]
        if max(read_vals) < 2:
            stale_reads += 1
    strong = (r + w) > n
    return stale_reads, strong


def main() -> None:
    print("=== 1. Consistent Hashing Ring (4 Nodes, 3 vnodes each, RF=3) ===")
    ring = ConsistentHashRing(["NodeA", "NodeB", "NodeC", "NodeD"], vnodes_per_node=3)
    for key in ["user:101", "user:202", "order:999", "session:xyz"]:
        print(f"  key='{key:<12}' -> replicas={ring.get_replicas(key, rf=3)}")

    print("\n=== 2. Bloom Filter Verification (Zero False Negatives) ===")
    n_keys = 100
    m_bits = 800
    k_opt = round((m_bits / n_keys) * math.log(2))
    bf = BloomFilter(m_bits=m_bits, k_hashes=k_opt)
    inserted = [f"key:{i}" for i in range(n_keys)]
    for k in inserted:
        bf.add(k)

    false_negatives = sum(1 for k in inserted if not bf.might_contain(k))
    probes = [f"absent:{i}" for i in range(2000)]
    false_positives = sum(1 for k in probes if bf.might_contain(k))
    assert false_negatives == 0, "Bloom filter MUST have 0 false negatives!"

    print(f"  m={m_bits} bits, n={n_keys} keys, k_opt={k_opt}")
    print(f"  False negatives: {false_negatives} (guaranteed 0!)")
    print(f"  Empirical FP rate:   {false_positives/len(probes):.4f} ({false_positives}/{len(probes)})")
    print(f"  Theoretical FP rate: {bf.theoretical_fp_rate():.4f}")

    print("\n=== 3. Quorum Consistency Simulator (N=5, 200 trials each) ===")
    print(f"{'(N, R, W)':<12} {'R+W>N?':>8} {'Stale Reads':>13} {'Guarantee'}")
    print("-" * 56)
    for r, w in [(1, 1), (2, 2), (3, 2), (3, 3), (1, 5)]:
        stale, strong = simulate_quorum(5, r, w, trials=200)
        label = "STRONG" if strong else "Eventual"
        print(f"{str((5, r, w)):<12} {str(strong):>8} {stale:>13} {label}")


if __name__ == "__main__":
    main()

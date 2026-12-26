#!/usr/bin/env python3
"""
Week 8 Lab B: Iterative PageRank (PySpark RDD with Pure-Python Fallback)
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Runs on real local PySpark RDDs if `pyspark` + Java are installed.
Otherwise runs the exact same RDD-style algorithm cleanly in pure Python 3
so it always executes without error on low-RAM laptops.
"""

from collections import defaultdict
from typing import Dict, List, Tuple


EDGES: List[Tuple[str, str]] = [
    ("A", "B"),
    ("A", "C"),
    ("B", "C"),
    ("C", "A"),
    ("D", "C"),
]


def pagerank_pyspark(edges: List[Tuple[str, str]], iterations: int = 10, damping: float = 0.85) -> Dict[str, float]:
    from pyspark import SparkConf, SparkContext

    conf = SparkConf().setAppName("NPTEL_106104182_PageRank").setMaster("local[2]")
    sc = SparkContext(conf=conf)
    sc.setLogLevel("ERROR")
    try:
        links = sc.parallelize(edges).groupByKey().mapValues(list).cache()
        # Ensure sink nodes still appear in ranks
        all_nodes = sc.parallelize(sorted({u for e in edges for u in e}))
        ranks = all_nodes.map(lambda node: (node, 1.0))

        for _ in range(iterations):
            contribs = links.join(ranks).flatMap(
                lambda item: [(dst, item[1][1] / len(item[1][0])) for dst in item[1][0]]
            )
            ranks = (
                all_nodes.map(lambda node: (node, 0.0))
                .leftOuterJoin(contribs.reduceByKey(lambda a, b: a + b))
                .mapValues(lambda pair: (1.0 - damping) + damping * (pair[1] or 0.0))
            )
        return dict(sorted(ranks.collect()))
    finally:
        sc.stop()


def pagerank_pure_python(edges: List[Tuple[str, str]], iterations: int = 10, damping: float = 0.85) -> Dict[str, float]:
    """Exact pure-Python equivalent of the PySpark RDD PageRank loop."""
    adj: Dict[str, List[str]] = defaultdict(list)
    nodes = sorted({u for e in edges for u in e})
    for src, dst in edges:
        adj[src].append(dst)

    ranks: Dict[str, float] = {n: 1.0 for n in nodes}
    for _ in range(iterations):
        contribs: Dict[str, float] = {n: 0.0 for n in nodes}
        for src, outs in adj.items():
            share = ranks[src] / len(outs)
            for dst in outs:
                contribs[dst] += share
        ranks = {n: (1.0 - damping) + damping * contribs[n] for n in nodes}
    return ranks


def main() -> None:
    try:
        import pyspark  # noqa: F401
        backend = "PySpark RDD (local[2])"
        ranks = pagerank_pyspark(EDGES, iterations=10, damping=0.85)
    except Exception:
        backend = "Pure Python 3 fallback (install pyspark + OpenJDK 17 for Spark engine)"
        ranks = pagerank_pure_python(EDGES, iterations=10, damping=0.85)

    print(f"=== PageRank (10 iterations, d=0.85) — Backend: {backend} ===")
    for node, score in sorted(ranks.items(), key=lambda kv: -kv[1]):
        print(f"  Node {node}: rank = {score:.4f}")
    print(f"Highest ranked node: {max(ranks, key=ranks.get)}")


if __name__ == "__main__":
    main()

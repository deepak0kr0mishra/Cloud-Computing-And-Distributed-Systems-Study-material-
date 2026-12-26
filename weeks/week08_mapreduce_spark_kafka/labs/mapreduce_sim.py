#!/usr/bin/env python3
"""
Week 8 Lab A: Pure-Python MapReduce Framework Simulator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Solves two classic NPTEL trace problems end-to-end (Map -> Shuffle/Sort -> Reduce):
1. Word Count
2. Prime-Divisor Sum Trace (e.g., [15, 21, 24, 30])
"""

from collections import defaultdict
from typing import Any, Callable, Dict, Iterable, List, Tuple


def run_mapreduce(
    inputs: Iterable[Any],
    map_fn: Callable[[Any], Iterable[Tuple[Any, Any]]],
    reduce_fn: Callable[[Any, List[Any]], Tuple[Any, Any]],
    label: str,
) -> List[Tuple[Any, Any]]:
    print(f"\n=== MapReduce Job: {label} ===")

    # 1. MAP phase
    mapped: List[Tuple[Any, Any]] = []
    for item in inputs:
        emitted = list(map_fn(item))
        mapped.extend(emitted)
        print(f"  [MAP]     {item!r} -> {emitted}")

    # 2. SHUFFLE & SORT phase (group by intermediate key)
    grouped: Dict[Any, List[Any]] = defaultdict(list)
    for k, v in mapped:
        grouped[k].append(v)

    print("  [SHUFFLE & SORT]")
    for k in sorted(grouped.keys()):
        print(f"    {k!r} -> {grouped[k]}")

    # 3. REDUCE phase
    results: List[Tuple[Any, Any]] = []
    for k in sorted(grouped.keys()):
        out = reduce_fn(k, grouped[k])
        results.append(out)
        print(f"  [REDUCE]  {out}")

    return results


def prime_factors(n: int) -> List[int]:
    """Return sorted distinct prime factors of n."""
    factors = set()
    d = 2
    x = n
    while d * d <= x:
        while x % d == 0:
            factors.add(d)
            x //= d
        d += 1
    if x > 1:
        factors.add(x)
    return sorted(factors)


def main() -> None:
    # Problem 1: Classic NPTEL Prime-Divisor Trace
    nums = [15, 21, 24, 30]
    prime_res = run_mapreduce(
        inputs=nums,
        map_fn=lambda num: [(p, num) for p in prime_factors(num)],
        reduce_fn=lambda p, vals: (p, sum(vals)),
        label="Prime-Divisor Sum (NPTEL Classic Trace)",
    )
    assert prime_res == [(2, 54), (3, 90), (5, 45), (7, 21)]

    # Problem 2: Word Count
    lines = [
        "cloud systems cloud",
        "spark kafka cloud",
        "mapreduce spark",
    ]
    wc_res = run_mapreduce(
        inputs=lines,
        map_fn=lambda line: [(w, 1) for w in line.lower().split()],
        reduce_fn=lambda word, counts: (word, sum(counts)),
        label="Word Count",
    )
    assert dict(wc_res)["cloud"] == 3
    print("\nAll MapReduce trace assertions passed!")


if __name__ == "__main__":
    main()

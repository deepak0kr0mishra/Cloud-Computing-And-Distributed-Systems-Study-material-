#!/usr/bin/env python3
"""
Week 5 Lab B: Byzantine Generals Threshold Checker (LSP Oral Messages)
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Demonstrates:
1. n = 3, f = 1 FAILS (cannot satisfy both Agreement & Validity)
2. n = 4, f = 1 SUCCEEDS (n >= 3f + 1 holds!)
3. Summary table for f = 0..4 comparing Paxos (2f+1) vs Byzantine (3f+1)
"""

from collections import Counter
from typing import Dict, List


def majority(values: List[str]) -> str:
    counts = Counter(values)
    # Tie-breaker defaults to RETREAT
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    if len(top) > 1 and top[0][1] == top[1][1]:
        return "RETREAT"
    return top[0][0]


def simulate_3_generals_traitor_commander() -> None:
    """Classic impossibility case: n=3, f=1, Commander is a traitor."""
    print("=== Case 1: n=3, f=1 (Traitor Commander) — IMPOSSIBLE ===")
    # Commander tells L1: ATTACK, tells L2: RETREAT
    l1_heard = ["ATTACK"]   # from C
    l2_heard = ["RETREAT"]  # from C
    # Lieutenants exchange what they heard (Round 2)
    l1_heard.append("RETREAT")  # from L2
    l2_heard.append("ATTACK")   # from L1
    print(f"  L1 vector={l1_heard} -> majority='{majority(l1_heard)}'")
    print(f"  L2 vector={l2_heard} -> majority='{majority(l2_heard)}'")

    # Now compare with Traitor L2 while Commander is Loyal ('ATTACK')
    l1_case2 = ["ATTACK", "RETREAT"]  # C says ATTACK, traitor L2 lies RETREAT!
    print(f"  (Compare: Loyal C, Traitor L2) L1 vector={l1_case2} -> indistinguishable from above!")
    print("  Result: Loyal L1 CANNOT tell whether C or L2 is the traitor (violates n >= 3f + 1).\n")


def simulate_4_generals_om1() -> None:
    """OM(1) with n=4, f=1 (3f+1 = 4): Traitor L3 lies to L1 and L2."""
    print("=== Case 2: n=4, f=1 (OM(1), Loyal Commander='ATTACK', Traitor L3) — SUCCEEDS ===")
    commander_order = "ATTACK"
    lieutenants = ["L1", "L2", "L3"]
    traitor = "L3"

    # Round 1: Commander sends order to all lieutenants
    round1: Dict[str, str] = {lt: commander_order for lt in lieutenants}

    # Round 2: Every lieutenant forwards what it heard from Commander to the other two
    decisions: Dict[str, str] = {}
    for target in ["L1", "L2"]:  # Loyal lieutenants
        collected = [round1[target]]
        for sender in lieutenants:
            if sender == target:
                continue
            if sender == traitor:
                collected.append("RETREAT")  # Traitor lies!
            else:
                collected.append(round1[sender])
        decisions[target] = majority(collected)
        print(f"  {target} received {collected} -> decides '{decisions[target]}'")

    assert decisions["L1"] == decisions["L2"] == commander_order
    print("  Result: All loyal lieutenants obey 'ATTACK' (Agreement + Validity satisfied!)\n")


def print_threshold_table() -> None:
    print("=== Fault Tolerance Threshold Comparison ===")
    print(f"{'f (faults)':>11} {'Crash Sync (f+1)':>18} {'Paxos/Raft (2f+1)':>19} {'Byzantine Oral (3f+1)':>23} {'Rounds (f+1)':>14}")
    print("-" * 89)
    for f in range(5):
        print(f"{f:>11} {f+1:>18} {2*f+1:>19} {3*f+1:>23} {f+1:>14}")


def main() -> None:
    simulate_3_generals_traitor_commander()
    simulate_4_generals_om1()
    print_threshold_table()


if __name__ == "__main__":
    main()

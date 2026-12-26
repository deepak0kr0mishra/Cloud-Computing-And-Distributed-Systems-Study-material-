#!/usr/bin/env python3
"""
Week 5 Lab A: Single-Decree Paxos Simulator (with Packet Drops & Competing Proposers)
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)
"""

import random
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class Acceptor:
    name: str
    n_promised: int = -1
    n_accepted: int = -1
    v_accepted: Optional[str] = None

    def on_prepare(self, n: int) -> Tuple[bool, int, Optional[str]]:
        if n > self.n_promised:
            self.n_promised = n
            return True, self.n_accepted, self.v_accepted
        return False, self.n_accepted, self.v_accepted

    def on_accept(self, n: int, v: str) -> bool:
        if n >= self.n_promised:
            self.n_promised = n
            self.n_accepted = n
            self.v_accepted = v
            return True
        return False


def run_proposer(
    proposer_name: str,
    proposal_n: int,
    own_value: str,
    acceptors: List[Acceptor],
    drop_prob: float = 0.0,
) -> Optional[str]:
    quorum = len(acceptors) // 2 + 1
    print(f"\n[{proposer_name}] Phase 1a: PREPARE(n={proposal_n}) own_val='{own_value}'")

    promises: List[Tuple[int, Optional[str]]] = []
    for acc in acceptors:
        if random.random() < drop_prob:
            print(f"  (packet drop) {proposer_name} -> {acc.name}")
            continue
        ok, n_acc, v_acc = acc.on_prepare(proposal_n)
        if ok:
            promises.append((n_acc, v_acc))
            print(f"  PROMISE from {acc.name}: (n_acc={n_acc}, v_acc={v_acc})")
        else:
            print(f"  REJECT  from {acc.name}: promised={acc.n_promised} >= {proposal_n}")

    if len(promises) < quorum:
        print(f"[{proposer_name}] FAILED Phase 1 (only {len(promises)}/{quorum} promises)")
        return None

    # Paxos safety rule: adopt value with HIGHEST n_accepted among promises
    highest_n, adopted_v = -1, None
    for n_acc, v_acc in promises:
        if n_acc > highest_n and v_acc is not None:
            highest_n = n_acc
            adopted_v = v_acc

    chosen_v = adopted_v if adopted_v is not None else own_value
    print(f"[{proposer_name}] Phase 2a: ACCEPT(n={proposal_n}, v='{chosen_v}') "
          f"[{'adopted from quorum' if adopted_v else 'using own value'}]")

    accepted_count = 0
    for acc in acceptors:
        if random.random() < drop_prob:
            print(f"  (packet drop) {proposer_name} -> {acc.name}")
            continue
        if acc.on_accept(proposal_n, chosen_v):
            accepted_count += 1
            print(f"  ACCEPTED by {acc.name}")
        else:
            print(f"  NACK     by {acc.name} (promised={acc.n_promised})")

    if accepted_count >= quorum:
        print(f"[{proposer_name}] >>> VALUE CHOSEN: '{chosen_v}' ({accepted_count}/{len(acceptors)} acceptors) <<<")
        return chosen_v

    print(f"[{proposer_name}] FAILED Phase 2 (only {accepted_count}/{quorum} accepts)")
    return None


def main() -> None:
    random.seed(42)
    acceptors = [Acceptor(f"A{i}") for i in range(1, 6)]  # n=5, tolerates f=2 crashes

    print("=== Single-Decree Paxos (n=5 acceptors, quorum=3, f=2) ===")
    # Round 1: Proposer P1 proposes 'Alpha' with simulated packet drops
    v1 = run_proposer("P1", proposal_n=1, own_value="Alpha", acceptors=acceptors, drop_prob=0.15)

    # Round 2: Competing Proposer P2 arrives later with higher ballot n=2 and wants 'Beta'
    # Safety invariant: if 'Alpha' was already chosen by a majority, P2 MUST adopt 'Alpha'!
    v2 = run_proposer("P2", proposal_n=2, own_value="Beta", acceptors=acceptors, drop_prob=0.0)

    print("\n=== Final Acceptor State ===")
    for acc in acceptors:
        print(f"  {acc.name}: promised={acc.n_promised}, accepted=({acc.n_accepted}, '{acc.v_accepted}')")

    if v1 is not None and v2 is not None:
        assert v1 == v2, f"SAFETY VIOLATION: {v1} != {v2}"
        print(f"\nSafety Verified: Both proposers converged on '{v2}'!")


if __name__ == "__main__":
    main()

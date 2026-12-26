# Week 5: Consensus, Paxos, Byzantine Agreement & Rollback Recovery

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Sync vs Async consensus, Single-Decree Paxos, Byzantine Generals & LSP ($3f+1$), Fault models, SLIs/SLOs/SLAs/TLAs, FLP impossibility, Checkpointing, Orphan/In-transit messages, Domino effect, Livelock, Koo–Toueg Coordinated Checkpointing.

---

## 1. Consensus Problem & FLP Impossibility

Every non-faulty process proposes an input value and must agree on a single output value satisfying three properties:
1. **Termination:** Every non-faulty process eventually decides a value.
2. **Agreement:** All non-faulty processes decide the **same** value.
3. **Integrity (Validity):** The decided value was **proposed** by some process (in non-trivial form).

### Synchronous vs. Asynchronous Consensus
| Property | Synchronous System | Asynchronous System |
| :--- | :--- | :--- |
| Message delay bound | Known finite upper bound $\Delta$ | **Unbounded** (arbitrary delays) |
| Failure detection | Possible via timeouts | **Impossible** to distinguish slow node from crashed node |
| Crash-stop consensus ($f$ faults) | Solvable in **$f + 1$ rounds** ($n \ge f+1$) | **IMPOSSIBLE** (FLP Theorem, even for **$f = 1$**!) |
| Byzantine consensus (oral msgs) | Solvable iff **$n \ge 3f + 1$**, **$f + 1$ rounds** | Impossible without randomization / partial synchrony |

### FLP Impossibility Theorem (Fischer, Lynch, Paterson — 1985)
> In a **purely asynchronous** distributed system with reliable message delivery, **no deterministic consensus protocol** can guarantee *both* safety and liveness (termination) in the presence of even **one ($f = 1$) unannounced crash failure**.

**How real systems bypass FLP:**
- **Partial synchrony** (Paxos / Raft / ZAB): Guarantee **safety always**, guarantee **liveness** once the network stabilizes.
- **Randomization** (Ben-Or): Probabilistic termination.
- **Failure detectors** ($\diamond S$): Eventually accurate hints.

---

## 2. Single-Decree Paxos (Lamport)

Guarantees **safety under asynchrony, packet drops, reordering, and crash-stop failures** with **$n \ge 2f + 1$ acceptors** (majority quorum $Q = \lfloor n/2 \rfloor + 1$).

### Three Roles
- **Proposers:** Initiate proposals with unique, monotonically increasing ballot/proposal numbers $n$.
- **Acceptors:** Vote on proposals and persist promised/accepted state (`n_promised`, `n_accepted`, `v_accepted`).
- **Learners:** Learn the finally chosen value once a majority accepts it.

### Two-Phase Protocol (Prepare/Promise & Accept/Accepted)
```text
Proposer (P)                     Acceptor Quorum (majority of 2f+1)
     |                                    |
     |--- Phase 1a: PREPARE(n) ---------->|  (if n > n_promised:
     |                                    |   n_promised = n)
     |<-- Phase 1b: PROMISE(n, n_acc, v) -|  (returns highest accepted < n, if any)
     |                                    |
     | [Pick v of HIGHEST n_acc returned; |
     |  if none returned, pick own value] |
     |                                    |
     |--- Phase 2a: ACCEPT(n, v) -------->|  (if n >= n_promised:
     |                                    |   n_promised=n, n_acc=n, v_acc=v)
     |<-- Phase 2b: ACCEPTED(n, v) -------|  (majority => v is CHOSEN!)
```

- **Why Safety Holds:** Any two majority quorums intersect in at least **one acceptor**. That acceptor remembers the highest-numbered accepted proposal and forces any later proposer (in Phase 1b) to adopt that same value!
- **Livelock (Dueling Proposers):** Two proposers repeatedly preempt each other's `PREPARE` before Phase 2 completes → Paxos violates guaranteed termination unless using a **distinguished leader** (Multi-Paxos) or randomized backoff.
- **Crash Fault Bound:** Tolerates $f$ crashes using **$n = 2f + 1$** acceptors.

---

## 3. Fault Models & Byzantine Generals Problem (LSP)

### Fault Taxonomy
- **Fail-Stop (Crash):** Node halts cleanly and others can detect it.
- **Crash-Recovery:** Node halts and may restart with durable state.
- **Omission:** Drops send/receive messages.
- **Byzantine (Arbitrary):** Node may lie, send conflicting messages to different peers, collude, or act maliciously!

### Lamport–Shostak–Pease (LSP) Byzantine Generals Problem
A Commanding General sends an order (`ATTACK` / `RETREAT`) to $n-1$ Lieutenants; up to $f$ generals (possibly including the Commander) are traitors.
- **Goal (Interactive Consistency):**
  1. All loyal lieutenants obey the **same** order.
  2. If the commander is loyal, all loyal lieutenants obey the **commander's** order.
- **Key Theorems (Oral / Unsigned Messages):**
  - **No solution exists for $n = 3, f = 1$** (the famous 3-generals triangle impossibility!).
  - **Solution $OM(f)$ exists iff:**
    $$n \ge 3f + 1 \qquad \text{and requires } \mathbf{f + 1} \text{ rounds of message exchange}$$
- **With Signed (Unforgeable) Messages ($SM(f)$):** Solvable for any $n \ge f + 2$ (traitors cannot forge signatures).

### Reliability Metrics: SLIs, SLOs, SLAs & TLAs
| Term | Full Name | Meaning | Example |
| :--- | :--- | :--- | :--- |
| **SLI** | Service Level Indicator | Quantitative **measurement** of service behavior | Request latency p99 = `180 ms`, error rate = `0.05%` |
| **SLO** | Service Level Objective | Internal **target/range** for an SLI | p99 latency $\le 250\text{ ms}$ for 99.9% of requests |
| **SLA** | Service Level Agreement | External **legal contract** with penalty if SLO breached | 99.9% uptime/month or 10% billing credit |
| **TLA** | Three-Letter Acronym | Shorthand naming convention in SRE/cloud ops | SLI, SLO, SLA, RPO, RTO |

*(Availability math: 99.9% "three nines" $\approx 43.8$ min/month downtime; 99.99% "four nines" $\approx 4.38$ min/month; 99.999% "five nines" $\approx 26.3$ sec/month.)*

---

## 4. Checkpointing & Rollback Recovery

When a node crashes, distributed applications roll back to a **consistent recovery line** (a set of local checkpoints containing no orphan messages).

### Critical Message Types During Recovery
| Message Type | Definition | Breaks Consistency? | How Handled |
| :--- | :--- | :---: | :--- |
| **Orphan Message** | **Received** *after* the receiver's checkpoint? No: **Receive is BEFORE receiver's checkpoint, Send is AFTER sender's checkpoint** (effect without cause!) | **YES (Inconsistent!)** | Must roll back further (causes **domino effect**) |
| **In-Transit (Lost) Message** | **Send is BEFORE** sender's checkpoint, **Receive is AFTER** receiver's checkpoint | No (recoverable) | Logged in channel state or resent upon recovery |

### Uncoordinated Checkpointing Hazards
- **Domino Effect:** Uncoordinated local checkpoints can force cascading rollbacks **all the way back to the initial state** $t = 0$ because of orphan messages.
- **Livelock During Recovery:** Two processes repeatedly restart and exchange messages causing one another to roll back indefinitely without making forward progress.

### Koo–Toueg Coordinated Checkpointing Algorithm
Eliminates the **domino effect** by coordinating only the **dependent subset** of processes:
1. **Phase 1 (Tentative Checkpoints):**
   - Initiator takes a **tentative checkpoint** and sends `TAKE_CHECKPOINT` to all processes from which it received messages since its last checkpoint.
   - Recipients recursively propagate the request to their own causal dependencies.
   - If a process cannot checkpoint (busy/refused), it replies `NO` → **abort entire checkpoint** (discard tentative states).
2. **Phase 2 (Commit / Abort):**
   - If all dependent processes reply `YES`, initiator broadcasts `COMMIT` → tentative checkpoints become **permanent**.
   - Otherwise, broadcasts `ABORT` → discard tentative checkpoints.
- **Key Advantages:** **Domino-effect free**, keeps only **1 permanent checkpoint per process** (low storage), suspends only dependent processes briefly during Phase 1.

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Paxos vs. Byzantine Fault Bounds:**
>    - Crash-stop (Paxos/ZAB/Raft): **$n \ge 2f + 1$**.
>    - Byzantine (oral/unsigned LSP): **$n \ge 3f + 1$** and **$f + 1$ rounds**.
> 2. **FLP Impossibility:** Applies to **asynchronous** deterministic systems with even **$f = 1$** crash fault.
> 3. **Paxos Phase 1b Value Rule:** Proposer MUST adopt the value associated with the **highest accepted proposal number** returned in the quorum's `PROMISE` messages (NOT the most frequent value!).
> 4. **Orphan vs. In-Transit Message:** **Orphan** = receive saved, send NOT saved (*inconsistent cut!*). **In-transit** = send saved, receive NOT saved (*consistent*, just log/replay).
> 5. **SLI vs. SLO vs. SLA:** SLI = metric | SLO = target | SLA = contract with consequences.

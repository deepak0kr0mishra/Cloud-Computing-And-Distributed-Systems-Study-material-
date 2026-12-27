# Week 5: Consensus, Paxos, Byzantine Agreement & Rollback Recovery

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Synchronous vs Asynchronous Consensus, FLP Impossibility, Single-Decree Paxos (Prepare/Promise/Accept/Accepted), Multi-Paxos, Fault Models, Byzantine Generals Problem & Lamport–Shostak–Pease (LSP, $3f+1$), Signed Messages, SLIs/SLOs/SLAs/TLAs, Availability Math, Checkpointing, Consistent Cuts, Orphan vs In-Transit Messages, Domino Effect, Livelock, Message Logging, Koo–Toueg Coordinated Checkpointing.

---

## 1. The Consensus Problem & FLP Impossibility

**Consensus** is the foundational problem of distributed computing: $n$ processes each start with an input proposal $v_i$ and must irrevocably decide on an output value $d_i$.

### Three Formal Properties
1. **Termination (Liveness):** Every non-faulty process eventually decides some value.
2. **Agreement (Safety):** All non-faulty processes decide the **same** value ($d_i = d_j$).
3. **Validity / Integrity (Non-triviality):** If a process decides $v$, then $v$ was **proposed** by some process (in the crash-stop model, prevents the trivial cheat "always decide `0`").

*(Related problem: **Interactive Consistency** — every non-faulty node agrees on the **vector** of all nodes' input values; **Atomic Broadcast** — equivalent to repeated consensus!)*

### Synchronous vs. Asynchronous Consensus
| Property | Synchronous System | Asynchronous System |
| :--- | :--- | :--- |
| **Message delay** | Known finite upper bound $\Delta$ | **Unbounded** (messages can be delayed arbitrarily) |
| **Clock drift** | Bounded | Arbitrary / no global clock |
| **Failure detection** | **Exact** (silence past $\Delta$ = crashed!) | **Impossible** (cannot tell slow node from dead node) |
| **Crash-stop consensus ($f$ faults)** | Solvable in **$f + 1$ rounds** ($n \ge f + 1$) | **IMPOSSIBLE** (FLP Theorem, even for **$f = 1$**!) |
| **Byzantine consensus (oral msgs)** | Solvable iff **$n \ge 3f + 1$**, **$f + 1$ rounds** | Impossible deterministically without partial sync / randomization |

### FLP Impossibility Theorem (Fischer, Lynch, Paterson — 1985)
> In a **purely asynchronous** distributed system with reliable message delivery (no message loss), **no deterministic consensus protocol** can guarantee *both* safety and liveness (termination) in the presence of even **one ($f = 1$) unannounced crash failure**.

**Proof Intuition (Exam Concept):**
- A system state is **bivalent** if *either* `0` or `1` can still be decided depending on message ordering, and **univalent** if only one decision (`0`-valent or `1`-valent) is possible.
- Step 1: Show there exists an initial **bivalent** configuration.
- Step 2: Show that from any bivalent state, an adversary delaying just **one message** (indistinguishable from 1 crashed node!) can steer execution into *another* bivalent state forever — **preventing termination!**

**How Real Systems Bypass FLP:**
1. **Partial Synchrony (Paxos, Raft, ZAB):** *Always* guarantee **safety** even during total asynchrony; guarantee **liveness** once the network stops dropping/delaying messages for long enough.
2. **Randomization (Ben-Or's Algorithm):** Achieves **probabilistic termination** (terminates with probability `1`).
3. **Unreliable Failure Detectors ($\diamond S$, Chandra & Toueg):** Weak eventual accuracy hints are enough to circumvent FLP.

*(Note: **Two-Phase Commit / 2PC** is **NOT** a fault-tolerant consensus protocol — it is a **blocking** protocol: if the coordinator crashes after participants vote `YES`, participants stay stuck indefinitely!)*

---

## 2. Single-Decree Paxos (Lamport, 1998)

Paxos achieves safe crash-stop consensus across asynchronous, unreliable networks (packet loss, reordering, duplication) using **$n \ge 2f + 1$ acceptors** (majority quorum $Q = \lfloor n/2 \rfloor + 1$).

### Three Logical Roles (One Server Can Play All Three!)
- **Proposers:** Receive client values and drive consensus rounds using **globally unique, monotonically increasing proposal/ballot numbers `n`** (e.g., `(round_num, node_id)`).
- **Acceptors:** Fault-tolerant memory/voting nodes that persist **3 variables** to stable storage:
  - `n_promised`: highest proposal number promised so far (initially `-1`).
  - `n_accepted`: proposal number of last accepted value (initially `-1`).
  - `v_accepted`: value of last accepted proposal (initially `NONE`).
- **Learners:** Discover the chosen value once a majority of acceptors accept it.

### Two-Phase Protocol Flow
```text
Proposer (P)                        Acceptor Quorum (majority of 2f+1)
     |                                         |
     |--- Phase 1a: PREPARE(n) --------------->|
     |      (If n > n_promised:                |
     |         n_promised := n                 |
     |         reply PROMISE(n, n_acc, v_acc)  |
     |       else: reject/ignore)              |
     |<-- Phase 1b: PROMISE(n, n_acc, v_acc) --|
     |                                         |
     | [SAFETY RULE: From the quorum replies,  |
     |  find entry with HIGHEST n_acc != -1.   |
     |  If found, set v := its v_acc!          |
     |  Otherwise, set v := P's own value.]    |
     |                                         |
     |--- Phase 2a: ACCEPT(n, v) ------------->|
     |      (If n >= n_promised:               |
     |         n_promised := n                 |
     |         n_accepted := n                 |
     |         v_accepted := v                 |
     |         reply ACCEPTED(n, v)            |
     |       else: reject/NACK)                |
     |<-- Phase 2b: ACCEPTED(n, v) ------------|
     |                                         |
     |  [Majority ACCEPTED => v is CHOSEN!]    |
```

### Why Paxos Safety ALWAYS Holds (Quorum Intersection Proof!)
Suppose value `v` was **chosen** at proposal number `n` by majority quorum $Q_1$. Now consider any *later* proposal `n' > n` that collects promises from majority quorum $Q_2$:
1. Since $|Q_1| > \frac{N}{2}$ and $|Q_2| > \frac{N}{2}$, **$Q_1 \cap Q_2 \ne \emptyset$** — at least **one acceptor $a$** is in *both* quorums!
2. Because `a` accepted `(n, v)` *before* promising `n'` (otherwise `n` couldn't have been accepted after `n'` promised!), `a` **MUST return** an accepted value with proposal number $\ge n$ to `P'` in Phase 1b.
3. By induction, the **highest-numbered accepted proposal** seen by `P'` must also have value **`v`**!
4. Therefore, Phase 2a forces `P'` to propose **`v`** again — **a second different value can NEVER be chosen!**

### Livelock (Dueling Proposers) & Multi-Paxos
- **Dueling Proposers:** Two proposers `P1` and `P2` alternate sending higher `PREPARE` numbers before the other finishes Phase 2:
  `P1: PREPARE(1)` → `P2: PREPARE(2)` → `P1: ACCEPT(1)` (rejected!) → `P1: PREPARE(3)` → `P2: ACCEPT(2)` (rejected!) → **infinite livelock!**
  - *Crucial:* Dueling proposers break **liveness (termination)**, **NEVER safety!**
- **Fix:** Randomized backoff OR elect a **distinguished stable Leader** (**Multi-Paxos**). Once a leader wins Phase 1 for a log stream, steady-state writes **skip Phase 1** and run only **Phase 2 (`ACCEPT`/`ACCEPTED`) — 1 RTT per write!**

### Consensus Family Comparison
| Protocol | Consensus Style | Fault Model | Min Replicas | Steady-State Cost | Used By |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Single-Decree Paxos** | One value | Crash-stop | $2f + 1$ | 2 RTT | Theoretical core |
| **Multi-Paxos** | Replicated log | Crash-stop | $2f + 1$ | **1 RTT** (leader skips P1) | Google Chubby, Spanner |
| **ZAB** | Atomic broadcast | Crash-stop | $2f + 1$ | 1 RTT (leader broadcast) | Apache ZooKeeper |
| **Raft** | Replicated log | Crash-stop | $2f + 1$ | 1 RTT (leader append) | etcd, CockroachDB, TiKV |
| **PBFT** | Replicated SM | **Byzantine** | **$3f + 1$** | 3 phases (`Pre-Prep`, `Prep`, `Commit`) | Permissioned blockchains |

---

## 3. Fault Models & Byzantine Generals Problem (LSP, 1982)

### Fault Taxonomy (Weakest → Strongest Adversary)
1. **Fail-Stop (Crash):** Node stops cleanly and others reliably detect the crash.
2. **Crash-Recovery:** Node halts silently and may restart later using durable disk logs.
3. **Omission Faults:** Node intermittently drops outgoing (*send-omission*) or incoming (*receive-omission*) messages.
4. **Timing Faults:** Messages/computations miss known synchronous deadline bounds.
5. **Byzantine (Arbitrary) Faults:** Node may **lie**, **equivocate** (send `ATTACK` to L1 and `RETREAT` to L2!), delay, corrupt data, or **collude** maliciously with other traitors.

### Lamport–Shostak–Pease (LSP) Byzantine Generals Problem
One **Commanding General** sends an order (`ATTACK` / `RETREAT`) to $n - 1$ **Lieutenants**. Up to **$f$** generals (possibly including the Commander!) are **traitors**.

**Two Interactive Consistency Conditions:**
- **IC1 (Agreement):** All *loyal* lieutenants obey the **same** order.
- **IC2 (Validity):** If the *commander* is loyal, every loyal lieutenant obeys the **commander's** order.

### Why `n = 3, f = 1` Is IMPOSSIBLE (Oral / Unsigned Messages)
```text
Scenario A: Traitor Commander          Scenario B: Loyal Commander, Traitor L2
        C (Traitor)                            C (Loyal: 'ATTACK')
       /           \                          /                   \
  ATTACK          RETREAT                 ATTACK                 ATTACK
     /               \                      /                       \
   L1 <---RETREAT--- L2                   L1 <----RETREAT (LIE!)--- L2
```
Look at **L1's exact view** in both scenarios:
- Scenario A: `L1` hears `ATTACK` from `C` and `RETREAT` from `L2`. (To satisfy IC1, `L1` and `L2` must agree — say `RETREAT`.)
- Scenario B: `L1` hears `ATTACK` from `C` and `RETREAT` from `L2` (**100% indistinguishable!**). If `L1` picks `RETREAT`, it **violates IC2** because loyal `C` ordered `ATTACK`!
- **Conclusion:** **NO oral-message solution exists for $n = 3, f = 1$!**

### The Recursive Oral Messages Algorithm `OM(f)`
> **Theorem (LSP, 1982):** With **oral (unsigned) messages**, `OM(f)` solves Byzantine Generals **if and only if**:
> $$\mathbf{n \ge 3f + 1} \qquad \text{and executes in } \mathbf{f + 1} \text{ synchronous rounds}$$

- **Base case `OM(0)`:** Commander sends value to every lieutenant; each lieutenant uses that value directly.
- **Recursive step `OM(f)` ($f > 0$):**
  1. Commander sends its order $v_i$ to each lieutenant $L_i$ (Round 1).
  2. Each lieutenant $L_i$ acts as the commander in **`OM(f - 1)`** to relay $v_i$ to the other $n - 2$ lieutenants (Rounds $2 \dots f + 1$).
  3. Each lieutenant takes **`majority(v_1, ..., v_{n-1})`** (default `RETREAT` on tie).

- **Worked Trace: `OM(1)` with `n = 4, f = 1` (Loyal C = `ATTACK`, Traitor `L3`):**
  - Round 1: `C` sends `ATTACK` to `L1, L2, L3`.
  - Round 2: `L1` gets `ATTACK` (from `L2`) and `RETREAT` (lie from `L3`). `L1` vector = `[ATTACK, ATTACK, RETREAT]` → **majority = `ATTACK`!**
  - Round 2: `L2` gets `ATTACK` (from `L1`) and `RETREAT` (lie from `L3`). `L2` vector = `[ATTACK, ATTACK, RETREAT]` → **majority = `ATTACK`!**
  - Both loyal lieutenants agree on `ATTACK` → **IC1 & IC2 satisfied!**
- **Message Complexity of `OM(f)`:** Exponential — **$O(n^{f+1})$** messages!

### Signed Messages `SM(f)` (Digital Signatures)
When generals can attach **unforgeable cryptographic signatures**:
- Traitors **cannot lie** about what a loyal commander ordered (signatures fail verification!).
- **Result:** `SM(f)` solves Byzantine agreement for **any $n \ge f + 2$** (in $f + 1$ rounds)!

---

## 4. Reliability Engineering: SLIs, SLOs, SLAs, TLAs & Availability Math

| Term | Full Name | Role | Concrete Example |
| :--- | :--- | :--- | :--- |
| **SLI** | Service Level Indicator | Quantitative **measurement** of service quality | p99 latency = `180 ms`; HTTP 5xx error rate = `0.04%` |
| **SLO** | Service Level Objective | Internal **target threshold** for an SLI | p99 latency $\le 250\text{ ms}$ for 99.9% of requests |
| **SLA** | Service Level Agreement | External **legal contract** with penalties if SLO breaks | 99.9% monthly uptime or 10% service credit |
| **TLA** | Three-Letter Acronym | Standard SRE/cloud naming convention | SLI, SLO, SLA, RPO, RTO, MTBF, MTTR |
| **RPO** | Recovery Point Objective | Max acceptable **data loss** measured in time | `RPO = 5 min` (backups every 5 min) |
| **RTO** | Recovery Time Objective | Max acceptable **downtime** to restore service | `RTO = 15 min` |

- **Availability Formula:** $\text{Availability} = \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}}$ (`Error Budget = 1 - Availability`).
- **Downtime Table** (1 month = 30.4375 days = 43,830 min; 1 year = 525,960 min):

| Availability ("Nines") | Error Budget | Downtime / Month | Downtime / Year |
| :---: | :---: | :---: | :---: |
| **99%** (2 nines) | 1% | ~7.3 hours | ~3.65 days |
| **99.9%** (3 nines) | 0.1% | **~43.8 min** | ~8.77 hours |
| **99.99%** (4 nines) | 0.01% | **~4.38 min** | ~52.6 min |
| **99.999%** (5 nines) | 0.001% | **~26.3 sec** | ~5.26 min |

- **Composite Availability (Worked Mini-Check):**
  - **Series** (both A and B must work): $A_{\text{series}} = A_1 \times A_2$ (e.g., `0.99 × 0.99 = 0.9801 = 98.01%`).
  - **Parallel** (redundant A or B): $A_{\text{parallel}} = 1 - (1 - A_1)(1 - A_2)$ (e.g., `1 - (0.01)(0.01) = 0.9999 = 99.99%`).

---

## 5. Checkpointing & Rollback Recovery

When a node crashes in a long-running distributed computation, it rolls back to a **saved checkpoint** rather than restarting from scratch. A global **recovery line** must form a **consistent global state**.

### Critical Message Types Across a Cut
```text
P0: ---[C0]----send(m2)--------send(m1)-------->
                  \               \
                   \ (IN-TRANSIT)  \ (ORPHAN! INCONSISTENT!)
                    v               v
P1: ---recv(m1)---[C1]---------recv(m2)-------->
```
| Message Type | Send vs. Checkpoint | Receive vs. Checkpoint | Consistent? | Remedy |
| :--- | :--- | :--- | :---: | :--- |
| **Orphan Message (`m1`)** | **After** sender's checkpoint (NOT saved!) | **Before** receiver's checkpoint (**saved!**) | **NO — Effect without cause!** | Roll receiver back before `recv(m1)` (causes **domino effect**!) |
| **In-Transit / Lost (`m2`)** | **Before** sender's checkpoint (**saved!**) | **After** receiver's checkpoint (NOT saved!) | **YES** (consistent cut!) | Log in channel state or retransmit on recovery |

### Three Checkpointing Strategies
| Strategy | How Checkpoints Are Taken | Domino Effect? | Storage / Overhead |
| :--- | :--- | :---: | :--- |
| **Uncoordinated (Independent)** | Each node checkpoints whenever it wants | **YES!** (worst case: rolls all the way back to $t = 0$!) | Low runtime overhead; **must keep many old checkpoints** |
| **Coordinated (Blocking / Non-Blocking)** | Nodes coordinate to form a guaranteed consistent recovery line (e.g., **Koo–Toueg**, Chandy–Lamport) | **NO** | Keep only **1 permanent checkpoint** per process |
| **Communication-Induced (CIC)** | Piggybacks info on app messages to force extra local checkpoints that prevent useless checkpoints | **NO** | Extra forced checkpoints; no explicit coordination msgs |

### Livelock During Rollback Recovery
Even *with* recovery, two processes `P0` and `P1` can experience **livelock**:
- `P0` crashes and rolls back → sends recovery notice → `P1` rolls back to remove an orphan message → during replay, `P1` misses a message from `P0` → forces `P0` to roll back again → **active infinite rollback loop with zero forward progress!**

### Message Logging (Alternative to Rollback Cascades)
Relies on the **Piecewise Deterministic (PWD)** assumption: a process's execution is deterministic *except* for non-deterministic events (like message arrivals). Log incoming messages so a crashed node replays deterministically without forcing peers to roll back:
- **Pessimistic logging:** Log every message synchronously to stable storage **before** processing → **no orphans ever**, slow normal execution.
- **Optimistic logging:** Log asynchronously in batches → fast normal execution, **brief rollback risk** if node crashes before flushing.
- **Causal logging:** Piggyback causal dependency info on messages → low latency, **no orphans**, slightly larger message headers.

### Koo–Toueg Coordinated Checkpointing Algorithm
Guarantees a **consistent, domino-effect-free** snapshot while involving **only the minimal dependent subset** of processes (not necessarily the entire data center!).

```text
Phase 1 — Take Tentative Checkpoints:
  1. Initiator takes a TENTATIVE checkpoint (does not discard old permanent one).
  2. Sends TAKE_CHECKPOINT(initiator) to all processes Q from which it
     RECEIVED messages since its last permanent checkpoint.
  3. Each Q receiving TAKE_CHECKPOINT:
       - If willing/able to checkpoint: take tentative checkpoint and
         recursively forward TAKE_CHECKPOINT to its own dependencies.
       - If busy/refuses (or already failed): reply NO.
  4. Process replies YES iff it took a tentative checkpoint AND all its
     recursive children replied YES.

Phase 2 — Commit or Abort (Atomic 2PC):
  - If Initiator receives YES from all dependent processes:
      Broadcast COMMIT  -> tentative checkpoints become PERMANENT; discard old ones!
  - Otherwise (any NO / timeout):
      Broadcast ABORT   -> discard tentative checkpoints; keep old permanent ones!
```

- **Key Guarantees:**
  1. **Completely domino-effect free.**
  2. Each process stores **at most 1 permanent checkpoint** (plus 1 temporary tentative checkpoint during the protocol).
  3. Suspends only **dependent** processes briefly during Phase 1 (reduces overhead vs. global freeze).

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **FLP Impossibility:** Applies to **purely asynchronous deterministic** systems with even **$f = 1$** crash fault.
> 2. **2PC Is Blocking:** Two-Phase Commit is *not* fault-tolerant consensus; a coordinator crash blocks participants holding locks.
> 3. **Fault Thresholds:** Crash sync = **`f+1`** | Paxos/Raft/ZAB = **`2f+1`** | Byzantine oral LSP = **`3f+1`** (**`f+1` rounds**) | Signed LSP = **`f+2`**.
> 4. **Paxos Phase 1b Value Rule:** Always adopt the value with the **highest `n_accepted`** returned by the quorum (NEVER the most frequent value!).
> 5. **Dueling Proposers:** Hurts **liveness** (livelock), **never** hurts **safety**.
> 6. **Orphan vs. In-Transit:** **Orphan** = receive saved, send NOT saved (*INCONSISTENT cut → domino effect*). **In-transit** = send saved, receive NOT saved (*consistent*, log/resend).
> 7. **Koo–Toueg:** Coordinates **only causally dependent** processes (not necessarily all nodes), atomic 2-phase commit/abort, stores **1 permanent checkpoint** per node.
> 8. **SLI / SLO / SLA:** SLI = metric | SLO = internal target | SLA = legal contract with penalties.

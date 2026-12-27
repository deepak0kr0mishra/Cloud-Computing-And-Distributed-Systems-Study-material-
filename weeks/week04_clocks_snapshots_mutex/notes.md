# Week 4: Clocks, Global Snapshots & Distributed Mutual Exclusion

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Clock Skew/Drift, External vs Internal Sync, Cristian's Algorithm & Error Bounds, NTP, Berkeley Algorithm, Datacenter Time Protocol (DTP), Happens-Before, Lamport Timestamps, Vector Timestamps, Global State & Chandy–Lamport Snapshot, Mutual Exclusion (Central, Token Ring, Lamport, Ricart–Agrawala, Maekawa), Deadlocks, Google Chubby Locks.

---

## 1. Physical Clocks: Skew, Drift & Synchronization Bounds

Every computer tracks time with a **quartz crystal oscillator** counting ticks in a hardware register. Due to temperature, voltage, and manufacturing differences, oscillators run slightly faster or slower than real UTC time.

### Key Definitions & Fundamental Inequalities
- **Clock Skew ($\theta$):** The instantaneous difference between two clocks at real time $t$:
  $$\theta_{ij}(t) = |C_i(t) - C_j(t)|$$
- **Clock Drift Rate ($\rho$):** Maximum rate at which a clock deviates from a perfect UTC clock ($C_{\text{ideal}}(t) = t$):
  $$1 - \rho \le \frac{dC_i}{dt} \le 1 + \rho$$
  *(Typical quartz clock drift: $\rho \approx 10^{-6}$ to $10^{-5}$, i.e., ~1–10 ppm, or ~0.1–0.9 sec/day.)*
- **External Synchronization (Bound $D$):** Every node $i$ stays within $D$ of an authoritative UTC source $S$:
  $$\forall i: |S(t) - C_i(t)| < D$$
- **Internal Synchronization (Bound $D$):** Every *pair* of nodes stays within $D$ of each other (even if offset from real UTC!):
  $$\forall i, j: |C_i(t) - C_j(t)| < D$$
- **Crucial Exam Relationship:** External sync with bound $D$ **implies** internal sync with bound **$2D$** (by triangle inequality: one node at $+D$, another at $-D$). The converse is **false**.
- **Maximum Resynchronization Interval ($\Delta t$):** To keep two clocks drifting in *opposite* directions ($\rho$ fast vs $\rho$ slow) within max allowed skew $\delta$:
  $$2\rho \cdot \Delta t \le \delta \implies \mathbf{\Delta t = \frac{\delta}{2\rho}}$$
- **Rule on Backward Jumps:** **Never** set a physical clock abruptly *backward* (breaks `make`, distributed logs, and database timestamps!). Use **slewing** — gradually slowing down clock ticks until it catches up smoothly.

---

## 2. Physical Clock Synchronization Algorithms

### A. Cristian's Algorithm (External Sync, Client–Server)
```text
Client:  T0 (send req) --------------------------- T1 (recv reply)
                \                                 /
                 \  request          reply       /
                  v                             ^
Server:                  T_server (UTC)
```
- **Round-Trip Time:** $\text{RTT} = T_1 - T_0$.
- **Estimated Server Time at $T_1$:**
  $$T_{\text{new}} = T_{\text{server}} + \frac{\text{RTT}}{2} = T_{\text{server}} + \frac{T_1 - T_0}{2}$$
- **Accuracy / Error Bound Derivation:** If minimum one-way transmission time is $\min$ (known lower bound), the server reply could have been sent as early as $T_0 + \min$ (giving server time $T_{\text{server}} + \text{RTT} - \min$ now) or as late as $T_1 - \min$ (giving $T_{\text{server}} + \min$ now). Half the width of that interval is the exact error bound:
  $$\mathbf{\text{Error} \le \pm\left(\frac{\text{RTT}}{2} - \min\right)}$$
  *(If $\min$ is not given, assume $\min = 0 \implies \text{Error} \le \pm\frac{\text{RTT}}{2}$.)*
- **Optimization:** Run multiple probes and pick the reply with the **smallest RTT** (tightest accuracy bound!).
- **Weakness:** Single time server = **single point of failure**; vulnerable to asymmetric paths and reply spikes.

### B. NTP — Network Time Protocol (External Sync, Hierarchical)
Synchronizes machines over the public Internet using a hierarchy of **Strata**:
- **Stratum 0:** High-precision hardware reference clocks (atomic clocks, GPS receivers — *not* directly on IP network).
- **Stratum 1:** Primary servers directly wired to Stratum 0.
- **Stratum 2, 3, ...:** Secondary servers syncing from the stratum above (accuracy degrades per hop; max valid = **Stratum 15**, **Stratum 16 = unsynchronized**).

**Three Operating Modes:** Multicast (LAN), Procedure-Call (Cristian-like client–server), and **Symmetric** (highest accuracy, peer-to-peer between Stratum 1/2 servers).

**4-Timestamp Exchange Formula** ($t_1$: client send, $t_2$: server recv, $t_3$: server send, $t_4$: client recv):
$$\text{Round-trip Delay } d = (t_4 - t_1) - (t_3 - t_2)$$
$$\text{Clock Offset } o = \frac{(t_2 - t_1) + (t_3 - t_4)}{2}$$
$$\text{Accuracy Bound} = \pm \frac{d}{2}$$
*(Notice NTP subtracts server processing time $t_3 - t_2$ out of RTT!)*

### C. Berkeley Algorithm (Internal Sync, Master–Slave)
Designed for clusters **without** external GPS/atomic receivers:
1. Elected **time daemon (master)** polls all slave machines periodically for their current clock readings.
2. Master estimates RTT to each slave to adjust readings to a common instant.
3. Master computes a **fault-tolerant average** — **discards outlier clocks** that deviate wildly from the rest (so one broken clock cannot poison the whole cluster!).
4. Master sends each machine (including itself) a **relative offset** (`+12 ms`, `-4 ms`), **NOT** an absolute timestamp (reduces sensitivity to message delay during broadcast).
5. If the master crashes, a new master is elected.

### D. Datacenter Time Protocol (DTP — Hardware Physical Layer)
Traditional software protocols (NTP/PTP) suffer microseconds of jitter from OS scheduling, interrupts, and NIC driver queues. **DTP** pushes clock synchronization directly down into the **physical (PHY) layer** of data-center switches:
- Piggybacks tiny timestamp messages on idle PHY control characters between links.
- Achieves **sub-microsecond (~25 ns)** internal clock sync across an entire data center with **zero CPU/software overhead**.

### Physical Clock Sync Comparison Table
| Algorithm | Sync Type | Topology | Accuracy | Fault Tolerance |
| :--- | :---: | :--- | :--- | :--- |
| **Cristian** | External | Client–Server | $\pm(\text{RTT}/2 - \min)$ | Single point of failure |
| **NTP** | External | Hierarchical Strata (0–15) | ms (WAN), sub-ms (LAN) | Redundant servers + outlier filter |
| **Berkeley** | **Internal** | Master–Slave | ms (LAN) | Outlier discard + master re-election |
| **DTP** | **Internal** | Switch PHY layer | **~tens of ns** (DC) | Distributed across switch links |

---

## 3. Logical Clocks: Happens-Before, Lamport & Vector Timestamps

When physical clocks can never be perfectly synchronized, we order events using **causality** instead of wall-clock time.

### Lamport's Happens-Before Relation ($\to$)
A **strict partial order** (irreflexive, asymmetric, transitive) defined by 3 rules:
1. **Program order:** If $a$ and $b$ occur on the **same process** and $a$ executes before $b$, then $a \to b$.
2. **Message order:** If $a = \text{send}(m)$ and $b = \text{receive}(m)$, then $a \to b$.
3. **Transitivity:** If $a \to b$ and $b \to c$, then $a \to c$.
- **Concurrent events ($a \parallel b$):** Neither $a \to b$ nor $b \to a$ (no causal chain connects them).

### A. Lamport Scalar Timestamps ($L$)
Each process $P_i$ holds one integer counter $L_i$ (initially `0`).
1. Before each local event or `send`: $L_i \leftarrow L_i + 1$ (piggyback $L_i$ on sent message).
2. On `receive(m, t)`: $L_i \leftarrow \max(L_i, t) + 1$.

- **Fundamental Property (One-Way ONLY!):**
  $$a \to b \implies L(a) < L(b)$$
- **CRITICAL LIMITATION:** The converse is **FALSE**! $L(a) < L(b)$ does **NOT** imply $a \to b$!  
  *(Example: `P0` has event `a` with `L(a)=1`; `P1` independently has two local events `x` (`L=1`) and `y` (`L=2`). Then `L(a) = 1 < 2 = L(y)`, yet `a ∥ y`!)*
- **Total Ordering Tie-Breaker:** Break equal timestamps using unique process IDs: $(L(a), P_a) < (L(b), P_b) \iff L(a) < L(b) \lor (L(a) = L(b) \land P_a < P_b)$.
- **Overhead:** **$O(1)$** space per node and **$O(1)$** per message.

### B. Vector Timestamps ($V$)
Each process $P_i$ maintains a vector $V_i[0 \dots N-1]$ of length $N$ (initially all `0`s).
1. Local event / `send`: $V_i[i] \leftarrow V_i[i] + 1$ (piggyback full vector $V_i$).
2. On `receive(m, W)`:
   $$\forall k \in \{0 \dots N-1\}: V_i[k] \leftarrow \max(V_i[k], W[k]), \quad \text{then } V_i[i] \leftarrow V_i[i] + 1$$

- **Comparison Rules:**
  - $V(a) \le V(b) \iff \forall k: V(a)[k] \le V(b)[k]$.
  - $V(a) < V(b) \iff V(a) \le V(b) \land V(a) \ne V(b)$.
- **Exact Causality Characterization (IF AND ONLY IF!):**
  $$\mathbf{a \to b \iff V(a) < V(b)}$$
- **Concurrency Test:** If $V(a) \not\le V(b)$ **and** $V(b) \not\le V(a)$, then **$a \parallel b$**.
- **Charron-Bost Theorem (1991):** Vector clocks capturing exact causality in an $N$-process system **require vector size at least $N$** (cannot be compressed below $\Omega(N)$ in the worst case!).
- **Overhead:** **$O(N)$** space per node and **$O(N)$** per message.

---

## 4. Global State & Chandy–Lamport Distributed Snapshot Algorithm

A **global state** of a distributed system = (local state of every process $P_i$) $\cup$ (set of **in-transit messages** currently on every directed channel $c_{ij}$).
- **Consistent Global State (Consistent Cut):** A cut where for every event $e_2$ inside the cut, every causally preceding event $e_1 \to e_2$ is **also** inside the cut. Equivalently: **no message is recorded as *received* without also being recorded as *sent***!

### Chandy–Lamport Algorithm (Assumes **FIFO** Channels!)
Captures a consistent global snapshot **without halting normal application execution**.

```text
Initiator (P_i):
  1. Record own local state.
  2. Immediately send MARKER on ALL outgoing channels (before any new app msg).

Any Process (P_j) receiving MARKER on incoming channel c:
  if P_j has NOT recorded its local state yet:     // FIRST MARKER
      - Record P_j's local state.
      - Record state(c) := EMPTY (∅).
      - Send MARKER on ALL outgoing channels of P_j.
      - Start logging incoming app msgs on all OTHER incoming channels c' != c.
  else:                                             // SUBSEQUENT MARKER
      - Stop logging on channel c.
      - Final state(c) := all app msgs logged on c since local state was saved.
```

- **Why FIFO Channels Are Strictly Mandatory:** In a FIFO channel, the `MARKER` acts as an exact fence: every pre-snapshot message arrives *before* the `MARKER`, and every post-snapshot message arrives *after* it. Without FIFO, a post-snapshot message could overtake the `MARKER` and get erroneously included in the snapshot (**inconsistent cut**!).
- **Message Complexity:** Exactly **$|E|$** marker messages (1 per directed channel). For a fully connected graph of $N$ nodes: **$N(N-1)$** markers.
- **Note on Application Messages:** Application messages are **NOT blocked**; total money/tokens across processes + channels is strictly conserved!

---

## 5. Distributed Mutual Exclusion (Mutex)

Ensures at most one process executes inside a **Critical Section (CS)** at a time.

### Requirements & Performance Metrics
- **Properties:** **Safety** (mutual exclusion), **Liveness** (no deadlock, no starvation), **Fairness** (requests granted in happens-before order).
- **Metrics:** **Bandwidth** (messages per CS entry), **Client Delay** (time from request to entering CS), **Synchronization Delay** (time between one process exiting CS and the next entering CS).

### Comparison of All 5 Classic Algorithms
| Algorithm | Messages / CS Entry | Client Delay | Sync Delay | Fault Tolerance / Key Issue |
| :--- | :---: | :---: | :---: | :--- |
| **Centralized** | **3** (`REQ`, `GRANT`, `REL`) | 2 | 2 | **SPOF** at coordinator; bottleneck at scale |
| **Token Ring** | **1 to $\infty$** (0 if idle token) | $0$ to $N-1$ | $1$ to $N-1$ | Lost/duplicate token recovery needed |
| **Lamport Mutex** | **$3(N-1)$** (`REQ`, `ACK`, `REL`) | 2 | 2 | Total order queue; any crash stalls everyone |
| **Ricart–Agrawala** | **$2(N-1)$** (`REQ`, `REPLY`) | 2 | 2 | Defers `REPLY`; merges `ACK` + `REL`; crash stalls |
| **Maekawa (Quorum)** | **$3\sqrt{N}$ to $5\sqrt{N}$** | 2 | 2 | Intersecting voting sets; **DEADLOCK-PRONE!** |

### A. Lamport's Mutual Exclusion (`3(N-1)`)
Every node maintains a **local priority queue** ordered by `(Lamport_ts, pid)`.
- To enter CS: broadcast `REQUEST(ts, i)` to all $N-1$ peers (`N-1` msgs).
- Peer queues request and sends back timestamped `REPLY/ACK` (`N-1` msgs).
- Node enters CS when: (1) its request is at the **head** of its queue, AND (2) it has received a message with timestamp $> ts$ from **all** peers.
- On exit: remove self and broadcast `RELEASE` (`N-1` msgs).
- **Total:** $(N-1) + (N-1) + (N-1) = \mathbf{3(N-1)}$.

### B. Ricart–Agrawala Algorithm (`2(N-1)`)
Eliminates the separate `RELEASE` broadcast by **deferring `REPLY` messages**!
- Node $i$ broadcasts `REQUEST(ts, i)` to all $N-1$ peers.
- When node $j$ receives `REQUEST(ts, i)`:
  - If $j$ is **NOT** in CS and **NOT** requesting (OR `i`'s `(ts, i)` < `j`'s requesting `(ts_j, j)`): send `REPLY` **immediately**.
  - Otherwise: **defer `REPLY`** and queue `i`.
- Node $i$ enters CS once it receives **all $N-1$ `REPLY`s**.
- On exit: send all deferred `REPLY`s!
- **Total:** $(N-1) + (N-1) = \mathbf{2(N-1)}$ *(33% fewer messages than Lamport!)*.

### C. Maekawa's Quorum-Based Algorithm ($O(\sqrt{N})$)
Instead of asking *all* $N-1$ nodes, node $i$ asks permission only from a small **voting set (quorum) $V_i$** of size $K \approx \sqrt{N}$.

**Four Quorum Conditions:**
1. **Non-empty intersection (Safety!):** $\forall i, j: V_i \cap V_j \ne \emptyset$ (at least one shared voter prevents two nodes from entering CS simultaneously!).
2. **Self-inclusion:** $\forall i: P_i \in V_i$ (common convention).
3. **Equal quorum size:** $\forall i: |V_i| = K$ (equal work).
4. **Equal load:** Every process belongs to exactly $M$ voting sets.

- **Constructions:**
  - **Simple Grid ($\sqrt{N} \times \sqrt{N}$):** $V_i$ = row of $P_i \cup$ column of $P_i$ → size $K = \mathbf{2\sqrt{N} - 1}$.
  - **Finite Projective Plane (Optimal):** $N = k(k-1) + 1 \implies K = k \approx \mathbf{\sqrt{N}}$!
- **Why Maekawa Can Deadlock:** Suppose $P_1$ holds vote from $V_1$ and waits on voter $X$, while $P_2$ holds vote from $X$ and waits on voter $Y$ held by $P_1$ → **circular wait**!
- **Deadlock Resolution:** Adds 3 extra message types — **`FAILED`** (you lost to a higher-priority request), **`INQUIRE`** (ask current holder if it can yield), and **`YIELD`** (temporarily return vote if you received a `FAILED`).
- **Message count:** **$3K$** (no contention: `REQUEST`, `GRANT`, `RELEASE`) up to **$5K$** (with deadlock resolution) → **$3\sqrt{N}$ to $5\sqrt{N}$**.

---

## 6. Distributed Deadlocks & Chubby Locks

- **Coffman's 4 Necessary Conditions for Deadlock:**
  1. **Mutual exclusion** (resource held exclusively).
  2. **Hold and wait** (holding one resource while waiting for another).
  3. **No preemption** (cannot forcibly take resource away).
  4. **Circular wait** (cycle in the **Wait-For Graph / WFG**).
- **Phantom Deadlocks:** In asynchronous systems, delayed messages can make a deadlock detector construct a **stale cycle** in the WFG that no longer exists!
- **Edge-Chasing (Chandy–Misra–Haas):** Detects cycles in a distributed WFG by forwarding tiny **`PROBE(initiator, sender, receiver)`** messages along wait edges; if the probe ever returns to `initiator`, a true deadlock cycle exists!
- **Chubby Locks:** Coarse-grained advisory locks protected by **sequencers** (generation tokens) and **lock delay** (covered in Week 3).

---

## 7. Worked Numerical Examples

### Numerical 1: Cristian's Algorithm
Client sends at $T_0 = 100\text{ ms}$, receives $T_{\text{server}} = 500\text{ ms}$ at $T_1 = 120\text{ ms}$, minimum one-way delay $\min = 4\text{ ms}$.
- $\text{RTT} = 120 - 100 = 20\text{ ms}$.
- $T_{\text{new}} = 500 + \frac{20}{2} = \mathbf{510\text{ ms}}$.
- $\text{Error bound} = \pm\left(\frac{20}{2} - 4\right) = \mathbf{\pm 6\text{ ms}}$.

### Numerical 2: NTP 4-Timestamp Offset & Delay
$t_1 = 100\text{ ms}$, $t_2 = 125\text{ ms}$, $t_3 = 130\text{ ms}$, $t_4 = 120\text{ ms}$.
- Delay $d = (120 - 100) - (130 - 125) = 20 - 5 = \mathbf{15\text{ ms}}$.
- Offset $o = \frac{(125 - 100) + (130 - 120)}{2} = \frac{25 + 10}{2} = \mathbf{+17.5\text{ ms}}$ (client clock is 17.5 ms *behind* server).
- Error bound = $\pm \frac{15}{2} = \mathbf{\pm 7.5\text{ ms}}$.

### Numerical 3: Maximum Clock Resync Interval
Max drift rate $\rho = 2 \times 10^{-5}$ (`20 ppm`), max allowed skew $\delta = 40\text{ ms} = 0.04\text{ s}$.
- $\Delta t = \frac{\delta}{2\rho} = \frac{0.04}{2 \times 2 \times 10^{-5}} = \frac{0.04}{4 \times 10^{-5}} = \mathbf{1{,}000\text{ s} \approx 16.7\text{ min}}$.

### Numerical 4: Mutex Message Counts for $N = 16$
- Centralized: **`3`** | Lamport: $3(16-1) = \mathbf{45}$ | Ricart–Agrawala: $2(16-1) = \mathbf{30}$ | Maekawa ($\sqrt{16}=4$): $3(4)=\mathbf{12}$ (min) to $5(4)=\mathbf{20}$ (max).

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **External vs. Internal Bound:** External bound $D \implies$ internal bound **$2D$** (NOT $D$!).
> 2. **Max Resync Interval:** Divide by **$2\rho$** (two clocks drifting in opposite directions), NOT $\rho$!
> 3. **Berkeley vs. Cristian:** **Cristian** = *external* sync (UTC server). **Berkeley** = *internal* sync (drops outliers, sends *relative offsets*).
> 4. **Lamport Clock Converse:** $a \to b \implies L(a) < L(b)$, **NOT** vice versa! Only **Vector Clocks** satisfy $a \to b \iff V(a) < V(b)$ (and require size $\ge N$ by Charron-Bost).
> 5. **Chandy–Lamport Channel Requirement:** Strictly requires **FIFO** channels; first `MARKER` on channel $c$ records $c = \emptyset$; total markers = **$|E|$**.
> 6. **Ricart–Agrawala vs. Lamport:** Ricart–Agrawala = **$2(N-1)$**; Lamport = **$3(N-1)$**.
> 7. **Maekawa Deadlock:** Reduces messages to $O(\sqrt{N})$ **at the cost of possible deadlocks**, resolved with `FAILED`, `INQUIRE`, `YIELD`.

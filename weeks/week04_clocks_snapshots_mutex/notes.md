# Week 4: Clocks, Global Snapshots & Distributed Mutual Exclusion

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Clock skew/drift, External/Internal sync, Cristian's algorithm & error bounds, NTP, Berkeley, DTP, Lamport timestamps, Vector timestamps, Global state & Chandy-Lamport snapshot, Mutual Exclusion (Central, Ring, Lamport, Ricart-Agrawala, Maekawa), Deadlocks, Chubby.

---

## 1. Physical Clocks: Skew, Drift & Synchronization

Physical quartz crystal oscillators run at slightly different frequencies due to temperature and aging.
- **Clock Skew ($\theta$):** Instantaneous difference between two clocks' readings: $|C_i(t) - C_j(t)|$.
- **Clock Drift ($\rho$):** Rate at which a clock deviates from perfect real time: $\left|\frac{dC_i}{dt} - 1\right| \le \rho$.
- **External Synchronization:** Keeps every node's clock within bound $D$ of an authoritative UTC source $S$: $|S(t) - C_i(t)| < D$.
- **Internal Synchronization:** Keeps all pairs of nodes within bound $D$ of *each other*: $|C_i(t) - C_j(t)| < D$ (even if not accurate to UTC!).
  - *Exam Relationship:* External sync with bound $D$ implies internal sync with bound **$2D$**.
- **Max Resync Interval:** For max drift rate $\rho$ and max allowed skew $\delta$, clocks must resync at least every $\Delta t = \frac{\delta}{2\rho}$ (two clocks drifting in opposite directions).
- **Backward Clock Jump Rule:** Never jump a clock *backward* directly (breaks `make`, logs, causality). Use **slewing** (slowing the clock ticks gradually).

### A. Cristian's Algorithm (External Sync, Client–Server)
Client sends request at $T_0$, server replies with its timestamp $T_{\text{server}}$, client receives reply at $T_1$.
- Round-trip time: $\text{RTT} = T_1 - T_0$.
- **Estimated new time:**
  $$T_{\text{new}} = T_{\text{server}} + \frac{\text{RTT}}{2} = T_{\text{server}} + \frac{T_1 - T_0}{2}$$
- **Error / Accuracy Bound** (given minimum one-way message delay $\text{min}$):
  $$\text{Error} \le \pm\left(\frac{\text{RTT}}{2} - \text{min}\right)$$
  *(If $\text{min}$ is not specified, error bound is $\pm\frac{\text{RTT}}{2}$.)*
- **Limitation:** Single point of failure (single time server); vulnerable to reply delay spikes.

### B. NTP (Network Time Protocol — External Sync, Hierarchical)
Uses a tree of **Strata**:
- **Stratum 0:** Atomic clocks / GPS receivers (not on network).
- **Stratum 1:** Primary servers directly attached to Stratum 0.
- **Stratum 2, 3, ...:** Secondary servers syncing from higher strata (up to Stratum 15; 16 = unsynchronized).
- **Offset & Delay Formulas** (4 timestamps: $t_1$ client send, $t_2$ server recv, $t_3$ server send, $t_4$ client recv):
  $$\text{Delay } d = (t_4 - t_1) - (t_3 - t_2), \qquad \text{Offset } o = \frac{(t_2 - t_1) + (t_3 - t_4)}{2}$$
  $$\text{Error bound} = \pm \frac{d}{2}$$

### C. Berkeley Algorithm (Internal Sync, Master–Slave)
- Coordinator polls all machines for their local time, adjusts for RTT, **ignores outliers**, computes the **fault-tolerant average**, and sends **relative offsets** (`+5ms`, `-3ms`) — NOT absolute timestamps — so network delay during broadcast matters less.
- If the master fails, a new master is elected.

### D. Datacenter Time Protocol (DTP — Hardware Physical Layer)
Uses **PHY-layer timestamping** in data center switches to achieve sub-microsecond (~tens of nanoseconds) internal synchronization with negligible software overhead (no OS kernel jitter).

---

## 2. Logical Clocks: Happens-Before, Lamport & Vector Timestamps

### Lamport's Happens-Before Relation ($\to$)
1. If $a$ and $b$ are events in the **same process** and $a$ precedes $b$: $a \to b$.
2. If $a$ is `send(m)` and $b$ is `receive(m)`: $a \to b$.
3. **Transitivity:** If $a \to b$ and $b \to c$, then $a \to c$.
- **Concurrent events ($a \parallel b$):** Neither $a \to b$ nor $b \to a$.

### Lamport Scalar Timestamps ($L$)
- Each process maintains integer $L_i$ (starts at `0`).
- Local event / send: $L_i \leftarrow L_i + 1$ (attach $L_i$ to outgoing message).
- Receive message with timestamp $t$: $L_i \leftarrow \max(L_i, t) + 1$.
- **Crucial Property:**
  $$a \to b \implies L(a) < L(b)$$
  **BUT the converse is FALSE!** $L(a) < L(b)$ does **NOT** imply $a \to b$ (cannot distinguish causality from concurrency!).

### Vector Timestamps ($V$)
Each process $P_i$ maintains a vector $V_i[0 \dots N-1]$ of length $N$ (number of processes).
- Local event / send: $V_i[i] \leftarrow V_i[i] + 1$ (attach full vector $V_i$).
- Receive message with vector $W$:
  $$\forall k \in \{0..N-1\}: V_i[k] \leftarrow \max(V_i[k], W[k]), \quad \text{then } V_i[i] \leftarrow V_i[i] + 1$$
- **Exact Causality Characterization (IFF!):**
  $$a \to b \iff V(a) < V(b)$$
  where $V(a) < V(b)$ means $\forall k: V(a)[k] \le V(b)[k]$ AND $\exists j: V(a)[j] < V(b)[j]$.
- **Concurrency test:** If $V(a) \not\le V(b)$ and $V(b) \not\le V(a)$, then **$a \parallel b$**.
- **Space / Message overhead:** $O(N)$ per message (vs $O(1)$ for Lamport).

---

## 3. Global State & Chandy–Lamport Distributed Snapshot Algorithm

A **global state** consists of local states of all processes plus the **in-transit messages** on all channels.
- **Consistent Global State (Cut):** If event $e_2$ (e.g., `receive(m)`) is included in the snapshot, then every event $e_1$ with $e_1 \to e_2$ (e.g., `send(m)`) **must also** be included in the snapshot. (No "receive without send"!)

### Chandy–Lamport Algorithm (Assumes **FIFO** Channels!)
1. **Initiator $P_i$:** Records its own local state, then immediately sends a special **`MARKER`** message on *all* outgoing channels (before sending any further app messages).
2. **When process $P_j$ receives `MARKER` on incoming channel $c$:**
   - **Case 1 (First time $P_j$ sees a `MARKER`):**
     - Record $P_j$'s local state.
     - Record channel $c$'s state as **EMPTY ($\emptyset$)**.
     - Send `MARKER` on *all* outgoing channels of $P_j$.
     - Start recording incoming messages on all *other* incoming channels $c' \ne c$.
   - **Case 2 ($P_j$ has already recorded its local state):**
     - Stop recording on channel $c$; the messages recorded on $c$ since $P_j$ saved its local state form the **final channel state of $c$**.
- **Message Complexity:** Exactly **$|E|$** marker messages (1 per directed channel; in a complete graph of $N$ nodes = $N(N-1)$).
- **Requirement:** Strictly requires **FIFO point-to-point channels**! Does **NOT** halt normal application messages.

---

## 4. Distributed Mutual Exclusion (Mutex)

Goals: **Safety** (at most 1 process in Critical Section at a time), **Liveness** (no deadlock/starvation), **Ordering** (requests granted in happens-before order).

| Algorithm | Messages / CS Entry | Sync Delay | Single Point of Failure? | Key Idea |
| :--- | :---: | :---: | :---: | :--- |
| **Centralized** | **3** (`REQ`, `GRANT`, `REL`) | 2 | **Yes** (coordinator) | Single coordinator queue |
| **Token Ring** | **1 to $\infty$** (0 if idle token) | 1 to $N-1$ | No (lost token regen) | Token circulates logical ring |
| **Lamport Mutex** | **$3(N-1)$** (`REQ`, `ACK`, `REL`) | 2 | No | Total order queue via Lamport clock |
| **Ricart–Agrawala** | **$2(N-1)$** (`REQ`, `REPLY`) | 2 | No | Defers `REPLY` instead of explicit `ACK`+`REL` |
| **Maekawa (Quorum)** | **$3\sqrt{N}$ to $5\sqrt{N}$** ($O(\sqrt{N})$) | 2 | No (**deadlock-prone!**) | Voting sets $V_i \cap V_j \ne \emptyset$ |

### Maekawa's Quorum Conditions (For $N$ nodes, each set size $K \approx \sqrt{N}$)
1. $\forall i, j: V_i \cap V_j \ne \emptyset$ (every pair of voting sets overlaps → safety!).
2. $\forall i: P_i \in V_i$ (optional in strict form, common).
3. $|V_i| = K$ (equal work).
4. Each process belongs to $M$ voting sets (equal load).
- **Deadlock Vulnerability:** Classic Maekawa can **deadlock** if two nodes acquire votes from each other's quorum simultaneously (requires `FAILED`, `INQUIRE`, `YIELD` messages to resolve → pushes worst-case messages from $3\sqrt{N}$ to $5\sqrt{N}$).

### Deadlocks & Chubby Locks
- **Coffman's 4 Necessary Conditions:** Mutual exclusion, Hold-and-wait, No preemption, Circular wait.
- **Google Chubby:** Coarse-grained advisory locks using **sequencers** (opaque token passed with requests to prevent stale lock-holders from corrupting data after GC pauses / network delays).

---

## 5. Worked Numerical Examples

1. **Cristian's Algorithm:** Client sends at $T_0 = 100\text{ ms}$, receives $T_{\text{server}} = 500\text{ ms}$ at $T_1 = 120\text{ ms}$. Minimum one-way delay $\text{min} = 4\text{ ms}$.
   - $\text{RTT} = 120 - 100 = 20\text{ ms}$.
   - $T_{\text{new}} = 500 + \frac{20}{2} = \mathbf{510\text{ ms}}$.
   - Accuracy bound = $\pm\left(\frac{20}{2} - 4\right) = \mathbf{\pm 6\text{ ms}}$.
2. **Mutex Messages for $N = 10$ nodes (per CS entry):**
   - Centralized: `3`
   - Lamport: `3(10 - 1) = 27`
   - Ricart–Agrawala: `2(10 - 1) = 18`
   - Maekawa (no deadlock): $3\sqrt{10} \approx 10$ (with deadlock handling: $5\sqrt{10} \approx 16$).

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Lamport Clock Converse:** $a \to b \implies L(a) < L(b)$, **NOT** vice versa. Only **Vector Clocks** satisfy $a \to b \iff V(a) < V(b)$.
> 2. **Berkeley vs. Cristian:** **Cristian** is *external* sync (uses UTC time server). **Berkeley** is *internal* sync (averages all clocks, sends *relative offsets*).
> 3. **Chandy–Lamport Channel Assumption:** **Strictly requires FIFO channels** and saves a **consistent cut** without halting the application.
> 4. **Ricart–Agrawala vs. Lamport Mutex:** Ricart–Agrawala = **$2(N-1)$**; Lamport = **$3(N-1)$** (Lamport sends separate `ACK` and `RELEASE`).
> 5. **Maekawa Deadlock:** Maekawa reduces messages to $O(\sqrt{N})$ **at the cost of possible deadlocks**, resolved with `INQUIRE`/`YIELD`/`FAILED`.

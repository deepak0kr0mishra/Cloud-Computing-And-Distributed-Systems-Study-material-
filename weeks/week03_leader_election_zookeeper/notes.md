# Week 3: Leader Election & Apache ZooKeeper

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Ring Leader Election (LCR, Hirschberg–Sinclair), Classic Ring LE, Bully Algorithm, Google Chubby, Apache ZooKeeper (coordination problems, design goals, data model & znodes, architecture & ZAB, sessions, states, operations, watches, guarantees, ACLs, Katta, Yahoo! Message Broker).

---

## 1. The Leader Election Problem

Many distributed algorithms need a **single coordinator (leader)** to serialize metadata updates, allocate shards, detect failures, or act as a lock server.

### Formal Requirements
- **Safety:** At most **one** non-faulty process ever declares itself leader in any execution.
- **Liveness:** Eventually, **some** non-faulty process is elected leader (assuming reliable message delivery and bounded/eventual synchrony).
- **Symmetry Breaking Requirement (Angluin's Theorem, 1980):** In an **anonymous ring** (where all nodes are identical and have *no* unique IDs), **no deterministic algorithm** can elect a leader! Every node must have a **unique identifier (UID)** (or use randomization).

---

## 2. LCR Algorithm (Le Lann, Chang, Roberts — Unidirectional Ring)

**Model:** Synchronous (or asynchronous) **unidirectional ring** of $n$ nodes with unique IDs. Nodes know their own UID and send messages only **clockwise**. Nodes do *not* need to know $n$.

### Algorithm Pseudocode (Executed by Every Node $u$)
```text
Initial state: send := u.uid, status := UNKNOWN

In each round:
  if send != NONE:
      send(send) to clockwise neighbor
  receive v from counter-clockwise neighbor:
      if v > u.uid:
          send := v               // Forward larger UID clockwise
      else if v < u.uid:
          send := NONE            // Discard (swallow) smaller UID
      else if v == u.uid:
          status := LEADER        // Own UID returned! I am the maximum!
          (Optional: circulate ELECTED(u.uid) around ring to notify others)
```

### Worked Trace (Worst-Case Descending Ring `[40 -> 30 -> 20 -> 10 -> 40]`)
| Round | Messages Sent (CW) | Notes |
| :---: | :--- | :--- |
| **1** | `40→30`, `30→20`, `20→10`, `10→40` | `10` is swallowed by `40` (**4 msgs**) |
| **2** | `40→20` (from `30`), `30→10` (from `20`), `20→40` (from `10`) | `20` is swallowed by `40` (**3 msgs**) |
| **3** | `40→10` (from `20`), `30→40` (from `10`) | `30` is swallowed by `40` (**2 msgs**) |
| **4** | `40→40` (from `10`) | **`40` receives its own UID → LEADER!** (**1 msg**) |
- **Total election messages:** $4 + 3 + 2 + 1 = \mathbf{10 = \frac{n(n+1)}{2}}$.

### Complexity Analysis
- **Time complexity:** **$n$ rounds** = **$O(n)$** (max UID must traverse every single edge once).
- **Worst-case messages:**
  $$\sum_{k=1}^{n} k = \frac{n(n+1)}{2} = \mathbf{\Theta(n^2)}$$
  *(Occurs when UIDs are ordered **decreasingly** along the clockwise direction, so each UID travels past every smaller UID before hitting the max.)*
- **Best-case messages:** **$2n - 1$** (when UIDs are ordered **increasingly** along the clockwise direction? Actually every non-max node's UID is swallowed in **1 hop** by its clockwise neighbor, except the max travels $n$ hops → total = **$n + (n - 1) = 2n - 1 = O(n)$**!).
- **Average-case messages (random UID order):** **$O(n \log n)$** (specifically $\approx n H_n \approx n \ln n$).
- **Termination notification:** Circulating `ELECTED(leader)` costs an additional **$n$ messages** and **$n$ rounds**.

---

## 3. Hirschberg–Sinclair (HS) Algorithm (Bidirectional Ring)

**Goal:** Reduce worst-case message complexity from **$O(n^2)$** down to **$O(n \log n)$** while keeping **$O(n)$** time!  
**Model:** **Bidirectional ring** (nodes can send both clockwise `CW` and counter-clockwise `CCW`). Nodes do *not* need to know $n$.

### Key Idea: Exponentially Doubling Phases ($\ell = 0, 1, 2, \dots$)
In phase $\ell$, each surviving candidate tests whether it is the **maximum UID within distance $2^\ell$ on BOTH sides**:
1. Send **`OUT(u.uid, hop_limit = 2^ℓ)`** in **both** `CW` and `CCW` directions.
2. When any node $w$ receives `OUT(v, h)` from one direction:
   - If $v < w.\text{uid}$: **discard** (swallow).
   - If $v == w.\text{uid}$: **probe circled the entire ring → $w$ is LEADER!**
   - If $v > w.\text{uid}$ and $h > 1$: forward `OUT(v, h - 1)` onward.
   - If $v > w.\text{uid}$ and $h == 1$: **turn around!** Send **`IN(v)`** back in the opposite direction.
3. When any node receives `IN(v)`: simply forward it back toward the originator (unconditionally).
4. **Survival Rule:** Candidate $u$ advances to phase $\ell + 1$ **iff it receives BOTH `IN(u.uid)` replies** (one from `CW` and one from `CCW`).

### Proof Sketch: Why Worst-Case Is $O(n \log n)$
- **Key invariant:** If two nodes $u$ and $v$ both survive phase $\ell - 1$, no larger node lies within distance $2^{\ell-1}$ of either. Therefore, $u$ and $v$ must be separated by **at least $2^{\ell-1} + 1$ hops**!
- **Survivors in phase $\ell$ ($\ell \ge 1$):** At most $\left\lfloor \frac{n}{2^{\ell-1} + 1} \right\rfloor$ nodes enter phase $\ell$.
- **Messages per survivor in phase $\ell$:** At most $2 \text{ directions} \times (2^\ell \text{ OUT} + 2^\ell \text{ IN}) = 4 \cdot 2^\ell$ messages.
- **Total messages in phase $\ell$ ($\ell \ge 1$):**
  $$\le \frac{n}{2^{\ell-1} + 1} \cdot 4 \cdot 2^\ell < \mathbf{8n}$$
- **Phase $\ell = 0$:** All $n$ nodes send at most $4$ messages each = **$4n$**.
- **Number of phases:** Distance doubles each phase until $2^\ell \ge n$, so at most **$1 + \lceil \log_2 n \rceil$** phases!
- **Total worst-case messages:** $\le 4n + 8n \lceil \log_2 n \rceil = \mathbf{O(n \log n)}$.
- **Worst-case time:** $\sum_{\ell=0}^{\lceil \log_2 n \rceil} 2 \cdot 2^\ell = \mathbf{O(n)}$ rounds.

---

## 4. Classic Failure-Tolerant Ring Election Algorithm

Used when an existing coordinator crashes and a node detects timeout:
1. Initiator $P_i$ sends `ELECTION([P_i])` around the logical ring (skipping dead nodes if no ACK).
2. Each live node appends its own ID to the list and forwards clockwise.
3. When the message returns to $P_i$, it picks **`leader = max(list)`** and circulates `COORDINATOR(leader)` around the ring.
- **Single initiator:** $n$ (`ELECTION`) + $n$ (`COORDINATOR`) = **$2n$ messages**, $2n$ time steps.
- **All $n$ nodes initiate concurrently:** **$O(n^2)$ messages** (unless suppressed when seeing a higher-ID message).

---

## 5. Bully Algorithm (Garcia-Molina, 1982)

**Model:** **Synchronous** fully connected network where **every node knows all other node IDs**. Highest live ID always becomes leader ("bullies" smaller IDs out!).

### Three Message Types & Exact Protocol
1. **`ELECTION`:** Node $P$ notices coordinator crash → sends `ELECTION` to **all nodes with ID $> P$**.
2. **`OK` (Answer):** Any live higher-ID node $Q$ replies `OK` to $P$ (telling $P$ to step down) and starts its own election if not already running.
3. **`COORDINATOR`:** If $P$ receives **NO `OK`** within timeout $T$, $P$ declares itself leader and broadcasts `COORDINATOR(P)` to all lower-ID nodes.

### Exact Message Complexity (Derivation!)
Suppose nodes are IDs `1, 2, ..., n`, old leader `n` crashed, live nodes are `1 .. n-1`:
- **Best Case — node `n - 2` detects failure** (Wait: if live max is `n-1`, 2nd-highest live node is `n-2`):
  - `n-2` sends `1` `ELECTION` → `n-1`; `n-1` replies `1` `OK` and sends `n-2` `COORDINATOR` messages (Wait: `n-1` might also check `n` and time out = 1 msg) → total = **$O(n)$ messages**! *(If `n-1` itself detects failure, it immediately sends `n-2` `COORDINATOR` msgs = **$O(n)$**.)*
- **Worst Case — lowest node `1` detects failure:**
  - `1` sends `ELECTION` to `2..n-1` (`n-2` msgs), gets `n-2` `OK`s; `2` sends to `3..n-1`, gets `OK`s; ...; `n-1` broadcasts `n-2` `COORDINATOR`s.
  - Total = $2 \sum_{k=1}^{n-2} k + (n-2) = (n-2)(n-1) + (n-2) = \mathbf{(n-2)n = \Theta(n^2)}$!
- **Synchrony Hazard:** If a live higher-ID node is merely **slow** (network delay > timeout $T$), Bully suffers **split-brain** (two nodes claim to be `COORDINATOR` simultaneously!).

### Master Leader Election Comparison
| Algorithm | Topology | Best-Case Msgs | Worst-Case Msgs | Time | Knows $n$? |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **LCR** | Unidirectional ring | $2n - 1$ ($O(n)$) | **$O(n^2)$** ($\frac{n(n+1)}{2}$) | $O(n)$ | No |
| **HS** | Bidirectional ring | $O(n)$ | **$O(n \log n)$** | $O(n)$ | No |
| **Classic Ring LE** | Logical ring | $2n$ | $O(n^2)$ | $2n$ | No |
| **Bully** | Complete graph | **$O(n)$** | **$O(n^2)$** | $O(1)$–$O(n)$ | Yes (all IDs) |

---

## 6. Why Coordination Services Exist & Google Chubby

Distributed applications fail in three classic ways without a dedicated coordination service:
1. **Race Conditions:** Two nodes simultaneously read a config or claim the same task/lock.
2. **Deadlocks:** Cyclic wait dependencies across nodes holding partial locks.
3. **Split-Brain / Partial Failures:** Network partition convinces two nodes they are both the active master.

### Google Chubby (Burrows, OSDI 2006)
- **Abstraction:** **Coarse-grained distributed lock service** (locks held for hours/days, *not* microseconds!) exposing a small hierarchical filesystem of lock files.
- **Consensus engine:** **Multi-Paxos** across a **Chubby cell** (typically **5 replicas** → tolerates $f = 2$ crashes).
- **Master Leases:** Replicas elect a master with a time-limited lease; clients keep sessions alive via **KeepAlive RPCs**.
- **Sequencers (Critical Concept!):** To prevent a paused client (e.g., long GC stall) from corrupting data *after* its lock lease expired, the lock server issues an opaque **sequencer** token (`lock_name`, `mode`, `generation_number`). Storage servers (GFS/Bigtable) reject writes carrying an outdated generation number!
- **Client Caching & Lock Delay:** Clients cache file contents aggressively; on ungraceful lock release, Chubby waits a **lock delay** (e.g., 1 min) before granting the lock to another client.

| Feature | Google Chubby | Apache ZooKeeper |
| :--- | :--- | :--- |
| **Primary model** | Coarse-grained **advisory lock service** | Hierarchical **coordination kernel** (recipes build locks/barriers) |
| **Consensus protocol** | **Multi-Paxos** | **ZAB (ZooKeeper Atomic Broadcast)** |
| **Open source?** | Proprietary (Google internal) | Apache Open Source (HBase, Hadoop HA, Kafka legacy, Solr) |
| **Notification mechanism** | Events on lock/file updates | **One-time watches** on znodes |

---

## 7. Apache ZooKeeper — Complete Internals

### Design Goals (4 Core Pillars)
1. **Simple:** Shared hierarchical namespace resembling a UNIX filesystem (`/app/workers/w-001`).
2. **Replicated:** Deployed as an **ensemble** of $N = 2f + 1$ voting servers (odd count: 3, 5, 7) to tolerate $f$ crashes.
3. **Ordered:** Every state update receives a globally unique, monotonically increasing 64-bit transaction ID **`zxid`**:
   - **Upper 32 bits = `epoch`** (incremented on every new leader election!).
   - **Lower 32 bits = `counter`** (incremented on every write within that epoch; resets to `0` on new leader).
4. **Fast:** Optimized for **read-dominated** workloads (typically 10:1 reads:writes). Reads execute **locally from RAM** on any server; only writes require quorum agreement via the Leader.

### Architecture: Leader, Followers, Observers & ZAB
```text
             Clients (Read from ANY node; Write forwarded to Leader)
          /            |                  |                 \
   +----------+   +----------+      +----------+       +----------+
   | Follower |   | Follower |      |  Leader  |       | Observer |
   | (Votes)  |   | (Votes)  |      | (Writes) |       |(Read-only|
   +----+-----+   +----+-----+      +----+-----+       | NO vote!)|
        \              |                 /             +----------+
         +------- ZAB 2PC (2f+1 Quorum) +
```

- **Leader:** Single active server that sequences **all write transactions** via **ZAB** (two-phase broadcast: `PROPOSAL` → quorum `ACK` → `COMMIT`).
- **Followers:** Serve reads locally from RAM, forward writes to Leader, **vote** in ZAB write quorums and Fast Leader Election (votes prioritize highest `(zxid, myid)`).
- **Observers:** Receive committed state updates and serve **reads only**. They **do NOT vote** in quorums — lets ZooKeeper scale read throughput and cross-DC deployments *without* slowing down write latency!

### Data Model: Znodes & Metadata (`stat`)
Every node in the tree is a **znode** (both directory AND file — can store data AND have children, except ephemeral!).
- **Data size limit:** Default max **1 MB** — strictly for **coordination metadata**, *never* bulk payloads!
- **Key `stat` metadata fields:**
  - `cZxid`: zxid that created the znode.
  - `mZxid`: zxid of last data modification.
  - `pZxid`: zxid of last child creation/deletion.
  - `version`: increments on every `setData` (enables **optimistic locking / CAS**!).
  - `cversion`: child list version.
  - `aversion`: ACL version.
  - `ephemeralOwner`: session ID of owner (`0` if persistent).

### Four Znode Types
| Znode Type | Survives Session End? | Auto-Numbered (10-digit)? | Can Have Children? | Primary Use Case |
| :--- | :---: | :---: | :---: | :--- |
| **Persistent** | **Yes** | No | Yes | Configuration, service roots |
| **Persistent Sequential** | **Yes** | **Yes** | Yes | Durable ordered queues/logs |
| **Ephemeral** | **No** (auto-deleted) | No | **NO!** | Node liveness, group membership, leader election |
| **Ephemeral Sequential** | **No** (auto-deleted) | **Yes** | **NO!** | **Fair distributed locks (eliminates herd effect!)** |

### Client Sessions & State Transitions
- Clients connect to *any* server in the ensemble and maintain a session via periodic **heartbeats**.
- **Session States:** `CONNECTING` → `CONNECTED` → `CLOSED` (or `AUTH_FAILED` / `EXPIRED`).
- If a client disconnects briefly, it can reconnect to *another* server before `sessionTimeout` (typically `2×` to `20× tickTime`) and keep its ephemeral znodes! If the timeout expires, the Leader deletes all ephemeral znodes owned by that session.

### Core Operations & Conditional Updates
`create(path, data, flags)` | `delete(path, version)` | `exists(path, watch)` | `getData(path, watch)` | `setData(path, data, version)` | `getChildren(path, watch)` | `sync(path)`.
- Passing an explicit `version` to `setData`/`delete` acts as a **Compare-and-Swap (CAS)**; if the version changed concurrently, ZooKeeper rejects with `BadVersionException` (prevents lost updates!).
- Both **synchronous** and **asynchronous** client APIs are supported.

### Watches (One-Time Triggers!)
- Clients register a **watch** via `exists`, `getData`, or `getChildren`.
- Triggered **exactly once** when the event occurs (`NodeCreated`, `NodeDeleted`, `NodeDataChanged`, `NodeChildrenChanged`).
- Client **must re-register** after receiving a notification to keep monitoring.
- **Ordering guarantee:** A client is **guaranteed** to see the watch event *before* seeing the new data state resulting from that change.

### ZooKeeper's 5 Consistency Guarantees
1. **Sequential Consistency:** Updates from a client are applied in the exact order sent.
2. **Atomicity:** Updates either completely succeed or completely fail (no partial results).
3. **Single System Image:** A client sees the *same* view of the service regardless of which server it connects to (won't go backward in `zxid`!).
4. **Reliability:** Once an update is applied, it persists until a client overwrites it.
5. **Timeliness:** Clients' views are guaranteed to be up-to-date within a bounded time (or immediately if preceded by **`sync()`**).

### Access Control Lists (ACLs)
- Format: **`scheme:id:permissions`** (attached **per znode — NOT inherited** by child znodes!).
- **Schemes:**
  - `world` (single ID: `anyone`)
  - `auth` (any authenticated user in current session)
  - `digest` (`username:BASE64(SHA1(username:password))`)
  - `ip` (IP address or CIDR prefix)
  - `super` (administrative override)
- **Five Permission Bits (`CRDWA`):** **`C`**`REATE` (create child), **`R`**`EAD` (getData/getChildren), **`D`**`ELETE` (delete child), **`W`**`RITE` (setData), **`A`**`DMIN` (setACL). *(Note: there is **no** `EXECUTE` bit!)*

### Classic ZooKeeper Recipe: Distributed Lock Without Herd Effect
If 1,000 clients all watch a single `/lock` znode, deleting `/lock` wakes up **all 1,000** simultaneously (**herd effect**!). Solution using **Ephemeral Sequential** znodes:
1. Each client calls `create("/lock/req-", EPHEMERAL_SEQUENTIAL)` → gets `req-0000000007`.
2. Call `getChildren("/lock")`. If my suffix is the **smallest**, I hold the lock!
3. Otherwise, register a watch **only on the immediately preceding znode** (e.g., `req-0000000006`).
4. When `req-0000000006` deletes/crashes, **only 1 client wakes up** — zero herd effect!

### Classic NPTEL Case Studies
- **Katta (Distributed Lucene Search):** Uses ZooKeeper for:
  - `/master`: active master election (ephemeral znode).
  - `/nodes`: live worker tracking (each node creates an ephemeral znode).
  - `/indices` & `/shards`: shard-to-node assignment metadata and failover reassignment.
- **Yahoo! Message Broker (YMB):** Distributed pub-sub messaging system using ZooKeeper for:
  - Topic metadata & **sharding** across brokers.
  - **Primary/backup failover** & master election.
  - Live broker health monitoring via ephemeral znodes + watches.

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Anonymous Ring:** Deterministic leader election is **impossible** without unique IDs (Angluin's theorem).
> 2. **LCR vs. HS Worst-Case:** LCR = **$O(n^2)$** (unidirectional, $\frac{n(n+1)}{2}$); HS = **$O(n \log n)$** (bidirectional, phase distance $2^\ell$).
> 3. **Bully Best vs. Worst Case:** Best = **$O(n)$** (2nd-highest or highest live node starts); Worst = **$O(n^2)$** (lowest live node starts).
> 4. **Chubby vs. ZooKeeper:** **Chubby** = Multi-Paxos + coarse-grained locks + **sequencers**. **ZooKeeper** = **ZAB** + hierarchical znode coordination.
> 5. **Ephemeral Znodes:** Auto-deleted on session expiry and **cannot have children**.
> 6. **ZooKeeper Watches:** Strictly **one-time triggers** (not persistent subscriptions).
> 7. **ZooKeeper Observers:** Serve reads only; **do NOT vote** in quorums.
> 8. **ZooKeeper ACLs:** Format `scheme:id:CRDWA` (no `EXECUTE`), and ACLs are **NOT recursive/inherited**.
> 9. **Herd Effect Fix:** Watch **only your immediate predecessor** using **Ephemeral Sequential** znodes.

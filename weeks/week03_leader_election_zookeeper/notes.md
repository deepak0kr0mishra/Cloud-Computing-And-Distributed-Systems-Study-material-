# Week 3: Leader Election & Apache ZooKeeper

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Ring Leader Election (LCR, Hirschberg-Sinclair), Bully Algorithm, Google Chubby, Apache ZooKeeper (design goals, data model/znodes, architecture, sessions, states, operations, ACLs, Katta, Yahoo! Message Broker).

---

## 1. Leader Election Problem

In distributed systems, nodes often need a **unique coordinator (leader)** to serialize updates, assign tasks, or break symmetry.
- **Safety:** At most **one** non-faulty node ever declares itself leader.
- **Liveness:** Every execution eventually elects a leader (assuming reliable channels and no perpetual failures).
- **Assumptions for classical ring LE:** Unidirectional or bidirectional ring, $n$ nodes with **unique IDs (UIDs)**; nodes do not know $n$ in advance (unless specified).

---

## 2. Ring Leader Election: LCR vs. Hirschberg-Sinclair (HS)

### A. LCR Algorithm (Le Lann, Chang, Roberts — Unidirectional Ring)
Every node starts by sending its own UID clockwise to its neighbor:
1. When node $u$ receives UID $v$ from its counter-clockwise neighbor:
   - If $v > \text{uid}(u)$: **forward** $v$ clockwise.
   - If $v < \text{uid}(u)$: **discard** $v$.
   - If $v = \text{uid}(u)$: **$u$ is the leader!** (Its UID traveled the entire ring without meeting a larger UID.)
2. **Complexity:**
   - **Time complexity:** $O(n)$ rounds (specifically $n$ rounds for the max UID to circle back).
   - **Worst-case message complexity:** **$O(n^2)$** — specifically $\frac{n(n+1)}{2} = \Theta(n^2)$ when UIDs are ordered monotonically around the ring (max UID travels $n$, second-max travels $n-1$, ..., min travels $1$).
   - **Best-case / Average-case messages:** Best = $2n - 1$ (Wait: $n$ messages for max + $n-1$ or strictly $n + (n-1)+\dots$ depending on direction; standard exam bound is **$O(n)$ best, $O(n \log n)$ average, $O(n^2)$ worst**).
   - **Termination:** Needs an extra announcement round ($n$ more messages) so non-leaders learn the winner.

### B. Hirschberg-Sinclair (HS) Algorithm (Bidirectional Ring)
Reduces worst-case messages from $O(n^2)$ to **$O(n \log n)$** using **exponentially doubling phases**.
- In phase $\ell = 0, 1, 2, \dots$:
  - Each active node sends an `OUT` probe with its UID **both clockwise and counter-clockwise** up to distance **$2^\ell$**.
  - A node forwards an `OUT` probe only if the incoming UID is **strictly greater** than its own UID (otherwise drops it).
  - If the probe reaches hop limit $2^\ell$, the last node sends an `IN` reply back to the sender.
  - A node advances to phase $\ell + 1$ **only if it receives BOTH `IN` replies** (meaning it is the maximum within its $2^\ell$-neighborhood on both sides!).
  - If a node ever receives its **own `OUT` message**, it has traversed the entire ring → **declares itself leader**.

**Why $O(n \log n)$ Messages?**
- In phase $\ell$, any two winners from phase $\ell - 1$ must be at least $2^{\ell-1} + 1$ hops apart!
- Therefore, at most $\frac{n}{2^{\ell-1} + 1}$ nodes survive to phase $\ell$.
- Each survivor sends at most $4 \cdot 2^\ell$ messages (`OUT` + `IN` in both directions).
- Total messages per phase $\le 8n$ (Wait: exact constant $\approx 8n$ per phase; number of phases $\le 1 + \lceil \log_2 n \rceil$).
- **Exact Complexity:**
  - **Worst-case messages:** **$O(n \log n)$** (specifically $\le 8n(1 + \lceil \log_2 n \rceil)$).
  - **Worst-case time:** **$O(n)$** rounds.

### C. Ring Election Algorithm (Failure-Tolerant Classic Ring)
When a node $P_i$ detects the leader has crashed:
1. Sends `ELECTION(list=[P_i])` around the logical ring, skipping dead nodes.
2. Each live node appends its ID and forwards.
3. When the message returns to $P_i$, it picks `max(list)` as the new coordinator and circulates `COORDINATOR(leader)`.
- **Messages (no concurrent initiators):** $2n$ messages ($n$ for `ELECTION` + $n$ for `COORDINATOR`).
- **Worst-case (all $n$ nodes initiate concurrently):** $O(n^2)$ messages.

---

## 3. Bully Algorithm (Garcia-Molina, 1982)

Assumes **synchronous** system where every node knows the IDs of all other nodes; the **highest-ID live node** wins.
1. Node $P$ notices coordinator failure → sends `ELECTION` to **all nodes with ID $> P$**.
2. If **no `OK` (Answer)** arrives before timeout $T$: $P$ declares itself leader and broadcasts `COORDINATOR` to all nodes with ID $< P$.
3. If some higher-ID node $Q$ replies `OK`: $P$ waits for `COORDINATOR`. Meanwhile, $Q$ starts its own election.

| Algorithm | Topology | Best-Case Msgs | Worst-Case Msgs | Time Complexity |
| :--- | :--- | :---: | :---: | :---: |
| **LCR** | Unidirectional ring | $O(n)$ | **$O(n^2)$** | $O(n)$ |
| **HS** | Bidirectional ring | $O(n)$ | **$O(n \log n)$** | $O(n)$ |
| **Classic Ring LE** | Logical ring | $2n$ | $O(n^2)$ | $2n$ |
| **Bully** | Fully connected | **$O(n)$** ($n-2$ or $n-1$ when 2nd-highest detects failure) | **$O(n^2)$** (lowest node starts) | $O(1)$–$O(n)$ rounds ($O(n^2)$ worst msgs) |

---

## 4. Google Chubby & Apache ZooKeeper

### Why Coordination Services Exist
Distributed applications suffer from:
- **Race conditions:** Two processes concurrently creating/updating the same lock or config.
- **Deadlocks:** Cyclic waits for distributed resources.
- **Partial failures / Split-brain:** Network partitions cause two nodes to believe they are both master.

### Google Chubby vs. Apache ZooKeeper
| Feature | Google Chubby | Apache ZooKeeper |
| :--- | :--- | :--- |
| Primary abstraction | **Coarse-grained Distributed Lock Service** | **Hierarchical Key-Value Coordination Service** (recipes build locks/barriers) |
| Consensus protocol | **Multi-Paxos** | **ZAB (ZooKeeper Atomic Broadcast)** |
| Use case | GFS/Bigtable master election, config | HBase, Kafka (legacy), Hadoop HA, Solr |
| API style | File-system lock files + advisory locks | Filesystem-like tree of **znodes** + **watches** |

### Apache ZooKeeper Architecture & Design Goals
**Design Goals:**
1. **Simple:** Exposes a shared hierarchical namespace like a filesystem.
2. **Replicated:** Runs on an **ensemble** of $2f+1$ servers (odd number recommended: 3, 5, 7) to tolerate $f$ crashes.
3. **Ordered:** Every update receives a monotonically increasing transaction ID (**`zxid`** = 64-bit: upper 32 bits = **epoch**, lower 32 bits = **counter**).
4. **Fast:** Read-dominated workloads (reads served locally by any follower in memory; writes go through the leader via ZAB).

```text
           Clients (Read locally / Write via Leader)
        /          |               |             \
   +--------+  +--------+     +--------+     +--------+
   |Follower|  |Follower|     | Leader |     |Observer| (scales reads,
   +--------+  +--------+     +--------+     +--------+  does NOT vote!)
        \          |               |
         +---- ZAB (2f+1 Quorum) --+
```

- **Leader:** Processes all **write** requests via two-phase commit atomic broadcast (ZAB).
- **Followers:** Serve **read** requests locally, forward writes to Leader, **vote** in leader election and write quorums.
- **Observers:** Serve **read** requests only; **do NOT vote** in quorums (improves read throughput without hurting write latency!).

### ZooKeeper Data Model: Znodes & Types
Every node in the hierarchy (e.g., `/app/workers/node-0000000001`) is a **znode** (stores small metadata, default max **1 MB** — NOT for bulk data!).
| Znode Type | Persistence | Auto-Numbered? | Common Use Case |
| :--- | :--- | :---: | :--- |
| **Persistent** | Survives client disconnect | No | Config data, root paths |
| **Persistent Sequential** | Survives disconnect | Yes (10-digit suffix) | Ordered logs / durable queues |
| **Ephemeral** | **Auto-deleted when client session ends** | No | Membership, master election |
| **Ephemeral Sequential** | Auto-deleted on session end | Yes (10-digit suffix) | **Distributed locks** (avoids herd effect!) |

> **Key Rule:** An **ephemeral** znode **cannot have children**.

### Sessions, States, Operations & Watches
- **Client Session States:** `CONNECTING` → `CONNECTED` → `CLOSED` (or `AUTH_FAILED` / expired). Heartbeats keep the session alive; if timeout expires, ephemeral znodes are deleted.
- **Core Operations:** `create`, `delete`, `exists`, `getData`, `setData`, `getChildren`, `sync`.
- **Watches:** **One-time triggers** registered by a client on a znode (`exists`, `getData`, `getChildren`). Fired **once** on change — client must **re-register** to receive future notifications.
- **Guarantees:** Sequential consistency, Atomicity, Single system image, Reliability, Timeliness (via `sync` before read if latest state is required).

### ACLs (Access Control Lists)
Format: `scheme:id:permissions` (not recursive — each znode has its own ACL).
- **Schemes:** `world` (`anyone`), `auth` (authenticated user), `digest` (`user:SHA1(password)`), `ip` (IP/CIDR), `super`.
- **Permissions (`CRDWA`):** `CREATE`, `READ`, `DELETE`, `WRITE`, `ADMIN`.

### Classic ZooKeeper Case Studies (NPTEL Syllabus)
- **Katta (Distributed Lucene Search):** Uses ZooKeeper for **master election**, **node liveness tracking** (ephemeral znodes), and **shard assignment/metadata**.
- **Yahoo! Message Broker (YMB):** Uses ZooKeeper for **publish-subscribe topic metadata**, **load balancing / sharding**, **failover**, and **master election** across broker nodes.

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **LCR vs. HS Worst-Case:** LCR = **$O(n^2)$**; Hirschberg-Sinclair (HS) = **$O(n \log n)$** (uses a *bidirectional* ring with distance $2^\ell$).
> 2. **Bully Best vs. Worst Case:** Best = **$O(n)$** (second-highest ID starts); Worst = **$O(n^2)$** (lowest ID starts).
> 3. **ZooKeeper Ephemeral Znodes:** Automatically deleted when the session expires, and **cannot have children**.
> 4. **ZooKeeper Watches:** Are strictly **one-time triggers** (not persistent subscriptions).
> 5. **ZooKeeper Observers:** Do **NOT** participate in voting/quorums; they scale reads without slowing writes.
> 6. **ZooKeeper Write Path:** All writes go through the **Leader** via ZAB; reads can be served by **any** server (possibly stale unless preceded by `sync`).

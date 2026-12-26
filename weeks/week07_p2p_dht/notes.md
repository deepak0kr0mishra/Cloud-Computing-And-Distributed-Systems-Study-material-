# Week 7: Peer-to-Peer (P2P) Systems & Distributed Hash Tables (DHTs)

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Napster, Gnutella, FastTrack, BitTorrent, DHT abstraction, Chord, Pastry, Kelips.

---

## 1. Evolution of Unstructured P2P Systems

| System | Architecture | Lookup Mechanism | Lookup Cost | Major Limitation / Weakness |
| :--- | :--- | :--- | :---: | :--- |
| **Napster** (1999) | **Centralized index**, P2P file transfer | Query central directory server | **$O(1)$** | Single point of failure, legal shutdown, index bottleneck |
| **Gnutella** (2000) | **Pure decentralized (flat)** | **TTL-limited flooding** (`Query`/`QueryHit`, `Ping`/`Pong`) | **$O(N)$** msgs | Massive flooding traffic; may miss rare items beyond TTL |
| **FastTrack / KaZaA** (2001) | **Hybrid hierarchical** | Ordinary peers query **Supernodes** (high BW/uptime) | Reduced flooding | Supernode overload/churn |
| **BitTorrent** (2001) | Swarm + Tracker (or DHT) | Split file into **pieces**; download from multiple peers simultaneously | Near $O(1)$ via tracker | Requires initial seeder |

### BitTorrent Key Mechanisms (Exam Favorites!)
- **Pieces & Sub-pieces:** Large files split into fixed-size pieces (verified by SHA-1 hashes in `.torrent`).
- **Rarest-First Policy:** Peers request the **rarest piece** in the swarm first → prevents rare pieces from disappearing when a seeder leaves, maximizing swarm health!
- **Tit-for-Tat (Choking / Unchoking):** Incentive mechanism to prevent **free-riding**. Each peer **unchokes** the top **$k$ (typically 4)** peers that upload fastest to it, plus **1 Optimistic Unchoke** every 30 seconds (discovers better peers and helps newcomers bootstrap!).

---

## 2. Structured P2P: Distributed Hash Tables (DHTs)

A **DHT** maps keys cleanly onto nodes using consistent hashing so **every lookup is guaranteed to succeed** (if the key exists) in bounded hops — no flooding and no central directory!

- Core API: `put(key, value)` and `get(key) -> value` (or `lookup(key) -> node_IP`).

---

## 3. Chord (MIT, SIGCOMM 2001)

Places both **nodes** and **keys** onto an **$m$-bit identifier circle** modulo $2^m$ (using SHA-1, $m = 160$).
- **Ownership Rule:** Key $k$ is stored at **`successor(k)`** — the first node clockwise with ID $\ge k$ (mod $2^m$).

### Finger Table (Logarithmic Routing!)
Each node $n$ maintains a **finger table** of size **$m$**. The $i$-th entry ($i = 1, 2, \dots, m$, or 0-indexed $i = 0 \dots m-1$) stores:

$$\text{finger}[i].\text{start} = \left(n + 2^{i-1}\right) \bmod 2^m$$
$$\text{finger}[i].\text{node} = \text{successor}\left((n + 2^{i-1}) \bmod 2^m\right)$$

- **Routing Rule (`find_successor(k)`):**
  - If $k \in (n, \text{successor}(n)]$: return $\text{successor}(n)$!
  - Else: forward the query to the **closest preceding finger** $f \in (n, k)$ in $n$'s finger table.
- **Why $O(\log N)$ Hops?** Each hop **cuts the remaining distance around the ring at least in half**!
- **Churn / Stabilization:** Periodic `stabilize()`, `notify()`, and `fix_fingers()` handle node joins and departures.
  - Fault tolerance: Each node keeps a **successor list** of length $r = O(\log N)$ to survive simultaneous failures.

### Worked Numerical: Chord Finger Table
Suppose **$m = 3$** (ring size $2^3 = 8$, IDs `0..7`). Active nodes: **`{1, 3, 6}`**.  
Build the finger table for **Node `n = 1`**:
- $i = 1$: start = $(1 + 2^0) \bmod 8 = 2 \implies \text{successor}(2) = \mathbf{3}$
- $i = 2$: start = $(1 + 2^1) \bmod 8 = 3 \implies \text{successor}(3) = \mathbf{3}$
- $i = 3$: start = $(1 + 2^2) \bmod 8 = 5 \implies \text{successor}(5) = \mathbf{6}$

Now trace `lookup(key = 6)` starting at **Node `1`**:
- Is `6 ∈ (1, 3]`? No. Closest preceding finger to `6` is **`3`** (Wait: $3 \in (1, 6)$). Forward to `3`.
- At **Node `3`**: Is `6 ∈ (3, 6]`? **YES!** Return `successor(3) = 6`! (**1 hop!**)

---

## 4. Pastry (Microsoft Research / Rice University, 2001)

A **prefix-based** DHT (inspired by Plaxton routing) with **network locality awareness**.
- Node IDs and keys are 128-bit values written in **base $2^b$** (typically $b = 4$, i.e., hexadecimal digits).
- **Routing Rule:** At each hop, route to a node whose ID shares a **longer common prefix** (at least 1 more digit!) with the target key `k`.
- **Three Data Structures per Node:**
  1. **Routing Table:** Rows indexed by shared prefix length, columns by next digit ($2^b - 1$ entries per row). Picks **physically closest** node (low RTT/latency) when multiple candidates share the same prefix!
  2. **Leaf Set ($L$):** Contains the $L/2$ numerically closest smaller nodes and $L/2$ numerically closest larger nodes (ensures correctness & fault tolerance).
  3. **Neighborhood Set ($M$):** Physically closest nodes in the underlying IP network (used for locality maintenance).
- **Complexity:**
  - **Lookup hops:** **$O(\log_{2^b} N)$** (smaller hop count than Chord for $b=4$, base 16!).
  - **Routing table size:** $O(\log_{2^b} N \cdot (2^b - 1))$ = $O(\log N)$ for fixed $b$.

---

## 5. Kelips (Cornell, IPTPS 2003)

A **constant-hop ($O(1)$)** DHT trading **larger memory & gossip overhead** for blazing-fast lookups!
- Divides $N$ nodes into **$k = \sqrt{N}$ affinity groups** (`0 .. k-1`).
- A node stores:
  - **Full membership** of its own affinity group ($\approx \sqrt{N}$ entries).
  - **A few contacts** (typically $O(1)$) in every other affinity group ($\approx \sqrt{N}$ entries).
  - **File-tuple directory** mapping files hashed to its affinity group → owning node ($\approx \sqrt{N}$).
- **Lookup:**
  - Hash key → target affinity group $g$.
  - Forward in **1 hop** to a contact in group $g$, which resolves the file owner directly (**$O(1)$ hops!**).
- **Trade-off:** **$O(\sqrt{N})$ memory/state** per node + periodic **gossip** background traffic.

---

## 6. Master DHT Comparison Table (EXAM GOLD!)

| System | Routing Style | Lookup Hops | State / Memory per Node | Join/Leave Overhead |
| :--- | :--- | :---: | :---: | :---: |
| **Chord** | Clockwise ring + finger table | **$O(\log N)$** | **$O(\log N)$** | $O(\log^2 N)$ |
| **Pastry** | Prefix matching (base $2^b$) + Leaf set | **$O(\log_{2^b} N)$** | **$O(\log_{2^b} N)$** (with Leaf Set) | $O(\log N)$ |
| **Kelips** | $k = \sqrt{N}$ affinity groups + gossip | **$O(1)$** | **$O(\sqrt{N})$** | Background gossip |

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Napster vs. Gnutella:** Napster has **$O(1)$** lookup using a *centralized index*; Gnutella has **$O(N)$** flooding with no central server.
> 2. **Chord vs. Kelips Trade-Off:** Chord = **$O(\log N)$ hops, $O(\log N)$ state**. Kelips = **$O(1)$ hops, $O(\sqrt{N})$ state** (uses $\sqrt{N}$ affinity groups + gossip).
> 3. **Chord Finger Formula:** Entry $i$ (1-indexed) starts at **$(n + 2^{i-1}) \bmod 2^m$** — always take the **successor** of that start value!
> 4. **BitTorrent Rarest-First & Tit-for-Tat:** Rarest-first maximizes swarm availability; **Optimistic unchoking** discovers better peers and bootstraps newcomers.
> 5. **Pastry Sets:** **Leaf Set** = *numerically* closest IDs (correctness); **Neighborhood Set** = *physically* closest IPs (locality).

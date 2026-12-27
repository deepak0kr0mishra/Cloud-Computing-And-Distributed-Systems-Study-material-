# Week 7: Peer-to-Peer (P2P) Systems & Distributed Hash Tables (DHTs)

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Unstructured P2P (Napster, Gnutella, FastTrack/KaZaA, BitTorrent), Structured P2P & DHT Abstraction, Chord (Consistent Hashing, Finger Tables, Churn/Stabilization), Pastry (Prefix Routing, Leaf Set, Neighborhood Set, Locality), Kelips (Affinity Groups, Gossip, $O(1)$ Lookup).

---

## 1. P2P Fundamentals & Challenges

Unlike client–server architectures (where powerful servers serve passive clients), **Peer-to-Peer (P2P)** systems treat every participating node as a **servent** (both *server* and *client*) pooling CPU, storage, and upload bandwidth.

### Core Challenges of Large-Scale P2P Networks
1. **Churn:** Nodes continuously join and leave unexpectedly (often median session lifetime is minutes!).
2. **Heterogeneity:** Some peers have gigabit fiber and stay online 24/7; others have slow connections and leave quickly.
3. **Free-Riding:** Users download files without uploading anything back (degrades swarm throughput).
4. **Scalability of Search:** Finding rare items across millions of nodes without flooding the entire network or relying on one fragile central server.
5. **Security / NAT:** Sybil attacks (fake IDs), Eclipse attacks, poisoned files, and firewalls/NAT blocking direct inbound connections.

---

## 2. Evolution of Unstructured P2P Systems

### A. Napster (1999) — Centralized Index, P2P Transfer
- **Architecture:** A **centralized directory server** stores `(filename, IP, port, link_speed)` tuples; actual **file transfers occur directly peer-to-peer**.
- **Operations:** `Connect` → `Publish(local files)` → `Search(query)` (**`O(1)` lookup** to server) → `Fetch(file)` (direct TCP from peer).
- **Strengths:** Fast, exact `O(1)` search; simple implementation.
- **Weaknesses:** **Single point of failure (SPOF)**, scalability bottleneck at the central index, and single legal target (led to its shutdown).

### B. Gnutella (2000) — Pure Decentralized Flat Overlay
- **Architecture:** **Zero central servers!** Every peer connects to a few random neighbor peers and **floods** searches outward up to a **Time-To-Live (TTL)** hop limit (typically `TTL = 7`).
- **Five Core Message Types:**
  | Message | Direction | Purpose |
  | :--- | :--- | :--- |
  | **`Ping`** | Flooded outward | Discover live peers on the overlay |
  | **`Pong`** | Reverse path back | Reply with peer IP, port, shared files/KB |
  | **`Query`** | Flooded outward | Search string + minimum speed |
  | **`QueryHit`** | Reverse path back | Matching file list + peer IP/port |
  | **`Push`** | Reverse path back | Lets a downloader ask a **firewalled/NAT'd** uploader to open an *outbound* TCP connection! |
- **Message Deduplication:** Each message carries a unique **Descriptor ID**; peers drop duplicates they have already forwarded to prevent infinite loops.
- **Flooding Cost Formula:** With average neighbor degree $d$ and hop limit $\text{TTL}$:
  $$\text{Messages} \approx d + d(d-1) + d(d-1)^2 + \dots + d(d-1)^{\text{TTL}-1} = \mathbf{O\!\left(d^{\text{TTL}}\right)} \quad (\text{worst case } \mathbf{O(N)})$$
- **Weakness:** Huge bandwidth waste (`O(N)` flooding); **false misses** for rare files located farther than TTL hops away. *(Later Gnutella v0.6 added **Ultrapeers** to reduce flooding.)*

### C. FastTrack / KaZaA (2001) — Hybrid Two-Tier Hierarchy
- **Architecture:** Combines Napster's index speed with Gnutella's decentralization via **Supernodes** (peers with high bandwidth, uptime, and CPU).
- **How it works:** Ordinary peers connect to a nearby Supernode and upload their file index. Searches go to the Supernode first, which queries neighboring Supernodes if needed (**dramatically fewer flooded messages** than flat Gnutella!).
- **Weakness:** Supernode churn requires rapid promotion/re-indexing; still cannot *guarantee* finding rare items.

### D. BitTorrent (2001) — Swarm File Distribution
Optimized for **distributing one large popular file** to thousands of simultaneous downloaders (**no search engine built in** — uses a `.torrent` file containing the **Tracker** URL, piece size, and **SHA-1 hash of every piece** to detect corruption/poisoning!).

- **Key Roles:**
  - **Tracker:** Lightweight coordinator returning a random list of active peers (modern BitTorrent also supports trackerless **Kademlia DHT**!).
  - **Seeder:** Has **100%** of the file and only uploads.
  - **Leecher:** Downloading missing pieces while uploading pieces it already has.
  - **Swarm:** All seeders + leechers sharing the same torrent.
- **Four Crucial BitTorrent Algorithms (Exam Favorites!):**
  1. **Rarest-First Piece Selection:** Peers ask neighbors for the **least-common piece** in the swarm first → prevents endangered pieces from vanishing if the original seeder leaves and maximizes swarm-wide availability.
  2. **Random First Piece:** A brand-new leecher with *zero* pieces downloads its very first piece **randomly** (faster to get *something* to trade!) before switching to Rarest-First.
  3. **Tit-for-Tat (Choking / Unchoking):** Incentive against **free-riding**. Every **10 seconds**, each peer **unchokes** the top **$k$ (typically 4)** peers currently uploading fastest to it, and **chokes** (pauses sending to) the rest.
  4. **Optimistic Unchoking:** Every **30 seconds**, each peer randomly unchokes **1 extra peer** regardless of its upload rate — allows **zero-piece newcomers to bootstrap** and discovers faster upload partners!
  5. **Endgame Mode:** For the last few missing sub-pieces, request them from *all* connected peers and cancel duplicates once the first copy arrives (prevents one slow peer from stalling completion).

---

## 3. Structured P2P: Distributed Hash Tables (DHTs)

Unstructured P2P overlays cannot guarantee finding rare keys without flooding. **Structured P2P (DHTs)** organize nodes into a deterministic topology using **consistent hashing**:
- Core API: **`put(key, value)`** and **`get(key) -> value`** (or `lookup(key) -> owning node IP`).
- **Guarantee:** If a key exists in the system, **lookup is mathematically guaranteed to find it** in bounded hops (no TTL misses, no central directory!).

---

## 4. Chord (MIT, SIGCOMM 2001)

Places both **node IDs** (hash of IP:port) and **key IDs** (hash of filename/key) onto an **$m$-bit circular identifier ring** modulo $2^m$ (using **SHA-1**, $m = 160$).

### Consistent Hashing Ownership Rule
- Key $k$ is stored at **`successor(k)`** — the **first live node clockwise** around the ring with identifier $\ge k \pmod{2^m}$.

### Finger Table (Logarithmic Routing!)
Without shortcuts, walking clockwise around `successor` pointers takes **$O(N)$ hops**. Chord fixes this by giving every node $n$ a **finger table of $m$ entries** ($i = 1, 2, \dots, m$):

$$\text{finger}[i].\text{start} = \left(n + 2^{i-1}\right) \bmod 2^m$$
$$\text{finger}[i].\text{node} = \text{successor}\!\left(\left(n + 2^{i-1}\right) \bmod 2^m\right)$$

- Entry `i = 1` is simply the node's immediate **`successor`**.
- Larger entries jump **exponentially farther** around the ring ($+1, +2, +4, +8, \dots, +2^{m-1}$)!

### Chord Routing Pseudocode
```text
n.find_successor(id):
  if id in (n, successor]:          // Clockwise interval (mod 2^m)
      return successor
  else:
      n' = n.closest_preceding_node(id)
      return n'.find_successor(id)

n.closest_preceding_node(id):
  for i = m down to 1:             // Check longest jumps first!
      if finger[i].node in (n, id):
          return finger[i].node
  return n
```

### Complete Worked Example (`m = 4`, Ring `0..15`, Nodes `{1, 5, 9, 12}`)
**Finger Table for Node `1`:**
- `i = 1`: start = $(1 + 2^0) \bmod 16 = 2 \implies \text{successor}(2) = \mathbf{5}$
- `i = 2`: start = $(1 + 2^1) \bmod 16 = 3 \implies \text{successor}(3) = \mathbf{5}$
- `i = 3`: start = $(1 + 2^2) \bmod 16 = 5 \implies \text{successor}(5) = \mathbf{5}$
- `i = 4`: start = $(1 + 2^3) \bmod 16 = 9 \implies \text{successor}(9) = \mathbf{9}$

**Trace `lookup(key = 11)` starting from Node `1`:**
1. At **Node `1`**: Is `11 ∈ (1, 5]`? **No.** Scan finger table top-down (`9, 5, 5, 5`): **`9 ∈ (1, 11)`** → forward to **Node `9`**.
2. At **Node `9`**: `successor(9) = 12`. Is `11 ∈ (9, 12]`? **YES!** Return **`12`**. *(Total: **2 hops**!)*

**Trace `lookup(key = 14)` starting from Node `1`:**
1. Node `1` → closest preceding finger to `14` is **`9`**.
2. Node `9` → `successor(9) = 12`. `14 ∉ (9, 12]`; closest preceding finger is **`12`**.
3. Node `12` → `successor(12) = 1`. Is `14 ∈ (12, 1]` (wrapping mod 16)? **YES!** Return **`1`**.

### Why Hop Count Is $O(\log N)$
At every hop, `closest_preceding_node(id)` selects the farthest finger *before* `id`. That guarantees the remaining clockwise distance around the ring is **at least cut in half** on every step → at most **$O(\log_2 N)$ hops** (average $\approx \frac{1}{2}\log_2 N$ hops)!

### Handling Node Joins, Leaves & Failures (Churn)
- **Join (`n.join(n0)`):** Node `n` asks existing node `n0` to find `n`'s successor (`n.successor = n0.find_successor(n)`). Keys in `(predecessor, n]` migrate to `n`.
- **Periodic Stabilization Protocol** (runs continuously in background):
  - **`stabilize()`:** Checks `successor.predecessor`. If a new node `x` joined between `n` and `n.successor`, updates `n.successor = x` and calls `x.notify(n)`.
  - **`notify(n')`:** Updates `predecessor = n'` if `n'` lies strictly between current `predecessor` and `n`.
  - **`fix_fingers()`:** Periodically refreshes a random finger table entry (`O(log^2 N)` messages on join/leave).
- **Fault Tolerance (Successor List):** Each node stores a list of its **$r = O(\log N)$ nearest successors**. If the immediate successor crashes, the node automatically promotes the next live entry in its successor list!

---

## 5. Pastry (Microsoft Research / Rice University, 2001)

A **prefix-based** DHT (inspired by Plaxton trees) that explicitly optimizes for **physical IP network locality (low latency/RTT)**!

- Node IDs and keys are **128-bit** identifiers written as digits in **base $2^b$** (typically **$b = 4$**, i.e., **hexadecimal**, 32 digits of `0..F`).

### Three Per-Node Data Structures (CRITICAL FOR EXAMS!)
| Structure | Contents | Size | Purpose |
| :--- | :--- | :---: | :--- |
| **1. Routing Table ($R$)** | Matrix with $\lceil \log_{2^b} N \rceil$ rows × $2^b$ columns. Row $r$, col $d$ stores a node sharing the first $r$ digits with self and having $r$-th digit = $d$ | $O(\log_{2^b} N \cdot (2^b - 1))$ | Logarithmic prefix routing; picks **physically closest IP** (lowest RTT) among matching candidates! |
| **2. Leaf Set ($L$)** | **$L/2$ numerically closest smaller** node IDs + **$L/2$ numerically closest larger** node IDs (mod $2^{128}$) | Fixed $L$ (e.g., 16 or 32) | **Correctness & fault tolerance** (ensures routing always converges to exact closest ID!) |
| **3. Neighborhood Set ($M$)** | Nodes **physically closest** in the underlying IP network (lowest ping RTT) | Fixed $M$ (e.g., 32) | **Locality maintenance** only (not normally used to route messages) |

### Pastry Routing Algorithm (Key `D` arrives at Node `A`)
1. **Case 1 (Leaf Set Check):** If `D` falls within the numeric range of `A`'s **Leaf Set $L$**: forward directly to the Leaf Set member numerically closest to `D` (final hop!).
2. **Case 2 (Routing Table Prefix Match):** Let `l` = length of longest common prefix shared between `A` and `D`. Look up `R[l][D[l]]`. If non-empty → forward there! *(Strictly increases matched prefix by at least **1 digit**!)*
3. **Case 3 (Rare Fallback):** If `R[l][D[l]]` is empty, forward to any node in $L \cup R \cup M$ that shares a prefix of length $\ge l$ with `D` **and** is numerically closer to `D` than `A` is.

- **Lookup Complexity:** **$O(\log_{2^b} N)$ hops** (with $b = 4$, base-16: for $N = 10^6$ nodes, $\log_{16}(10^6) \approx \mathbf{5\text{ hops}}$!).

---

## 6. Kelips (Cornell, IPTPS 2003)

**Design Trade-Off:** Instead of keeping tiny $O(\log N)$ routing tables and paying $O(\log N)$ hops like Chord/Pastry, **Kelips** spends **$O(\sqrt{N})$ memory** + lightweight background gossip to achieve **CONSTANT `$O(1)$` lookup hops**!

### Partitioning Into $k = \sqrt{N}$ Affinity Groups
- Every node maps to an affinity group $g = \text{hash}(\text{node\_ID}) \bmod k$, where **$k = \lceil \sqrt{N} \rceil$**.
- Every file key maps to an affinity group $g_f = \text{hash}(\text{file\_key}) \bmod k$.

### Three Soft-State Tables at Every Node
1. **Affinity Group View:** Nearly *complete* list of all nodes inside **its own** affinity group ($\approx \sqrt{N}$ entries).
2. **Contacts Table:** A small constant number $c$ (e.g., 2–4) of known contact nodes in **each of the other $k - 1$ affinity groups** ($\approx c \sqrt{N}$ entries).
3. **Filetuples Table:** Directory mapping `(file_key -> owning node IP)` for files hashed to **its own** affinity group.

### Kelips `$O(1)$` Lookup Procedure
1. Querying node hashes the target file key → computes target affinity group $g_f$.
2. **If $g_f$ is its OWN group:** checks local `Filetuples` table → **0 hops** (direct fetch from owner!).
3. **If $g_f$ is another group:** forwards query to a contact node in $g_f$ (**1 hop!**), which looks up `Filetuples` locally and replies with the owning node's IP!
- **Total lookup:** **$O(1)$ hops** (typically **1–2 hops** even for 100,000+ nodes!).

### Soft-State Gossip Maintenance
- Periodically, nodes **gossip** heartbeats, affinity-group membership updates, and filetuple announcements to random peers (both within their group and across groups).
- Entries expire if not refreshed before a TTL (**soft state**) — self-healing under churn without strict tree/ring stabilization!

---

## 7. Master P2P & DHT Comparison Table (EXAM GOLD!)

| System | Category | Lookup Method | Lookup Hops / Msgs | Per-Node State | Locality Aware? | Main Weakness |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Napster** | Unstructured (Hybrid) | Central directory | **$O(1)$** | $O(1)$ client / $O(N)$ dir | No | SPOF, bottleneck |
| **Gnutella** | Unstructured (Flat) | TTL flooding | **$O(N)$** ($O(d^{\text{TTL}})$) | $O(\text{degree})$ | No | Flood traffic, misses |
| **FastTrack** | Unstructured (2-tier) | Supernodes | Reduced flood | $O(\text{peers})$ at SN | Partial | Supernode churn |
| **BitTorrent** | Swarm download | Tracker / DHT | Near $O(1)$ | Swarm peers | Partial | Needs seeder |
| **Chord** | Structured DHT | Ring + finger table | **$O(\log N)$** | **$O(\log N)$** | No (base) | High RTT per hop |
| **Pastry** | Structured DHT | Prefix (base $2^b$) + Leaf Set | **$O(\log_{2^b} N)$** | **$O(\log N)$** (fixed $b$) | **Yes (RTT)** | More complex join |
| **Kelips** | Structured DHT | $\sqrt{N}$ affinity groups + gossip | **$O(1)$** | **$O(\sqrt{N})$** | Optional | High memory + gossip BW |

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Napster vs. Gnutella:** Napster = centralized index (`O(1)` lookup, SPOF). Gnutella = flat flooding (`O(N)` msgs, uses `Push` for NAT traversal).
> 2. **BitTorrent Algorithms:** **Rarest-First** protects scarce pieces; **Random First Piece** gets newcomers trading fast; **Optimistic Unchoking** (every 30s) bootstraps zero-upload peers & finds faster uploaders.
> 3. **Chord Finger Formula:** 1-indexed entry `i` starts at **`(n + 2^(i-1)) mod 2^m`** — always take **`successor(start)`**!
> 4. **Chord vs. Kelips Trade-Off:** Chord = **`O(log N)` hops, `O(log N)` state**. Kelips = **`O(1)` hops, `O(√N)` state** (with `√N` affinity groups + gossip).
> 5. **Pastry Sets (CLASSIC SWAP TRAP!):** **Leaf Set** = *numerically* closest IDs (**correctness**). **Neighborhood Set** = *physically* closest IPs (**locality**).
> 6. **Pastry Base:** With $b = 4$ (base 16), routing hops = $O(\log_{16} N)$ — far fewer hops than binary Chord for the same $N$.

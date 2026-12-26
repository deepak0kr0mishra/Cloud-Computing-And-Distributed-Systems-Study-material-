# Week 7 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** Which unstructured P2P system uses a **centralized directory server** for indexing while transferring files directly peer-to-peer?
- (A) Gnutella
- (B) Napster
- (C) Chord
- (D) Kelips

**Q2.** What is the major scalability flaw of pure **Gnutella**?
- (A) Central index server crashes frequently
- (B) TTL-limited query flooding generates $O(N)$ traffic and may fail to locate rare items beyond TTL
- (C) Requires a $3f+1$ Byzantine quorum per search
- (D) Uses prefix routing with 160-bit SHA-1 keys

**Q3.** How does **FastTrack / KaZaA** improve upon flat Gnutella flooding?
- (A) By promoting high-bandwidth, stable nodes into **Supernodes** that index ordinary peers
- (B) By eliminating all TCP connections
- (C) By storing every file inside ZooKeeper znodes
- (D) By assigning every node a fixed finger table of size 160

**Q4.** In **BitTorrent**, what is the primary purpose of the **Rarest-First** piece selection strategy?
- (A) To minimize SHA-1 hashing overhead
- (B) To prevent rare pieces from disappearing if the initial seeder leaves and maximize overall swarm availability
- (C) To prioritize downloading the largest file first
- (D) To enforce strict FIFO order on download pieces

**Q5.** What is the purpose of **Optimistic Unchoking** in BitTorrent's Tit-for-Tat algorithm?
- (A) To permanently ban all peers with zero upload bandwidth
- (B) To periodically upload to a random peer so new peers can bootstrap and faster peers can be discovered
- (C) To encrypt `.torrent` files
- (D) To replace the tracker with Gnutella flooding

**Q6.** *(Numerical)* In a **Chord** ring with **$m = 4$** (ID space `0..15`), the live nodes are **`{1, 5, 9, 12}`**. Which node is responsible for storing **`key = 7`** and **`key = 14`**?
- (A) `key 7 → Node 5`, `key 14 → Node 12`
- (B) `key 7 → Node 9`, `key 14 → Node 1`
- (C) `key 7 → Node 9`, `key 14 → Node 12`
- (D) `key 7 → Node 12`, `key 14 → Node 1`

**Q7.** *(Trace)* Using the same Chord ring (`m = 4`, nodes `{1, 5, 9, 12}`), what is the **3rd finger entry (`i = 3`)** of **Node `n = 1`**?
- (A) `start = 3, node = 5`
- (B) `start = 5, node = 5`
- (C) `start = 9, node = 9`
- (D) `start = 13, node = 1`

**Q8.** What are the **lookup hop complexity** and **per-node routing state** of **Chord** for $N$ nodes?
- (A) $O(1)$ hops, $O(\sqrt{N})$ state
- (B) $O(\log N)$ hops, $O(\log N)$ state
- (C) $O(N)$ hops, $O(1)$ state
- (D) $O(\log N)$ hops, $O(N)$ state

**Q9.** What are the **lookup hop complexity** and **per-node state** of **Kelips**?
- (A) $O(1)$ hops, $O(\sqrt{N})$ state
- (B) $O(\log N)$ hops, $O(\log N)$ state
- (C) $O(\sqrt{N})$ hops, $O(1)$ state
- (D) $O(N)$ hops, $O(N)$ state

**Q10.** Consider the following two statements about **Pastry**:  
- **Statement 1:** Pastry routes messages by matching progressively longer prefixes of the target key in base $2^b$.  
- **Statement 2:** Pastry's **Leaf Set** stores the physically closest IP nodes in terms of network latency, while its **Neighborhood Set** stores numerically closest node IDs.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q11.** How does **Chord** maintain correctness when nodes **join and leave** dynamically (churn)?
- (A) Halting the entire ring and electing a central database
- (B) Running periodic `stabilize()`, `notify()`, and `fix_fingers()` plus maintaining a **successor list**
- (C) Broadcasting every file to all $N$ nodes via flooding
- (D) Restarting all trackers simultaneously

**Q12.** How many **affinity groups** does **Kelips** partition $N$ nodes into?
- (A) $\log_2 N$
- (B) $\sqrt{N}$
- (C) $N / 2$
- (D) $2f + 1$

**Q13.** Which DHT explicitly takes **physical network proximity (RTT/locality)** into account when populating its routing table entries?
- (A) Classic Chord (without extensions)
- (B) Pastry
- (C) Napster
- (D) Gnutella

**Q14.** *(Numerical)* For a **Chord** DHT with **$N = 1{,}024$** nodes, roughly how many hops does a lookup take in the worst/typical case?
- (A) `1` hop
- (B) `~10` hops ($\log_2 1024 = 10$)
- (C) `32` hops
- (D) `512` hops

**Q15.** In **Kelips**, which background mechanism keeps membership and file-tuple metadata fresh across affinity groups?
- (A) Two-phase commit
- (B) Periodic **gossip** communication
- (C) TTL flooding
- (D) Single-Decree Paxos

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(B)** Napster used a central index directory for $O(1)$ lookup while actual file transfers happened P2P.
2. **(B)** Pure Gnutella relies on TTL flooding, causing massive $O(N)$ message overhead and poor recall beyond TTL.
3. **(A)** FastTrack introduced a hybrid two-tier hierarchy where **Supernodes** index ordinary leaf peers.
4. **(B)** Rarest-first protects endangered pieces in the swarm and speeds convergence toward all peers completing the file.
5. **(B)** Optimistic unchoking lets zero-upload newcomers bootstrap and helps peers discover faster uploaders.
6. **(B)** `successor(7) = 9` (first node $\ge 7$); `successor(14) = 1` (wraps around modulo 16).
7. **(B)** `start = (1 + 2^(3-1)) mod 16 = (1 + 4) mod 16 = 5`; `successor(5) = 5`.
8. **(B)** Chord achieves **$O(\log N)$** lookup hops with **$O(\log N)$** finger-table state per node.
9. **(A)** Kelips achieves **$O(1)$** lookup hops at the cost of **$O(\sqrt{N})$** state per node.
10. **(C)** Statement 2 swapped them! **Leaf Set** = *numerically* closest IDs (correctness); **Neighborhood Set** = *physically* closest nodes (locality).
11. **(B)** Periodic stabilization, finger fixing, and a successor list keep Chord rings resilient under churn.
12. **(B)** Kelips partitions $N$ nodes into $k = \sqrt{N}$ affinity groups.
13. **(B)** Pastry selects physically closest nodes matching a prefix via its Neighborhood Set / RTT probes.
14. **(B)** $\log_2(1024) = 10$ hops (average ~$\frac{1}{2}\log_2 N \approx 5$ hops).
15. **(B)** Kelips uses lightweight epidemic **gossip** to maintain affinity-group views and file-tuple entries.

</details>

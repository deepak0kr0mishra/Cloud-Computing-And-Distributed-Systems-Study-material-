# Week 3 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** What is the **worst-case message complexity** of the **LCR** leader election algorithm in a unidirectional ring of $n$ nodes?
- (A) $O(n)$
- (B) $O(n \log n)$
- (C) $O(n^2)$
- (D) $O(2^n)$

**Q2.** How does the **Hirschberg-Sinclair (HS)** algorithm reduce worst-case message complexity from $O(n^2)$ to $O(n \log n)$?
- (A) It replaces the ring with a fully connected mesh
- (B) It runs on a bidirectional ring in phases sending probes up to distance $2^\ell$ in both directions
- (C) It requires every node to know $n$ beforehand
- (D) It elects the minimum-ID node directly in 1 round

**Q3.** In the **Bully** leader election algorithm with $n$ live nodes, which scenario produces the **worst-case** message complexity $O(n^2)$?
- (A) The highest-ID node starts the election
- (B) The second-highest-ID node starts the election
- (C) The lowest-ID node detects leader failure and starts the election
- (D) All nodes have equal IDs

**Q4.** Consider the following two statements:  
- **Statement 1:** Google Chubby uses ZAB for consensus.  
- **Statement 2:** Apache ZooKeeper uses Paxos directly for atomic broadcast.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q5.** What is the recommended number of ZooKeeper voting servers (ensemble size) to tolerate **$f = 2$** simultaneous server crashes?
- (A) 2
- (B) 3
- (C) 4
- (D) 5

**Q6.** In Apache ZooKeeper, which server role improves **read scalability** without degrading **write quorum latency**?
- (A) Leader
- (B) Follower
- (C) Observer
- (D) Znode

**Q7.** Which statement about **ephemeral znodes** in Apache ZooKeeper is **TRUE**?
- (A) They persist permanently even after the creator's session expires
- (B) They are automatically deleted when the creator's session ends, and they cannot have child znodes
- (C) They can store multi-gigabyte video blobs efficiently
- (D) They are used exclusively for static ACL policies

**Q8.** Which znode type is best suited for implementing a **fair distributed lock** without the **herd effect**?
- (A) Persistent
- (B) Ephemeral
- (C) Persistent Sequential
- (D) Ephemeral Sequential

**Q9.** Consider the following two statements about ZooKeeper **watches**:  
- **Statement 1:** A ZooKeeper watch is a one-time trigger fired when the watched data/children change.  
- **Statement 2:** Clients must re-register a watch if they want to receive subsequent change notifications.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q10.** What are the two 32-bit halves of ZooKeeper's 64-bit transaction ID (**`zxid`**)?
- (A) Client ID and Session ID
- (B) Epoch number (upper 32 bits) and Counter (lower 32 bits)
- (C) IP address and Port number
- (D) Hash digest and Timestamp

**Q11.** Which of the following is **NOT** one of the five ZooKeeper ACL permission bits (`CRDWA`)?
- (A) CREATE
- (B) READ
- (C) EXECUTE
- (D) ADMIN

**Q12.** *(Trace)* In a **unidirectional LCR** ring of 4 nodes arranged clockwise as `[40 -> 30 -> 20 -> 10 -> 40]`, how many total election messages (excluding final leader announcement) are transmitted before node `40` declares itself leader?
- (A) 4
- (B) 7
- (C) 10
- (D) 16

**Q13.** In **Katta** (a distributed Lucene search system), what role does Apache ZooKeeper perform?
- (A) Compiles Java bytecode to native x86
- (B) Manages master election, node membership (ephemeral znodes), and shard metadata
- (C) Replaces TCP sockets with InfiniBand
- (D) Stores all full-text inverted index files on disk

**Q14.** In Apache ZooKeeper, what happens if a client requires the **absolute latest** committed write before performing a read on a Follower?
- (A) Restart the Follower
- (B) Issue a **`sync`** operation before reading
- (C) Delete the root znode `/`
- (D) Convert the Follower to an Observer

**Q15.** In the **HS** algorithm on a bidirectional ring, when does a node advance from phase $\ell$ to phase $\ell + 1$?
- (A) Immediately after sending its `OUT` probe
- (B) Only after receiving **both** `IN` replies (from clockwise and counter-clockwise directions)
- (C) Whenever it receives any smaller UID
- (D) After waiting exactly $n$ rounds

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(C)** LCR takes $O(n^2)$ messages worst case (when IDs are ordered monotonically along the ring).
2. **(B)** HS uses a bidirectional ring with exponentially growing probe distance $2^\ell$, yielding $O(n \log n)$ worst-case messages.
3. **(C)** When the lowest-ID node initiates, it sends `ELECTION` to all $n-1$ higher nodes, triggering a cascade totaling $O(n^2)$ messages.
4. **(B)** Swapped! Chubby uses **Multi-Paxos**, while ZooKeeper uses **ZAB**.
5. **(D)** Majority quorum requires $2f + 1 = 2(2) + 1 = 5$ voting servers.
6. **(C)** Observers handle reads locally but do **not** vote in ZAB write quorums.
7. **(B)** Ephemeral znodes vanish when the client session ends and cannot have children.
8. **(D)** Ephemeral sequential znodes let each waiter watch only its immediate predecessor (eliminating the herd effect) and auto-clean on crash.
9. **(A)** Both statements are true: watches are strictly one-time triggers.
10. **(B)** `zxid` packs the 32-bit leader **epoch** (upper) and 32-bit transaction **counter** (lower).
11. **(C)** ZooKeeper ACL permissions are `CREATE`, `READ`, `DELETE`, `WRITE`, and `ADMIN` (no `EXECUTE`).
12. **(C)** `40` travels 4 hops (`40->30->20->10->40`); `30` travels 3 hops (`->20->10->40` dropped); `20` travels 2 hops (`->10->40` dropped); `10` travels 1 hop (`->40` dropped). Total = $4+3+2+1 = 10$ messages!
13. **(B)** Katta uses ZooKeeper for master election, live node tracking, and shard metadata coordination.
14. **(B)** Calling `sync` flushes pending updates from the Leader to the Follower before the subsequent read.
15. **(B)** A node survives phase $\ell$ only if its UID beat every node within $2^\ell$ hops in **both** directions.

</details>

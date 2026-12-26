# 50-Question Timed NPTEL Mock Exam — 106104182

**Time Limit:** 90 Minutes | **Marking:** +2 per correct answer (Total: 100/100) | **No Negative Marking**  
Covers all 8 weeks in the exact style of Prof. Rajiv Misra (MCQs, Statement 1/2 traps, complexities, quorum math, and algorithm traces).

---

### Week 1: Clouds, Virtualization & Live VM Migration (Q1–Q6)

**Q1.** Which service model shifts management of the **OS, middleware, and runtime** from the customer to the cloud provider while the customer still deploys custom application code?
- (A) HaaS  (B) IaaS  (C) PaaS  (D) SaaS

**Q2.** According to Popek & Goldberg, classical trap-and-emulate virtualization is possible iff:
- (A) Privileged $\subseteq$ Sensitive  (B) Sensitive $\subseteq$ Privileged  (C) Sensitive $\cap$ Privileged $= \emptyset$  (D) Guest runs in Ring 0

**Q3.** Statement 1: Full virtualization requires modifying the guest OS to issue hypercalls.  
Statement 2: Paravirtualization runs unmodified Windows kernels via binary translation.
- (A) Both true  (B) Both false  (C) 1 true, 2 false  (D) 1 false, 2 true

**Q4.** *(Numerical)* A host has `cpu=50%`, `net=50%`, `mem=80%`. Compute its Sandpiper Volume $V$.
- (A) `10.0`  (B) `16.0`  (C) `20.0`  (D) `25.0`

**Q5.** Which monitoring approach in Sandpiper can detect guest memory swapping and application HTTP latency spikes proactively?
- (A) Black-box  (B) Gray-box  (C) Shadow-table  (D) Post-copy

**Q6.** In pre-copy live VM migration, which stage sends the **gratuitous ARP** reply?
- (A) Pre-Migration  (B) Iterative Pre-Copy  (C) Stop-and-Copy  (D) Activation

---

### Week 2: Network Virtualization, SDN & Geo-DCs (Q7–Q12)

**Q7.** Which Linux kernel primitive enforces **CPU and RAM limits** on a Docker container?
- (A) Namespaces  (B) cgroups  (C) OverlayFS  (D) veth

**Q8.** Which statement correctly compares **SR-IOV** and **Open vSwitch (OVS)**?
- (A) SR-IOV eases live VM migration compared to OVS  (B) OVS bypasses the hypervisor entirely  (C) SR-IOV delivers lower CPU overhead via hardware VFs but complicates live migration  (D) OVS requires physical NIC VFs

**Q9.** **OpenFlow** is which type of SDN interface?
- (A) Northbound  (B) Southbound  (C) East-West  (D) Management BIOS

**Q10.** In **VL2**, which address remains unchanged when a VM migrates to a different physical rack?
- (A) LA (Location Address)  (B) AA (Application Address)  (C) MAC of ToR switch  (D) OVSDB port

**Q11.** How many unique tenant networks does a 24-bit **VXLAN VNI** support?
- (A) 4,096  (B) 65,536  (C) ~16.7 million  (D) ~4 billion

**Q12.** *(Numerical)* If **Microsoft SWAN** keeps scratch capacity `s = 0.20`, what is the upper bound on congestion-free transition steps?
- (A) 3  (B) 4  (C) 5  (D) 6

---

### Week 3: Leader Election & ZooKeeper (Q13–Q18)

**Q13.** Worst-case message complexity of **LCR** vs **Hirschberg–Sinclair (HS)** on a ring of $n$ nodes is:
- (A) LCR $O(n)$, HS $O(n^2)$  (B) LCR $O(n^2)$, HS $O(n \log n)$  (C) Both $O(n \log n)$  (D) Both $O(n^2)$

**Q14.** *(Trace)* In unidirectional LCR on `[50 -> 40 -> 30 -> 20 -> 10 -> 50]`, how many election messages are sent before `50` detects itself as leader?
- (A) 5  (B) 10  (C) 15  (D) 25

**Q15.** In the **Bully** algorithm, which initiator triggers the **worst-case** $O(n^2)$ messages?
- (A) Highest live ID  (B) Second-highest live ID  (C) Lowest live ID  (D) Random failed node

**Q16.** Statement 1: Google Chubby uses ZAB.  
Statement 2: Apache ZooKeeper uses Multi-Paxos.
- (A) Both true  (B) Both false  (C) 1 true, 2 false  (D) 1 false, 2 true

**Q17.** Which ZooKeeper server role handles read traffic **without** voting in write quorums?
- (A) Leader  (B) Follower  (C) Observer  (D) Learner

**Q18.** Which znode type auto-deletes on session expiry and prevents the **herd effect** in distributed locks?
- (A) Persistent  (B) Persistent Sequential  (C) Ephemeral  (D) Ephemeral Sequential

---

### Week 4: Clocks, Snapshots & Mutual Exclusion (Q19–Q25)

**Q19.** *(Numerical)* In Cristian's algorithm: `T0 = 50 ms`, `T_server = 400 ms`, `T1 = 70 ms`, `min = 3 ms`. Find `(T_new, Error)`.
- (A) `(410 ms, ±7 ms)`  (B) `(410 ms, ±10 ms)`  (C) `(420 ms, ±7 ms)`  (D) `(400 ms, ±3 ms)`

**Q20.** External clock synchronization with bound $D$ guarantees internal skew between any two nodes is at most:
- (A) $D/2$  (B) $D$  (C) $2D$  (D) $4D$

**Q21.** Which algorithm provides **internal** sync by averaging non-outlier clocks and sending **relative offsets**?
- (A) Cristian  (B) NTP  (C) Berkeley  (D) Lamport

**Q22.** *(Trace)* Given `V(a) = [3, 1, 2]` and `V(b) = [3, 2, 1]`, what is true?
- (A) `a → b`  (B) `b → a`  (C) `a ∥ b`  (D) `a = b`

**Q23.** **Chandy–Lamport** global snapshot strictly requires which channel property?
- (A) Synchronous broadcast  (B) FIFO channels  (C) Zero latency  (D) Priority queues

**Q24.** *(Numerical)* For $N = 11$ processes, exact messages per CS entry in **Lamport Mutex** vs **Ricart–Agrawala** are:
- (A) `30` vs `20`  (B) `20` vs `30`  (C) `33` vs `22`  (D) `22` vs `11`

**Q25.** Which mutex algorithm achieves $O(\sqrt{N})$ messages but can **deadlock** without `INQUIRE/YIELD/FAILED`?
- (A) Centralized  (B) Token Ring  (C) Ricart–Agrawala  (D) Maekawa

---

### Week 5: Consensus, Paxos, Byzantine & Recovery (Q26–Q32)

**Q26.** **FLP Impossibility** rules out deterministic consensus in a purely asynchronous system with even:
- (A) $f = 0$ faults  (B) $f = 1$ crash fault  (C) $f = 2$ Byzantine faults  (D) $n = 2$ reliable nodes

**Q27.** *(Numerical)* Minimum nodes to tolerate **$f = 2$** faults in **Paxos** (crash-stop) vs **LSP oral Byzantine** are:
- (A) `3` vs `5`  (B) `5` vs `7`  (C) `4` vs `6`  (D) `5` vs `6`

**Q28.** In Paxos Phase 1b, a proposer seeing `(n_acc=2, 'X')`, `(n_acc=5, 'Y')`, `(n_acc=5, 'Y')`, `(n_acc=1, 'X')` must propose:
- (A) `'X'`  (B) `'Y'`  (C) Either randomly  (D) Abort permanently

**Q29.** How many rounds of message exchange does LSP oral Byzantine $OM(f)$ require?
- (A) $f$  (B) $f + 1$  (C) $2f + 1$  (D) $3f + 1$

**Q30.** Roughly how much downtime per month corresponds to **99.99% ("four nines")** availability?
- (A) ~4.4 min  (B) ~43.8 min  (C) ~26 sec  (D) ~7.2 hours

**Q31.** Which message type causes an **inconsistent** recovery cut and triggers the **domino effect**?
- (A) In-transit message  (B) Orphan message  (C) Marker message  (D) Heartbeat

**Q32.** Statement 1: Koo–Toueg Coordinated Checkpointing eliminates the domino effect.  
Statement 2: It keeps at most one permanent checkpoint per process.
- (A) Both true  (B) Both false  (C) 1 true, 2 false  (D) 1 false, 2 true

---

### Week 6: Cloud Storage — Cassandra & HBase (Q33–Q38)

**Q33.** Under a network partition (`P`), **Apache Cassandra (default)** and **Apache HBase** lean toward:
- (A) Cassandra: CP | HBase: AP  (B) Cassandra: AP | HBase: CP  (C) Both CP  (D) Both AP

**Q34.** *(Numerical)* In Cassandra with `N = 7` and `W = 3`, what is the minimum `R` for strong consistency?
- (A) 3  (B) 4  (C) 5  (D) 6

**Q35.** Which statement about **Bloom filters** is TRUE?
- (A) Zero false positives, possible false negatives  (B) Zero false negatives, possible false positives  (C) Zero errors of either type  (D) Requires storing full row payloads

**Q36.** Why does Cassandra use **tombstones** for deletes?
- (A) SSTables are immutable on disk  (B) Memtables cannot hold strings  (C) Gossip rejects deletes  (D) Bloom filters forbid updates

**Q37.** Which failure detector outputs a **continuous suspicion level** $\Phi$ in Cassandra?
- (A) Fixed heartbeat timeout  (B) $\Phi$-accrual failure detector  (C) Two-phase commit  (D) ZAB epoch counter

**Q38.** In **Apache HBase**, which component is **NOT** in the client read/write data path?
- (A) RegionServer  (B) MemStore  (C) HFile  (D) HMaster

---

### Week 7: P2P Systems & DHTs (Q39–Q44)

**Q39.** Which P2P system suffers $O(N)$ flooding traffic because it has no central index or DHT routing?
- (A) Napster  (B) Gnutella  (C) Chord  (D) Kelips

**Q40.** In **BitTorrent**, **Optimistic Unchoking** primarily helps:
- (A) Encrypt chunks  (B) Discover better uploaders and bootstrap newcomers  (C) Delete rare pieces  (D) Replace SHA-1 hashes

**Q41.** *(Trace)* In **Chord** (`m = 4`, nodes `{0, 4, 8, 12}`), what is the **4th finger (`i = 4`)** of Node `n = 4`?
- (A) `start=8, node=8`  (B) `start=12, node=12`  (C) `start=0, node=0`  (D) `start=5, node=8`

**Q42.** Lookup hop complexity and per-node state of **Chord** vs **Kelips** are:
- (A) Chord: $O(\log N)$ / $O(\log N)$ | Kelips: $O(1)$ / $O(\sqrt{N})$  (B) Reverse  (C) Both $O(1)$ / $O(1)$  (D) Both $O(\log N)$ / $O(\sqrt{N})$

**Q43.** In **Pastry**, which set contains **numerically closest** node IDs for routing correctness?
- (A) Neighborhood Set  (B) Leaf Set  (C) Supernode Set  (D) Affinity Group

**Q44.** How many **affinity groups** does **Kelips** maintain for $N$ nodes?
- (A) $\log_2 N$  (B) $\sqrt{N}$  (C) $N/2$  (D) $N$

---

### Week 8: MapReduce, Spark & Kafka (Q45–Q50)

**Q45.** In **MapReduce**, when a worker node fails, why are **completed Map tasks** re-executed while **completed Reduce tasks** are not?
- (A) Map outputs reside on the failed node's local disk; Reduce outputs are durable in HDFS/GFS  (B) Reduce tasks cannot be deterministic  (C) Map tasks take 1 ms  (D) Master forgets completed Reduces

**Q46.** *(Trace)* Prime-divisor MapReduce runs on `[12, 18, 25]`. What is the reduced output for prime key **`2`** and **`5`**?
- (A) `(2, 30)` and `(5, 25)`  (B) `(2, 12)` and `(5, 25)`  (C) `(2, 2)` and `(5, 1)`  (D) `(2, 55)` and `(5, 25)`

**Q47.** Which Spark operation is a **lazy transformation** with a **wide dependency** (requires shuffle)?
- (A) `map()`  (B) `filter()`  (C) `reduceByKey()`  (D) `collect()`

**Q48.** How does **Spark** achieve fault tolerance for lost RDD partitions without 3x HDFS writes between stages?
- (A) Recomputing lost partitions from the **lineage DAG**  (B) Chubby locks  (C) Kafka consumer offsets  (D) BitTorrent rarest-first

**Q49.** In **Apache Kafka**, strict message ordering is guaranteed:
- (A) Globally across all topics  (B) Globally across all partitions of a topic  (C) **Strictly within a single partition**  (D) Only when replication factor is 1

**Q50.** *(Numerical)* A Kafka topic has `5` partitions and one consumer group runs `8` consumers. How many consumers are **idle**?
- (A) `0`  (B) `3`  (C) `5`  (D) `8`

---

<details>
<summary><b>Click to expand Answer Key (Q1–Q50) & 1-Line Explanations</b></summary>

1. **(C)** PaaS manages OS, middleware, and runtime.
2. **(B)** Popek & Goldberg: $\text{Sensitive} \subseteq \text{Privileged}$.
3. **(B)** Swapped definitions — full = unmodified OS, para = hypercalls.
4. **(C)** $V = \frac{1}{0.5} \cdot \frac{1}{0.5} \cdot \frac{1}{0.2} = 2 \cdot 2 \cdot 5 = 20.0$.
5. **(B)** Gray-box daemon reads OS swap and app latency stats inside the VM.
6. **(D)** Gratuitous ARP fires in Activation to update switch port tables.
7. **(B)** `cgroups` enforce resource limits; namespaces isolate visibility.
8. **(C)** SR-IOV uses hardware VFs (low CPU overhead, hard live migration).
9. **(B)** OpenFlow is the canonical Southbound Controller ↔ Switch API.
10. **(B)** VL2's AA (Application Address) stays fixed; LA changes with physical host.
11. **(C)** $2^{24} = 16{,}777{,}216 \approx 16.7\text{M}$ VNIs.
12. **(B)** $\lceil 1/0.20 \rceil - 1 = 5 - 1 = 4$ stages.
13. **(B)** LCR = $O(n^2)$; HS = $O(n \log n)$.
14. **(C)** $5 + 4 + 3 + 2 + 1 = 15$ messages.
15. **(C)** Lowest live ID triggers cascade across all higher nodes ($O(n^2)$).
16. **(B)** Swapped — Chubby uses Multi-Paxos; ZooKeeper uses ZAB.
17. **(C)** Observers scale reads and do NOT vote in quorums.
18. **(D)** Ephemeral Sequential znodes auto-delete and eliminate the herd effect.
19. **(A)** `RTT = 20 ms`, `T_new = 400 + 10 = 410 ms`, `Error = ±(10 - 3) = ±7 ms`.
20. **(C)** Triangle inequality gives max internal skew $2D$.
21. **(C)** Berkeley averages non-outliers and distributes relative offsets.
22. **(C)** Incomparable vectors (`1 < 2` at index 1, `2 > 1` at index 2) → concurrent.
23. **(B)** Chandy–Lamport strictly requires FIFO channels.
24. **(A)** Lamport = $3(11-1) = 30$; Ricart–Agrawala = $2(11-1) = 20$.
25. **(D)** Maekawa quorum uses $O(\sqrt{N})$ messages but can deadlock.
26. **(B)** FLP proves async deterministic consensus impossible even for $f = 1$.
27. **(B)** Paxos = $2(2)+1 = 5$; Byzantine oral = $3(2)+1 = 7$.
28. **(B)** Highest accepted proposal number is `n_acc = 5` → value `'Y'`.
29. **(B)** LSP oral $OM(f)$ requires $f + 1$ rounds.
30. **(A)** $0.0001 \times 30.4375 \times 24 \times 60 \approx 4.38$ minutes/month.
31. **(B)** Orphan message (receive saved, send missing) breaks cut consistency.
32. **(A)** Both statements true for Koo–Toueg coordinated checkpointing.
33. **(B)** Cassandra defaults to AP; HBase is CP.
34. **(C)** `R + 3 > 7` → minimum `R = 5`.
35. **(B)** Bloom filters guarantee zero false negatives.
36. **(A)** SSTables are immutable, so deletes write tombstone markers.
37. **(B)** $\Phi$-accrual detector outputs continuous suspicion score $\Phi$.
38. **(D)** Clients talk directly to RegionServers; HMaster is not in the data path.
39. **(B)** Gnutella uses TTL-limited flooding ($O(N)$ traffic).
40. **(B)** Optimistic unchoking discovers faster peers and bootstraps newcomers.
41. **(B)** `start = (4 + 2^(4-1)) mod 16 = (4 + 8) mod 16 = 12`; `successor(12) = 12`.
42. **(A)** Chord: $O(\log N)$ hops/state; Kelips: $O(1)$ hops, $O(\sqrt{N})$ state.
43. **(B)** Pastry Leaf Set holds numerically closest node IDs.
44. **(B)** Kelips divides $N$ nodes into $k = \sqrt{N}$ affinity groups.
45. **(A)** Map outputs are on local disk (lost on node crash); Reduce outputs live in HDFS/GFS.
46. **(A)** `12 -> (2,12),(3,12)`; `18 -> (2,18),(3,18)`; `25 -> (5,25)` → `(2,30)`, `(5,25)`.
47. **(C)** `reduceByKey()` is a lazy wide transformation requiring a shuffle.
48. **(A)** Spark rebuilds lost partitions using the lineage DAG.
49. **(C)** Ordering holds strictly within a single partition.
50. **(B)** `8 - 5 = 3` consumers sit idle when consumers exceed partition count.

</details>

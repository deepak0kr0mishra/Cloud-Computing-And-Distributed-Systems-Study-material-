# Master Complexity Matrix — NPTEL 106104182

All message, time, state/space, and fault-tolerance bounds across Weeks 1–8 in one scannable table.

## 1. Leader Election Algorithms (Week 3)
| Algorithm | Topology | Best-Case Msgs | Worst-Case Msgs | Time (Rounds) | Extra Assumption |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **LCR** | Unidirectional ring | $O(n)$ | **$O(n^2)$** ($\frac{n(n+1)}{2}$) | $O(n)$ | Unique IDs |
| **Hirschberg–Sinclair (HS)** | Bidirectional ring | $O(n)$ | **$O(n \log n)$** | $O(n)$ | Unique IDs; phase dist $2^\ell$ |
| **Classic Ring LE** | Logical ring | $2n$ | $O(n^2)$ | $2n$ | Single vs concurrent initiators |
| **Bully** | Fully connected | **$O(n)$** (2nd-max starts) | **$O(n^2)$** (min starts) | $O(1)$–$O(n)$ | Synchronous, all IDs known |

## 2. Logical Clocks & Global Snapshots (Week 4)
| Algorithm | Message Overhead | Space / Node | Channel Requirement | Causality Test |
| :--- | :---: | :---: | :--- | :--- |
| **Lamport Scalar Clock** | $O(1)$ | $O(1)$ | Any | $a \to b \implies L(a) < L(b)$ (one-way) |
| **Vector Clock** | $O(N)$ | $O(N)$ | Any | $a \to b \iff V(a) < V(b)$ (exact IFF) |
| **Chandy–Lamport Snapshot** | **$|E|$ markers** | $O(\text{state} + \text{msgs})$ | **Strictly FIFO** | Consistent cut, non-blocking |

## 3. Distributed Mutual Exclusion (Week 4)
| Algorithm | Messages / CS Entry | Sync Delay | Fault Tolerance / Drawback |
| :--- | :---: | :---: | :--- |
| **Centralized** | **3** | 2 | SPOF at coordinator |
| **Token Ring** | $1$ to $\infty$ | $1$ to $N-1$ | Lost-token regeneration needed |
| **Lamport Mutex** | **$3(N-1)$** | 2 | `REQ` + `ACK` + `RELEASE` |
| **Ricart–Agrawala** | **$2(N-1)$** | 2 | Deferred `REPLY` eliminates `RELEASE` |
| **Maekawa (Quorum)** | **$3\sqrt{N}$ to $5\sqrt{N}$** | 2 | Intersecting quorums; **deadlock-prone** |

## 4. Consensus & Fault-Tolerance Bounds (Week 5)
| Problem / Protocol | Model | Min Nodes ($n$) | Rounds |
| :--- | :--- | :---: | :---: |
| Crash-stop Consensus | Synchronous | $f + 1$ | $f + 1$ |
| **FLP Impossibility** | Pure Async (deterministic) | **Impossible for $f \ge 1$** | — |
| **Paxos / Raft / ZAB** | Partial Sync (crash-stop) | **$2f + 1$** | 2 phases (steady state) |
| **Byzantine Oral ($OM(f)$)** | Synchronous (unsigned) | **$3f + 1$** | **$f + 1$** |
| **Byzantine Signed ($SM(f)$)** | Synchronous (signed) | $f + 2$ | $f + 1$ |

## 5. P2P & Distributed Hash Tables (Week 7)
| System | Architecture | Lookup Hops / Msgs | Per-Node State | Join/Leave Overhead |
| :--- | :--- | :---: | :---: | :---: |
| **Napster** | Centralized index | $O(1)$ | $O(1)$ (client) / $O(N)$ (dir) | Central update |
| **Gnutella** | Unstructured flat | **$O(N)$** (flooding) | $O(\text{degree})$ | Local connect |
| **FastTrack** | Hybrid (Supernodes) | Reduced flooding | $O(\text{peers})$ at supernode | Supernode update |
| **Chord** | Ring + finger table | **$O(\log N)$** | **$O(\log N)$** | $O(\log^2 N)$ |
| **Pastry** | Prefix (base $2^b$) + Leaf Set | **$O(\log_{2^b} N)$** | $O(\log N)$ (fixed $b$) | $O(\log N)$ |
| **Kelips** | $k=\sqrt{N}$ affinity groups | **$O(1)$** | **$O(\sqrt{N})$** | Background gossip |

## 6. Cloud Storage & Systems Quick Matrix (Weeks 3, 6, 8)
| System | CAP Leaning | Consensus / Coord | Core Storage / Model |
| :--- | :---: | :--- | :--- |
| **Google Chubby** | **CP** | Multi-Paxos | Advisory locks + sequencers |
| **Apache ZooKeeper** | **CP** | **ZAB** ($2f+1$) | In-memory znode tree (max 1 MB) |
| **Apache Cassandra** | **AP** (tunable CP) | Gossip + $\Phi$-accrual | `CommitLog` → `Memtable` → `SSTable` |
| **Apache HBase** | **CP** | ZooKeeper + HMaster | `WAL` → `MemStore` → HDFS `HFile` |
| **Apache Kafka** | Durable log | Controller / KRaft (ISR) | Partitioned append-only commit log |

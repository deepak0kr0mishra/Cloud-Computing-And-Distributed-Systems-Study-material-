# Week 6: Cloud Storage — Key-Value Stores / NoSQL (Cassandra & HBase)

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Key-Value/NoSQL abstraction, Apache Cassandra (data placement, snitches, write path, memtable/SSTable, Bloom filter, compaction, tombstones/deletes, read path, gossip membership, CAP theorem, eventual consistency, $R+W>N$), Apache HBase (architecture, HMaster/RegionServer, data model, storage hierarchy, cross-DC replication, auto-sharding, Bloom filter, fold/store/shift).

---

## 1. Key-Value Abstraction & NoSQL

Relational databases (RDBMS) enforce strict ACID transactions, fixed schemas, and expensive joins — which limit horizontal scale-out across commodity servers. **NoSQL** ("Not Only SQL") stores trade strict relational joins for **horizontal scalability, high availability, schema flexibility, and massive write throughput**.

| Category | Model | Examples |
| :--- | :--- | :--- |
| Key-Value Store | Simple `(key -> blob)` map | Redis, DynamoDB, Riak |
| Wide-Column Store | Sparse distributed sorted map `(row, col_family:qualifier, ts)` | **Cassandra, HBase, Bigtable** |
| Document Store | JSON/BSON documents | MongoDB, CouchDB |
| Graph Store | Vertices + edges | Neo4j, JanusGraph |

---

## 2. CAP Theorem (Brewer / Gilbert–Lynch)

In any **asynchronous networked** distributed data store, you can simultaneously guarantee **at most TWO** of the following three properties:
- **C — Consistency (Linearizability):** Every read receives the most recent write or an error.
- **A — Availability:** Every non-failing node returns a non-error response (no infinite wait).
- **P — Partition Tolerance:** The system continues operating despite arbitrary network partitions dropping/delaying messages between nodes.

> Because network partitions (**P**) are inevitable in wide-area/cloud DCs, real systems choose either:
> - **CP (Consistency + Partition Tolerance):** Rejects/blocks writes/reads on the minority side of a partition (e.g., **HBase, ZooKeeper, MongoDB primary-only**).
> - **AP (Availability + Partition Tolerance):** Serves reads/writes on both sides, accepting stale reads and reconciling later via **eventual consistency** (e.g., **Apache Cassandra (default), Amazon Dynamo, Riak**).

*(Note: Cassandra offers **tunable consistency** — by choosing `R + W > N`, it can behave like a CP system on individual operations!)*

---

## 3. Apache Cassandra Internals

Cassandra is a **masterless, peer-to-peer** wide-column store inspired by **Amazon Dynamo** (distribution, ring, gossip, quorums) and **Google Bigtable** (data model, LSM-tree storage engine).

### A. Data Placement: Consistent Hashing & Virtual Nodes (vnodes)
- Both node IDs and partition keys are hashed onto a circular token ring (e.g., Murmur3).
- A key is assigned clockwise to the **first node with token $\ge \text{hash}(key)$**.
- **Virtual Nodes (vnodes):** Each physical node owns multiple random tokens on the ring → smooths load balancing and speeds up rebalancing when nodes join/leave.
- **Replication Strategies:**
  - `SimpleStrategy`: Places replicas on the next $N - 1$ clockwise nodes (single DC only).
  - `NetworkTopologyStrategy`: DC- and rack-aware replica placement (production standard).
- **Snitches:** Determine network topology (which DC and rack a node belongs to) so Cassandra routes reads to the *closest* replica and avoids putting two replicas on the same rack: `SimpleSnitch`, `PropertyFileSnitch`, `GossipingPropertyFileSnitch`, `Ec2Snitch`.

### B. Cassandra Write Path (LSM-Tree — Optimized for Sequential I/O!)
```text
Client Write
   |
   v
Coordinator Node ---> forwards to N replica nodes
   |
   +--> 1. CommitLog (append-only on disk — durability!)
   +--> 2. Memtable (in-memory sorted structure — fast!)
   |       [When Memtable is full -> flush sequentially to disk]
   v
   3. SSTable (Sorted String Table — IMMUTABLE on disk!)
      ( accompanied by Bloom Filter + Key Index + Summary )
```
- **Why Writes Are Blazing Fast:** No random disk seeks or read-before-write! Just an append to `CommitLog` + insert into RAM `Memtable`.
- **Deletes = Tombstones:** Because SSTables are **immutable**, Cassandra *cannot* erase data in place! A delete writes a special marker called a **tombstone** (retained for `gc_grace_seconds`, default 10 days, so offline replicas don't resurrect deleted data!).

### C. Compaction
Periodically merges multiple immutable SSTables into a single new SSTable:
- Discards overwritten older column versions (latest timestamp wins).
- Permanently purges tombstones older than `gc_grace_seconds`.
- Reclaims disk space and reduces the number of SSTables checked during reads.

### D. Bloom Filters & False Positive Rate
A **Bloom filter** is a compact probabilistic bit array of $m$ bits using $k$ independent hash functions associated with every SSTable.
- **Guaranteed:** **NO false negatives!** (If Bloom filter says "NOT present", the key is **100% definitely NOT** in that SSTable — skips disk I/O!)
- **Possible:** **False positives** (says "MAYBE present", so Cassandra checks the SSTable index).
- **False-positive probability** after inserting $n$ keys:
  $$p \approx \left(1 - e^{-kn/m}\right)^k$$
- **Optimal number of hash functions $k$:**
  $$k_{\text{opt}} = \frac{m}{n} \ln 2 \approx 0.693 \frac{m}{n}$$

### E. Cassandra Read Path
1. Check **Memtable** (and optional Row Cache).
2. For each relevant **SSTable**, check its **Bloom Filter** (skip if negative!).
3. Check Key Cache / Partition Summary → Partition Index → read matching column slices from SSTable.
4. Merge versions from Memtable + SSTables (highest timestamp wins; tombstones mask older writes).
5. Across replicas: coordinator checks consistency level $R$; runs **Read Repair** if replicas disagree (sends digest check to other replicas).

### F. Membership & Failure Detection
- **Gossip Protocol:** Every 1 second, each node exchanges state with 1–3 random peers (completely decentralized — no master!).
- **Phi ($\Phi$) Accrual Failure Detector:** Outputs a **continuous suspicion level $\Phi$** instead of a binary up/down heartbeat (adapts to network jitter).

### G. Tunable Consistency & Quorum Math ($N, R, W$)
- **$N$:** Replication factor (number of replicas storing each key).
- **$W$:** Write consistency level (number of replicas that must acknowledge a write).
- **$R$:** Read consistency level (number of replicas queried on a read).

$$\text{Strong Consistency (overlapping read/write quorums)} \iff \mathbf{R + W > N}$$
$$\text{Avoid Write–Write Conflicts} \iff \mathbf{W > \frac{N}{2}}$$

| Choice | Example ($N=3$) | Latency | Consistency |
| :--- | :---: | :--- | :--- |
| `ONE` | $R=1, W=1$ | Lowest | Eventual ($1+1 \le 3$) |
| `QUORUM` | $R=2, W=2$ | Medium | **Strong** ($2+2 = 4 > 3$) |
| `ALL` + `ONE` | $W=3, R=1$ | Fast reads, slow writes | **Strong** ($3+1 > 3$) |

---

## 4. Apache HBase Internals

Apache HBase is a **CP** wide-column store modeled on **Google Bigtable**, built on top of **HDFS** and coordinated by **Apache ZooKeeper**.

### Architecture: HMaster, RegionServer & ZooKeeper
```text
                  +-------------------+
                  | Apache ZooKeeper  |  (tracks hbase:meta location,
                  +---------+---------+   active HMaster, RegionServers)
                            |
                  +---------v---------+
                  |      HMaster      |  (DDL, region assignment, load balance;
                  +---------+---------+   NOT on the data read/write path!)
                            |
     +----------------------+----------------------+
     |                                             |
+----v--------------+                     +--------v----------+
|   RegionServer 1  |                     |   RegionServer 2  |
|  [Region A] [B]   |                     |  [Region C] [D]   |
|  WAL | MemStore   |                     |  WAL | MemStore   |
+----+--------------+                     +--------+----------+
     |                                             |
+----v---------------------------------------------v----------+
|                   HDFS (HFiles, 3x replicated)              |
+-------------------------------------------------------------+
```
- **HMaster:** Manages cluster metadata, table creation, region assignment, load balancing, and failover. **Clients read/write directly to RegionServers** (HMaster is NOT in the data path!).
- **RegionServer:** Serves horizontal row-key ranges called **Regions**. Each region holds one **Store** per Column Family, containing a **MemStore** (in RAM) + immutable **HFiles** (in HDFS) + shared **WAL (Write-Ahead Log)**.
- **Data Model:** Sorted 4D map: `(RowKey, ColumnFamily:ColumnQualifier, Timestamp) -> Value`.

### HBase Key Mechanisms (NPTEL Syllabus)
- **Auto-Sharding (Region Splitting):** When a Region grows beyond a threshold size, its RegionServer **automatically splits** it into two daughter regions and assigns half elsewhere.
- **Cross-DC Replication:** Asynchronous WAL-based replication across clusters (Master–Slave, Master–Master, or Cyclic).
- **Bloom Filters:** Optional per-HFile row or row+col Bloom filters skip unnecessary HDFS block reads.
- **Fold, Store, and Shift (Data Model Mapping):** Concept used to map hierarchical/multi-dimensional data into Bigtable/HBase's sparse sorted column-family tables:
  - **Fold:** Combine hierarchical/nested attributes into composite keys or column qualifiers.
  - **Store:** Persist grouped data efficiently inside immutable column-family HFiles with timestamps.
  - **Shift:** Re-index / pivot row keys or copy rows across regions/tables for different query access patterns.

### Cassandra vs. HBase Summary
| Feature | Apache Cassandra | Apache HBase |
| :--- | :--- | :--- |
| CAP leaning | **AP** (tunable to CP via $R+W>N$) | **CP** (single RegionServer owns each row) |
| Architecture | **Masterless P2P ring** | Master–Slave (**HMaster + RegionServers**) |
| Storage | Local disks (SSTables) | **HDFS** (HFiles) |
| Coordination | Built-in **Gossip** | External **ZooKeeper** |
| Failure detection | $\Phi$-accrual detector | ZooKeeper ephemeral znodes |

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **CAP Theorem:** Under partition (`P`), **Cassandra defaults to AP** (tunable consistency), while **HBase is CP**.
> 2. **Bloom Filter:** **Zero false negatives** (if negative, key is *definitely* absent). *Can* produce false positives!
> 3. **Cassandra Deletes:** Uses **tombstones** (not immediate in-place deletion) because SSTables are immutable.
> 4. **Quorum Formula:** Strong consistency requires **$R + W > N$** (strictly greater than, NOT $\ge$!).
> 5. **HMaster Role:** HMaster is **NOT** in the client read/write data path; clients look up `hbase:meta` (via ZooKeeper) and talk directly to **RegionServers**.
> 6. **Cassandra Failure Detector:** Uses **Phi ($\Phi$) Accrual Failure Detector**, which outputs a *continuous* suspicion level rather than binary up/down.

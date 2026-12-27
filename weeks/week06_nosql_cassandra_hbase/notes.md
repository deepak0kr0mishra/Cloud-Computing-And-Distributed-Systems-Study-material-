# Week 6: Cloud Storage — Key-Value Stores / NoSQL (Cassandra & HBase)

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Key-Value/NoSQL Abstraction, ACID vs BASE, CAP & PACELC Theorems, Eventual Consistency, Apache Cassandra (data placement, consistent hashing, vnodes, snitches, write path, CommitLog/Memtable/SSTable, Bloom filter, compaction, tombstones/deletes, hinted handoff, read path, read repair, Merkle trees, gossip & $\Phi$-accrual detector, tunable consistency $R+W>N$), Apache HBase (architecture, HMaster/RegionServer/ZooKeeper, data model, storage hierarchy, auto-sharding, cross-DC replication, Bloom filters, fold/store/shift).

---

## 1. Key-Value Abstraction, NoSQL & ACID vs. BASE

Relational databases (RDBMS) enforce strict **ACID** transactions, fixed schemas, and expensive multi-table joins — great for single-node banking, painful for web-scale horizontal sharding across thousands of cheap servers.

### NoSQL Taxonomy
| Category | Data Abstraction | Strengths | Examples |
| :--- | :--- | :--- | :--- |
| **Key-Value Store** | `key -> opaque blob` | Ultra-fast O(1) point lookups | Redis, Amazon DynamoDB, Riak |
| **Wide-Column Store** | Sparse sorted map `(row, cf:col, ts) -> val` | Massive write throughput, horizontal range/key scale | **Apache Cassandra, Apache HBase, Google Bigtable** |
| **Document Store** | Semi-structured JSON / BSON docs | Flexible schema, nested objects | MongoDB, CouchDB |
| **Graph Store** | Vertices + typed edges | Fast multi-hop traversals | Neo4j, JanusGraph |

### ACID vs. BASE
- **ACID (RDBMS):** **A**tomicity, **C**onsistency, **I**solation, **D**urability.
- **BASE (NoSQL / AP Systems):**
  - **B**asically **A**vailable: System responds even during partial node failures (may return stale data).
  - **S**oft state: Replicas may change over time without new client input (due to eventual background convergence / gossip).
  - **E**ventual consistency: If no new updates happen, all replicas eventually converge to the same value.

---

## 2. CAP Theorem, PACELC & Consistency Spectrum

### CAP Theorem (Brewer 2000; Proven by Gilbert & Lynch, 2002)
In any **asynchronous networked** distributed data store, you can simultaneously guarantee **at most TWO** of:
- **C — Consistency (Linearizability):** Every read returns the most recent completed write (or an error).
- **A — Availability:** Every request received by a non-failing node receives a non-error response (no infinite wait!).
- **P — Partition Tolerance:** The system keeps working despite arbitrary network partitions dropping/delaying messages between nodes.

**Proof Intuition:** Suppose a network partition splits node `N1` and `N2`. A client writes `x = 2` to `N1` (cannot reach `N2`). Another client now reads `x` from `N2`:
- If `N2` returns old `x = 1` → violates **C** (Consistency) — **AP system!**
- If `N2` returns an error or waits forever → violates **A** (Availability) — **CP system!**

### PACELC Extension (Abadi, 2012)
CAP only applies *during* a partition! PACELC adds the normal-case trade-off:
> If **P**artition: choose **A** vs **C**. **E**lse (normal operation): choose **L**atency vs **C**onsistency.
- **Apache Cassandra:** **`PA / EL`** (Availability on partition; low Latency otherwise — tunable to `PC/EC` via `R + W > N`).
- **Apache HBase:** **`PC / EC`** (Consistency always — single RegionServer owns each row).

### Client-Centric Consistency Spectrum (Strongest → Weakest)
1. **Linearizability (Strict):** Single global real-time order of reads/writes.
2. **Sequential Consistency:** All nodes see operations in *some* shared order respecting each client's program order.
3. **Causal Consistency:** Causally related operations appear in the same order everywhere; concurrent writes may differ.
4. **Read-Your-Writes:** A client always sees its own previous writes.
5. **Monotonic Reads:** Once a client reads version `v2`, it never subsequently reads an older `v1`.
6. **Eventual Consistency:** Weakest — guarantees only convergence after writes stop.

---

## 3. Apache Cassandra — Complete Internals

Cassandra is a **masterless, peer-to-peer** wide-column store combining:
- **Amazon Dynamo:** consistent hashing ring, virtual nodes, gossip, quorum tuning (`N, R, W`), sloppy quorums & hinted handoff.
- **Google Bigtable:** column-family data model + LSM-tree storage engine (`CommitLog`, `Memtable`, immutable `SSTable`).

### A. Data Placement: Consistent Hashing, Virtual Nodes & Snitches
- **Token Ring:** Both node IDs and **partition keys** are hashed onto a circular ring (default `Murmur3Partitioner`: range `[-2^63, 2^63 - 1]`).
- **Replica Assignment:** Key `k` is placed on the **first node clockwise with token >= hash(k)**, then replicated on the next `N - 1` distinct physical nodes clockwise.
- **Virtual Nodes (vnodes):** Instead of 1 token per physical server (which causes uneven load and painful rebalancing!), each physical server owns **many random tokens (e.g., 256 vnodes)** scattered around the ring → smooth load distribution and **faster parallel repair/rebalancing**!
- **Replication Strategies:**
  - `SimpleStrategy`: Places replicas purely clockwise on the ring (ignores racks & DCs — dev/single-DC only).
  - `NetworkTopologyStrategy`: Places replicas across **multiple racks and data centers** (production standard — never puts two replicas on the same rack if avoidable!).
- **Snitches (Topology Awareness):** Tell Cassandra which rack and DC each node IP lives in, so coordinators route reads to the **lowest-latency / closest** replica:
  - `SimpleSnitch` (unaware of racks/DCs), `PropertyFileSnitch` (static config), `GossipingPropertyFileSnitch` (production standard — gossips rack/DC info!), `Ec2Snitch` (reads AWS AZ/Region).

### B. Cassandra Write Path (LSM-Tree — Zero Random Disk I/O!)
```text
Client Write (row_key, col, val, timestamp)
         |
         v
   Coordinator Node (ANY node in cluster!)
   Hashes partition key -> identifies N replica nodes
         |
   +-----+----------------------------+
   | (sent in parallel to N replicas) |
   v                                  v
[Replica Node]                  [If replica is DOWN]
 1. Append to CommitLog (disk)    Coordinator stores
    (sequential! durability!)     "Hinted Handoff" hint
 2. Insert into Memtable (RAM)    & replays when replica
    (sorted by partition/col)     comes back online!
 3. When Memtable hits threshold:
    Flush sequentially to disk
    --> Immutable SSTable!
        (Data.db + Index.db +
         Summary.db + Filter.db)
```
- **Why Writes Are Ultra-Fast:** Every write is strictly a **sequential append** to `CommitLog` + in-memory write to `Memtable` — **no read-before-write, no random disk seek!**
- **Wait condition:** Coordinator replies `SUCCESS` to client as soon as **`W`** replicas acknowledge.

### C. Deletes & Tombstones (`gc_grace_seconds`)
Because SSTables are **immutable**, Cassandra **cannot erase or overwrite bytes in place**!
- A `DELETE` inserts a special marker called a **tombstone** (with a timestamp).
- Tombstones **mask** older values during reads and are kept for **`gc_grace_seconds`** (default **10 days / 864,000 s**).
- **Why wait 10 days?! (Zombie Data Trap!):** If Replica B was offline when `DELETE` ran and wakes up *after* Replica A already purged the tombstone, anti-entropy repair would think B's old row is *new data* and **resurrect deleted data ("zombie data")**!

### D. Compaction Strategies
Periodically merges multiple immutable SSTables into one fresh SSTable — keeps only the **latest timestamp** per column, drops overwritten values, and purges tombstones older than `gc_grace_seconds`:
- **STCS (Size-Tiered Compaction Strategy):** Default; merges similarly sized SSTables. Best for **write-heavy** workloads (can spike temporary disk usage ~2×).
- **LCS (Leveled Compaction Strategy):** Organizes SSTables into fixed-size non-overlapping levels (like LevelDB/RocksDB). Best for **read-heavy** workloads (low read amplification & predictable space).
- **TWCS (Time-Window Compaction Strategy):** Groups SSTables by time window. Ideal for **time-series / TTL** data.

### E. Bloom Filters (Exact Math & Intuition!)
Every SSTable has an in-memory **Bloom filter** (`Filter.db`): a compact bit array of **$m$ bits** initialized to `0`, paired with **$k$ independent hash functions**.
- **Insert `key`:** Compute $k$ hash positions $h_1(k), \dots, h_k(k) \pmod m$ and set all $k$ bits to `1`.
- **Query `key`:** Check all $k$ positions.
  - If **ANY bit is `0`** → key is **100% DEFINITELY NOT in this SSTable** (**Zero false negatives!** Skips disk I/O completely!).
  - If **ALL bits are `1`** → key is **MAYBE present** (could be a **false positive** from hash collisions → check SSTable index on disk).

**Exact Formulas (MEMORIZE!):**
- Probability of a false positive after inserting $n$ keys:
  $$p \approx \left(1 - e^{-kn/m}\right)^k$$
- **Optimal number of hash functions** minimizing $p$:
  $$k_{\text{opt}} = \frac{m}{n} \ln 2 \approx 0.693 \frac{m}{n}$$

### F. Cassandra Read Path & Replica Repair
```text
Client Read -> Coordinator -> picks fastest replica for full DATA,
               sends lightweight DIGEST (hash) requests to remaining R-1 replicas
  |
  v
On each Replica:
  1. Check Memtable (RAM) + optional Row Cache
  2. For each SSTable: check Bloom Filter (Filter.db) -> SKIP if negative!
  3. Check Key Cache -> Partition Summary -> Partition Index -> read Data.db
  4. Merge column versions from Memtable + SSTables (highest timestamp wins;
     tombstones suppress older writes)
  |
  v
On Coordinator:
  - Compare hashes from R replicas:
    * Match    -> return data to client!
    * Mismatch -> READ REPAIR (fetch full data from all R, pick latest ts,
                  return winner, asynchronously repair stale replicas!)
```
- **Background Anti-Entropy Repair:** Periodically compares **Merkle Trees** (hash trees of key ranges) across replicas to find and sync divergent data even for *cold* keys that are rarely read!

### G. Decentralized Membership & Failure Detection
- **Gossip Protocol:** No master! Every **1 second**, each node exchanges cluster state (heartbeats, generations, versions, schema, tokens) with 1–3 random peers → spreads across the cluster in **$O(\log N)$ rounds**.
- **Phi ($\Phi$) Accrual Failure Detector:** Instead of a rigid binary timeout (`UP` / `DEAD`), tracks the distribution of heartbeat inter-arrival times and outputs a **continuous suspicion level $\Phi$**:
  $$\Phi = -\log_{10}\left(P_{\text{later}}(t_{\text{now}} - t_{\text{last}})\right)$$
  Higher $\Phi$ = higher probability the node actually crashed (adapts automatically to network jitter!). Default threshold `phi_convict_threshold = 8`.

### H. Tunable Consistency & Quorum Math (`N, R, W`)
- **`N`:** Replication factor (number of nodes storing each key).
- **`W`:** Write consistency level (replicas that must ACK a write).
- **`R`:** Read consistency level (replicas queried on a read).

$$\text{Strong Consistency (overlapping read/write quorums)} \iff \mathbf{R + W > N}$$
$$\text{Avoid Write-Write Conflicts} \iff \mathbf{W > \frac{N}{2}}$$

| Consistency Level | Definition | Example (`N=3`) | Strong w/ same Read/Write? |
| :--- | :--- | :---: | :---: |
| **`ANY`** | Even a coordinator **hint** counts as success (writes only) | Highest write availability | No |
| **`ONE`** | Wait for 1 replica | `R=1, W=1` (`1+1=2 <= 3`) | No (Eventual) |
| **`QUORUM`** | Majority `floor(N/2) + 1` | `R=2, W=2` (`2+2=4 > 3`) | **YES (Strong)** |
| **`LOCAL_QUORUM`** | Majority within local DC only | Low cross-DC latency | Strong within DC |
| **`EACH_QUORUM`** | Majority in **every** DC (writes) | Cross-DC strong write | Strong multi-DC |
| **`ALL`** | Every replica must respond | `W=3, R=1` (`3+1=4 > 3`) | **YES** (lowest availability!) |

---

## 4. Apache HBase — Complete Internals

Apache HBase is a **CP** wide-column database modeled directly on **Google Bigtable**, running atop **HDFS** (durable replicated storage) and **Apache ZooKeeper** (coordination & leader election).

### Data Model
- Sparse, distributed, persistent **multidimensional sorted map**:
  `Table -> (RowKey, ColumnFamily:ColumnQualifier, 64-bit Timestamp) -> Value`
- Rows are stored **lexicographically sorted by `RowKey`** (enables fast range scans!).
- **Column Families (CF)** must be declared at table creation (stored together on disk); **Column Qualifiers** are dynamic/schema-less per row!
- Multiple **timestamped versions** of each cell are retained (default 1 in modern HBase, configurable `VERSIONS` + `TTL`).

### Architecture: HMaster, RegionServer & ZooKeeper
```text
                   +------------------------+
                   |    Apache ZooKeeper    |  (active HMaster, live RegionServers,
                   +-----------+------------+   location of hbase:meta table!)
                               |
                   +-----------v------------+
                   |        HMaster         |  (DDL, region assignment, splitting,
                   +-----------+------------+   load balance — NOT on data path!)
                               |
       +-----------------------+-----------------------+
       |                                               |
+------v----------------+                     +--------v--------------+
|    RegionServer 1     |                     |    RegionServer 2     |
|  [Region A] [Region B]|                     |  [Region C] [Region D]|
|  Shared WAL (HLog)    |                     |  Shared WAL (HLog)    |
|  Per CF Store:        |                     |  Per CF Store:        |
|   MemStore + BlockCache                     |   MemStore + BlockCache
+------+----------------+                     +--------+--------------+
       |                                               |
+------v-----------------------------------------------v--------------+
|                HDFS (Immutable HFiles, 3x replicated)               |
+---------------------------------------------------------------------+
```
- **Client Read/Write Path (Exam Favorite!):** Client asks **ZooKeeper** where **`hbase:meta`** lives → caches `RowKey range -> RegionServer` → talks **DIRECTLY to the RegionServer**! (**HMaster is NOT on the data path!**)
- **RegionServer Storage Hierarchy:**
  - Each table is split horizontally into contiguous RowKey ranges called **Regions**.
  - Each Region has one **Store** per **Column Family**.
  - Each Store holds **1 `MemStore`** (RAM) + **multiple immutable `HFiles`** (stored on HDFS).
  - All Regions on a RegionServer share one **Write-Ahead Log (`WAL` / `HLog`)** for crash recovery!
  - **BlockCache** (in RAM) caches hot HDFS data blocks for fast reads.

### Key HBase Features (NPTEL Syllabus)
1. **Auto-Sharding (Region Splitting):** When a Region's HFile size crosses a threshold, the RegionServer **automatically splits** it into two daughter Regions at a midpoint RowKey; HMaster balances them across servers. *(Warning: monotonic RowKeys like raw timestamps cause **RegionServer hotspotting** — fix with **salting, hashing, or key reversal**!)*
2. **Compactions:** **Minor Compaction** merges a few small HFiles; **Major Compaction** merges *all* HFiles in a Store, purging deleted/expired cells (tombstones!).
3. **Cross-DC Replication:** Asynchronous replication by tailing and shipping **WAL edits** across clusters in **Master–Slave**, **Master–Master**, or **Cyclic** topologies.
4. **Per-HFile Bloom Filters:** Configurable per Column Family as **`NONE`**, **`ROW`** (skip HFile if RowKey absent), or **`ROWCOL`** (skip if `RowKey + Qualifier` absent).
5. **Fold, Store, and Shift (Data Model Mapping Pattern):**
   - **Fold:** Flatten hierarchical or multi-attribute records into composite RowKeys or `ColumnFamily:Qualifier` columns.
   - **Store:** Persist grouped column-family values efficiently into immutable sorted timestamped **HFiles** on HDFS.
   - **Shift:** Re-key / pivot or copy rows into secondary index tables to satisfy different query access patterns without expensive relational JOINs.

### Master Comparison: Apache Cassandra vs. Apache HBase
| Dimension | Apache Cassandra | Apache HBase |
| :--- | :--- | :--- |
| **Heritage** | Dynamo + Bigtable | Bigtable |
| **CAP / PACELC** | **AP** (`PA/EL`, tunable to CP) | **CP** (`PC/EC`) |
| **Architecture** | **Masterless P2P ring** | **Master–Slave** (`HMaster` + `RegionServers`) |
| **Storage layer** | Local disks (`SSTables`) | **HDFS** (`HFiles`) |
| **Coordination** | Built-in **Gossip** | External **Apache ZooKeeper** |
| **Failure detector** | $\Phi$-accrual (continuous) | ZooKeeper ephemeral znodes |
| **Query strength** | Fast writes, partition-key lookups | Strong row consistency, sorted **range scans** |
| **Delete mechanism** | Tombstones + `gc_grace_seconds` | Delete markers purged in Major Compaction |

---

## 5. Worked Numerical Examples

### Numerical 1: Quorum Math (`N, R, W`)
With replication factor **`N = 5`**:
- If `W = 2`: minimum `R` for strong consistency = `5 - 2 + 1 = 4` (`4 + 2 = 6 > 5`).
- If `W = 3, R = 3`: `3 + 3 = 6 > 5` (strong!) **AND** `W = 3 > 5/2 = 2.5` (no write–write conflicts!).
- Tolerates `N - W = 2` failed replicas on writes and `N - R = 2` on reads.

### Numerical 2: Bloom Filter Optimal `k` & False-Positive Rate
A Bloom filter has **`m = 1,000` bits** and stores **`n = 100` keys** (10 bits/key).
- Optimal hash count: $k_{\text{opt}} = \frac{1000}{100} \ln 2 = 10 \times 0.693 = 6.93 \approx \mathbf{7}$.
- False-positive rate at $k = 7$:
  $$p \approx \left(1 - e^{-7 \times 100 / 1000}\right)^7 = \left(1 - e^{-0.7}\right)^7 = (1 - 0.4966)^7 = (0.5034)^7 \approx \mathbf{0.0082\ (0.82\%)}$$

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **CAP Choice:** During partition (`P`), **Cassandra defaults to AP** (tunable via `R+W>N`); **HBase is CP**.
> 2. **Strict Quorum Inequality:** Strong consistency requires **`R + W > N`** (*strictly* greater than, NOT $\ge$!).
> 3. **Bloom Filter Errors:** **Zero false negatives** guaranteed; *false positives* are possible.
> 4. **Cassandra Tombstones:** SSTables are immutable, so deletes write tombstones; purging them before `gc_grace_seconds` risks **zombie data resurrection**.
> 5. **$\Phi$-Accrual Failure Detector:** Outputs a **continuous** suspicion level $\Phi$ (NOT a binary up/down flag!).
> 6. **HMaster Role:** HMaster is **NOT** in the client read/write data path; clients discover `hbase:meta` via ZooKeeper and talk directly to **RegionServers**.
> 7. **HBase RowKey Hotspotting:** Sequential timestamps hammer a single RegionServer; fix with **salting/hashing/reversing**.

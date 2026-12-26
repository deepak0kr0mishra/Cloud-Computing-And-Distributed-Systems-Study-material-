# Week 6 Cheatsheet — NoSQL: Apache Cassandra & HBase

## CAP Theorem & Quorum Math
- **CAP:** Under partition **P**, pick **CP** (HBase, ZooKeeper) or **AP** (Cassandra default, Dynamo).
- **Strong Consistency Quorum:** **`R + W > N`** (strictly greater!).
  - Write–write conflict avoidance: `W > N/2`.
  - Read latency $\propto R$; Write latency $\propto W$.

## Bloom Filter Formulas
- **Guarantee:** **0 false negatives**; possible false positives.
- False-positive rate: $p \approx \left(1 - e^{-kn/m}\right)^k$.
- Optimal hash functions: $k_{\text{opt}} = \frac{m}{n}\ln 2 \approx 0.693 \frac{m}{n}$.

## Apache Cassandra (Masterless P2P, Dynamo + Bigtable)
- **Data placement:** Consistent Hashing ring + **vnodes** + **Snitches** (rack/DC awareness).
- **Write path:** `CommitLog` (disk append) → `Memtable` (RAM) → flush to immutable **`SSTable`**.
- **Delete:** Writes a **tombstone** (kept for `gc_grace_seconds`, purged during **compaction**).
- **Read path:** Memtable → **Bloom Filter** → Index → SSTable → Merge latest timestamp (Read Repair across replicas).
- **Membership:** **Gossip** protocol + **$\Phi$-accrual failure detector** (continuous suspicion score).

## Apache HBase (CP, Master–Slave over HDFS + ZooKeeper)
- **HMaster:** Metadata/assignment/balancing (*NOT* on read/write data path!).
- **RegionServer:** Owns horizontal row-key **Regions**; `WAL` → `MemStore` → immutable `HFile` on HDFS.
- **Features:** Auto-sharding (region splits), async cross-DC WAL replication, per-HFile Bloom filters, **Fold / Store / Shift**.

# Week 6 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** According to the **CAP Theorem**, during a network partition (**P**), a distributed data store must choose between:
- (A) Consistency and Availability
- (B) Durability and Atomicity
- (C) Latency and Throughput
- (D) Replication and Sharding

**Q2.** *(Numerical)* In Apache Cassandra with replication factor **`N = 5`**, if the write consistency level is **`W = 2`**, what is the **minimum** read consistency level **`R`** needed to guarantee strong consistency (quorum overlap)?
- (A) `R = 2`
- (B) `R = 3`
- (C) `R = 4`
- (D) `R = 5`

**Q3.** Consider the following two statements about **Bloom Filters** in Cassandra:  
- **Statement 1:** A Bloom filter can produce false positives.  
- **Statement 2:** A Bloom filter can produce false negatives.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q4.** What is the exact order of steps during a **write** operation in Apache Cassandra?
- (A) Random update in SSTable → CommitLog → Memtable
- (B) Append to CommitLog → Insert into Memtable → Periodically flush to immutable SSTable
- (C) Delete old SSTable → Write directly to HDFS → Notify HMaster
- (D) Broadcast to ZooKeeper → Wait for Bloom filter rebuild

**Q5.** Why does Apache Cassandra implement `DELETE` operations using **tombstones** instead of erasing rows directly from disk?
- (A) Because SSTables are **immutable** on disk
- (B) Because Memtables are read-only
- (C) Because consistent hashing prohibits deleting keys
- (D) Because Bloom filters store all row values

**Q6.** Which Cassandra component determines which **data center and rack** a node belongs to so replicas are spread safely across failure domains?
- (A) Compactor
- (B) Snitch
- (C) Tombstone
- (D) RegionServer

**Q7.** What type of output does Cassandra's **Phi ($\Phi$) Accrual Failure Detector** produce?
- (A) A binary `ALIVE` or `DEAD` flag
- (B) A continuous suspicion level ($\Phi$) representing the likelihood a node has failed
- (C) A cryptographic SHA-256 certificate
- (D) A floating-point CPU temperature

**Q8.** During **compaction** in Cassandra, what happens to multiple immutable SSTables?
- (A) They are split into smaller HFiles on HDFS
- (B) They are merged into a new SSTable, retaining only the latest timestamped values and dropping expired tombstones
- (C) They are copied into the client's RAM permanently
- (D) They are deleted without preserving any data

**Q9.** Which system is **masterless peer-to-peer** versus **master-slave over HDFS + ZooKeeper**?
- (A) Cassandra = Masterless P2P | HBase = Master–Slave (HMaster + RegionServers)
- (B) Cassandra = Master–Slave | HBase = Masterless P2P
- (C) Both are masterless P2P
- (D) Both depend on HDFS and HMaster

**Q10.** In **Apache HBase**, how do clients normally perform row reads and writes?
- (A) Every read and write flows through HMaster as a proxy
- (B) Clients locate the responsible RegionServer (via ZooKeeper / `hbase:meta`) and communicate **directly** with the RegionServer
- (C) Clients write directly to local SSTables bypassing RegionServers
- (D) Clients send SQL JOINs to ZooKeeper

**Q11.** *(Numerical)* A Bloom filter uses **`m = 800`** bits and stores **`n = 100`** keys. What is the **optimal number of hash functions ($k_{\text{opt}}$)**?
- (A) `2`
- (B) `4`
- (C) `6` (approx `5.54`)
- (D) `12`

**Q12.** What is the purpose of **virtual nodes (vnodes)** on Cassandra's consistent hashing ring?
- (A) To replace TCP with UDP
- (B) To assign multiple random token ranges to each physical server for better load balance and faster rebalancing
- (C) To eliminate the need for replication factor $N$
- (D) To allow HBase HFiles to run inside Cassandra

**Q13.** Which Cassandra replication strategy is recommended for **multi-DC, rack-aware** production deployments?
- (A) `SimpleStrategy`
- (B) `NetworkTopologyStrategy`
- (C) `RoundRobinStrategy`
- (D) `SingleNodeStrategy`

**Q14.** In **Apache HBase**, what happens automatically when a **Region** grows larger than its configured maximum size?
- (A) Old rows are silently discarded
- (B) The RegionServer **auto-shards (splits)** the region into two daughter regions
- (C) The table converts into a Cassandra Memtable
- (D) HMaster shuts down the cluster

**Q15.** With `N = 3, R = 1, W = 1` in Cassandra, what consistency level is guaranteed?
- (A) Strong consistency (linearizability)
- (B) Eventual consistency (because `R + W = 2 ≤ 3`)
- (C) Strict serializability
- (D) Byzantine fault tolerance

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(A)** During a network partition (`P`), a distributed store must choose between Consistency (`C`) and Availability (`A`).
2. **(C)** Strong consistency requires `R + W > N`, so `R + 2 > 5` → minimum `R = 4`.
3. **(C)** Bloom filters guarantee **zero false negatives** (if absent, definitely absent) but can have **false positives**.
4. **(B)** Cassandra appends to `CommitLog` (durability) and writes to `Memtable` (RAM), later flushing sequentially to immutable `SSTables`.
5. **(A)** SSTables are immutable, so deletes write tombstone markers that suppress older versions until compaction purges them after `gc_grace_seconds`.
6. **(B)** **Snitches** map node IPs to racks and data centers for topology-aware replication and routing.
7. **(B)** $\Phi$-accrual outputs a *continuous* suspicion metric rather than a rigid binary alive/dead state.
8. **(B)** Compaction merges SSTables, keeps the newest value per column, and drops tombstones older than `gc_grace_seconds`.
9. **(A)** Cassandra uses a masterless Dynamo-style P2P ring with Gossip; HBase uses HMaster + RegionServers over HDFS + ZooKeeper.
10. **(B)** HMaster is *not* on the data path; clients talk directly to the RegionServer owning the target row key range.
11. **(C)** $k_{\text{opt}} = \frac{m}{n}\ln 2 = \frac{800}{100} \times 0.693 = 5.54 \approx 6$.
12. **(B)** Vnodes spread each server's data evenly around the hash ring, preventing hotspots and speeding recovery.
13. **(B)** `NetworkTopologyStrategy` is DC- and rack-aware; `SimpleStrategy` ignores racks/DCs.
14. **(B)** HBase provides **auto-sharding** by splitting oversized Regions into two balanced daughter Regions.
15. **(B)** Since `R + W = 1 + 1 = 2` is NOT greater than `N = 3`, read/write sets may not overlap → eventual consistency only.

</details>

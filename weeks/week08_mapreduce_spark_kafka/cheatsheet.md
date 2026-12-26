# Week 8 Cheatsheet — MapReduce, Spark & Kafka

## MapReduce
- **Flow:** `Input Splits → Map → [Combiner] → Partition(hash mod R) → Shuffle & Sort → Reduce → HDFS`.
- **Combiner:** Must be **commutative + associative** (`sum` OK, naive `avg` NOT OK).
- **Fault Tolerance:**
  - **Map worker fails:** Re-run **completed & in-progress** maps (output on local disk).
  - **Reduce worker fails:** Re-run **only in-progress** reduces (output on HDFS/GFS).
  - **Stragglers:** Solved with **backup / speculative execution** tasks.

## Apache Spark & RDDs
- **RDD:** Immutable, partitioned, fault-tolerant via **Lineage DAG** (recomputes lost partitions without full replication).
- **Transformations (LAZY → RDD):** `map`, `filter`, `flatMap`, `union`, `reduceByKey`, `groupByKey`, `join`.
- **Actions (EAGER → Driver/Disk):** `count`, `collect`, `take`, `first`, `reduce`, `saveAsTextFile`.
- **Narrow vs. Wide:**
  - **Narrow:** 1 parent partition → $\le 1$ child partition (**no shuffle**).
  - **Wide:** Multiple parent → child (**shuffle**, creates **stage boundary**).
- **Prefer `reduceByKey` over `groupByKey`** (combines locally before shuffle).
- **GraphX:** Property Graph on RDDs, **vertex-cut** partitioning, `aggregateMessages` / Pregel API.

## Apache Kafka
- **Model:** Distributed, immutable, append-only commit log unifying **Queue** (within same consumer group) & **Pub-Sub** (across consumer groups).
- **Ordering:** Guaranteed **ONLY within a single partition**.
- **Offsets:** Managed/pulled by consumers → supports **replay**.
- **Max parallelism in 1 consumer group:** Equals the number of **partitions**.
- **Replication:** 1 **Leader** (all reads/writes) + Follower **ISRs** (In-Sync Replicas).

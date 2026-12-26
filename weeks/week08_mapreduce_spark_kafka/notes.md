# Week 8: Cloud Applications — MapReduce, Apache Spark & Apache Kafka

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** MapReduce (paradigm, programming model, scheduling, fault tolerance, traces), Apache Spark (RDDs, transformations vs actions, lineage, PageRank, GraphX API & working), Apache Kafka (use cases, data model, architecture, brokers, partitions, messaging systems).

---

## 1. MapReduce (Google, OSDI 2004)

**Core Paradigm:** Move computation to the data for batch processing of petabyte-scale datasets across commodity clusters while hiding distribution, fault tolerance, and load balancing from the programmer.

### Programming Model
```text
Input Splits --> [MAP] --> (local) Combiner --> Shuffle & Sort --> [REDUCE] --> Output (HDFS)
 (k1, v1)    list(k2,v2)       (optional)       (k2, list(v2))     list(k3,v3)
```
- **Map:** `map(k1, v1) -> list(k2, v2)` — processes each input split independently in parallel.
- **Combiner (optional):** Local "mini-reducer" run on each mapper node to shrink network shuffle traffic. *Must be commutative AND associative* (e.g., `sum` OK; `average` NOT OK directly unless emitting `(sum, count)`!).
- **Partitioner:** `hash(k2) mod R` sends all identical intermediate keys to the **same** Reducer.
- **Shuffle & Sort:** All intermediate values for the same key `k2` are grouped and sorted by key before Reduce begins (barrier: **no reducer starts until ALL mappers finish**!).
- **Reduce:** `reduce(k2, list(v2)) -> list(k3, v3)` — aggregates values per key and writes final output to durable storage (HDFS/GFS).

### Scheduling & Fault Tolerance
- **Data Locality:** Master schedules Map tasks on the same node (or rack) holding the input split in GFS/HDFS.
- **Worker Failure:**
  - **Failed Map worker:** Re-execute *completed and in-progress* map tasks (because map outputs live on the failed worker's **local disk**!).
  - **Failed Reduce worker:** Re-execute only *in-progress* reduce tasks (because completed reduce outputs live on **replicated GFS/HDFS**!).
- **Master Failure:** Abort job and restart from last checkpoint (rare single master).
- **Stragglers & Backup Tasks (Speculative Execution):** Near job completion, the master schedules **duplicate backup executions** of the remaining slow tasks — whichever finishes first wins!

### Classic NPTEL MapReduce Trace: Prime Divisors
Given input integers `[15, 21, 24, 30]`:
- **Map** emits `(p, num)` for every **prime factor `p`** of `num`:
  - `15` → `(3, 15), (5, 15)`
  - `21` → `(3, 21), (7, 21)`
  - `24` → `(2, 24), (3, 24)`
  - `30` → `(2, 30), (3, 30), (5, 30)`
- **Shuffle & Sort** groups by prime key `p`:
  - `2 -> [24, 30]`
  - `3 -> [15, 21, 24, 30]`
  - `5 -> [15, 30]`
  - `7 -> [21]`
- **Reduce** sums each list:
  - `(2, 54), (3, 90), (5, 45), (7, 21)`

---

## 2. Apache Spark & Resilient Distributed Datasets (RDDs)

**Why Spark replaced MapReduce for iterative workloads:** MapReduce writes intermediate results to **disk/HDFS between every stage** (slow for iterative ML and graph algorithms like PageRank). Spark keeps working sets **in memory (RAM)** across iterations (10–100× faster!).

### RDD (Resilient Distributed Dataset)
An **immutable, partitioned, fault-tolerant** collection of objects distributed across a cluster that can be operated on in parallel.
- **Fault Tolerance without Replication:** Spark uses **Lineage (DAG of deterministic transformations)**. If a partition is lost, Spark simply **recomputes only that lost partition** from its parent RDD!

### Transformations vs. Actions (LAZY EVALUATION!)
| Category | Execution | Returns | Examples |
| :--- | :--- | :--- | :--- |
| **Transformations** | **LAZY** (build DAG only; no compute yet!) | New **RDD** | `map`, `filter`, `flatMap`, `union`, `distinct`, `groupByKey`, `reduceByKey`, `join` |
| **Actions** | **EAGER** (triggers DAG execution!) | Value / Driver / Disk | `count`, `collect`, `first`, `take`, `reduce`, `saveAsTextFile` |

### Narrow vs. Wide Dependencies (CRITICAL FOR EXAMS!)
- **Narrow Dependency:** Each partition of the parent RDD is used by **at most 1** partition of the child RDD (e.g., `map`, `filter`, `union`). **NO network shuffle**; fast pipelining & local recovery!
- **Wide Dependency:** Multiple child partitions depend on the same parent partition (e.g., `groupByKey`, `reduceByKey`, `join`, `repartition`). Requires **expensive network shuffle** (defines **Stage boundaries** in Spark DAG!).

> **Optimization Tip:** Prefer **`reduceByKey`** over **`groupByKey`** — `reduceByKey` performs local combining on each mapper partition *before* shuffling across the network!

### Iterative PageRank in Spark
$$PR(u) = (1 - d) + d \sum_{v \in \text{In}(u)} \frac{PR(v)}{\text{outdegree}(v)}$$
(damping factor $d = 0.85$; or simplified variant without division by $N$). Spark caches the static graph links RDD in memory (`links.cache()`) so it is **not re-read from disk** on every iteration!

### Spark GraphX
Spark's distributed graph processing engine built directly on top of RDDs.
- **Abstraction:** **Property Graph** $G = (V, E)$ where vertices and edges both carry typed properties.
- **Storage:** **Vertex-cut** partitioning (splits high-degree vertices across machines to avoid skew in power-law graphs!).
- **Core Operators:** `mapVertices`, `mapEdges`, `subgraph`, **`aggregateMessages`** (message-passing Pregel API), built-in algorithms (`pageRank`, `connectedComponents`, `triangleCount`).

---

## 3. Apache Kafka (Distributed Event Streaming Platform)

High-throughput, durable, horizontally scalable **publish–subscribe commit log** built at LinkedIn.

### Messaging Models: Queuing vs. Pub-Sub
| Model | Consumer Behavior | Advantage |
| :--- | :--- | :--- |
| **Point-to-Point (Queue)** | Each message delivered to **one** consumer in the group | Scales processing throughput (load balancing) |
| **Publish–Subscribe (Topic)** | Each message broadcast to **all** subscribed consumer groups | Multiple independent downstream consumers |

**Kafka unifies BOTH** using **Consumer Groups**:
- **Within a single consumer group:** Each partition is consumed by **exactly one** consumer (queue semantics!).
- **Across different consumer groups:** Every group receives **all** messages independently (pub-sub semantics!).

### Kafka Architecture & Data Model
```text
Producers ---> [Broker 1: P0(L), P1(F)]   [Broker 2: P1(L), P2(F)]   [Broker 3: P2(L), P0(F)]
                     |
           Topic "logs" (ordered, immutable append-only log split into partitions P0, P1, P2)
           Each message inside a partition has a monotonic OFFSET: 0, 1, 2, 3, ...
                     |
           Consumer Group A: [C1 reads P0, P1]  [C2 reads P2]
           Consumer Group B: [C3 reads P0, P1, P2]  (independent offset!)
```
- **Topic:** Named logical feed/category of records.
- **Partition:** Ordered, immutable sequence of records; **unit of parallelism and ordering**.
  - **Key Exam Rule:** Ordering is guaranteed **only within a single partition**, *NOT* globally across all partitions of a topic!
- **Offset:** Sequential integer ID uniquely identifying each record within a partition; **consumers track their own offset** (pull model, allows replay!).
- **Broker:** Kafka server storing partitions on disk sequentially (zero-copy `sendfile` + OS page cache → blazing fast!).
- **Replication (`L`/`F`):** Each partition has 1 **Leader** (handles all reads/writes) and $R-1$ **Followers** (in-sync replicas, **ISR**).
- **Use Cases:** Log aggregation, clickstream/activity tracking, real-time stream processing, metrics/monitoring, event-driven microservices.

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **MapReduce Fault Recovery:** If a **Map** worker dies, *completed* map tasks must be **re-run** (outputs were on local disk). If a **Reduce** worker dies, *completed* reduce tasks do **NOT** re-run (outputs are on replicated HDFS/GFS).
> 2. **MapReduce Combiner:** Must be **associative & commutative** (`sum` works; naive `mean` fails!).
> 3. **Spark Lazy Evaluation:** Transformations (`map`, `filter`, `flatMap`, `reduceByKey`) are **lazy**; only Actions (`count`, `collect`, `reduce`, `saveAsTextFile`) trigger execution.
> 4. **Spark Narrow vs. Wide:** Narrow = no shuffle (`map`, `filter`). Wide = shuffle / stage boundary (`groupByKey`, `reduceByKey`, `join`).
> 5. **Kafka Ordering Guarantee:** Kafka guarantees message ordering **within a single partition**, *NOT* across an entire multi-partition topic.
> 6. **Kafka Consumer Group:** Two consumers in the *same* group cannot read the same partition simultaneously (max active consumers = # of partitions!).

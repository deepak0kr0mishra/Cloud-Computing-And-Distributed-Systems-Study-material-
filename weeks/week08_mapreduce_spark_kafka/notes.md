# Week 8: Cloud Applications — MapReduce, Apache Spark & Apache Kafka

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** MapReduce (Paradigm, Programming Model, Execution Flow, Combiner, Scheduling, Fault Tolerance, Speculative Execution, Traces), Apache Spark (RDDs, Lineage DAG, Transformations vs Actions, Narrow vs Wide Dependencies, Caching, PageRank, GraphX API & Vertex-Cut Partitioning), Apache Kafka (Messaging Models, Consumer Groups, Data Model, Brokers, Partitions, Offsets, Replication/ISR, Delivery Semantics, Use Cases).

---

## 1. MapReduce (Google, OSDI 2004)

**Core Paradigm:** Move computation to the data to process **petabyte-scale batch datasets** on commodity clusters while hiding parallelization, data distribution, fault tolerance, and load balancing inside the framework.

### Programming Model (Functional Primitives)
- **`map(k1, v1) -> list(k2, v2)`**: Processes one input split record independently and emits intermediate key–value pairs.
- **`combine(k2, list(v2)) -> list(k2, v2)`** *(Optional)*: Local mini-reducer run on each mapper node *before* network shuffle to slash bandwidth usage.
- **`partition(k2, R) -> 0 .. R-1`**: Usually **`hash(k2) mod R`** — guarantees **all** occurrences of the same intermediate key `k2` route to the **exact same Reducer**.
- **`reduce(k2, list(v2)) -> list(k3, v3)`**: Receives one key plus the grouped/sorted list of *all* its intermediate values, emits final output to HDFS/GFS.

### Complete 7-Step Execution Architecture
```text
Input Files (HDFS/GFS, 64/128 MB blocks)
   |
   v  (1) Split into M input splits
[Map Worker 1]   [Map Worker 2]   [Map Worker 3]   <-- (2) Data-local scheduling!
   |                |                |
   v  (3) Optional local Combiner + partition into R local-disk buckets
====== BARRIER: No Reducer starts until ALL Mappers finish! ======
   |                |                |
   +------- (4) Shuffle & Sort (HTTP pull + merge sort by key k2) -------+
                                     |
                        [Reduce Worker 1]  [Reduce Worker 2]
                                     |
                                     v  (5) Write final part-r-0000* to HDFS/GFS (3x replicated!)
```

### The Combiner Correctness Rule (EXAM FAVORITE!)
A Combiner may be executed **0, 1, or multiple times** by the framework! Therefore, a Combiner is safe **if and only if** the reduce operation is **BOTH associative AND commutative**:
- **Safe:** `sum`, `min`, `max`, `count`, set union.
- **UNSAFE directly:** **`average` (mean)**, `median`, `standard deviation`!  
  *(Counterexample: `avg([10, 20]) = 15`, `avg([30]) = 30` → `avg(15, 30) = 22.5 ≠ 20`! **Fix:** emit `(sum, count)` pairs so both components add associatively, and divide `total_sum / total_count` ONLY in the final Reducer!)*

### Scheduling & Fault Tolerance
- **Data Locality:** Master tries to schedule each Map task on: (1) the exact machine holding the HDFS/GFS block, else (2) a machine in the **same rack**, else (3) a remote rack.
- **Worker Failure Handling:**
  | Failed Worker | What Happens to **In-Progress** Tasks? | What Happens to **COMPLETED** Tasks? | Why? |
  | :--- | :--- | :--- | :--- |
  | **Map Worker** | Reset to `idle` & re-execute | **MUST BE RE-EXECUTED!** | Intermediate map outputs live on the failed worker's **local disk** (now inaccessible!) |
  | **Reduce Worker** | Reset to `idle` & re-execute | **NO re-execution needed!** | Completed reduce outputs live on **globally replicated HDFS/GFS**! |
- **Master Failure:** Single point of coordination; writes periodic checkpoints (typically aborts job and restarts if master dies).
- **Stragglers & Speculative Execution (Backup Tasks):** Near job completion, a slow machine ("straggler" with dying disk/network) delays the entire job. The Master launches **duplicate backup copies** of the remaining in-progress tasks on healthy machines — **whichever finishes first wins**, and the duplicate is killed!

### Classic NPTEL MapReduce Worked Traces

#### Trace 1: Prime-Divisor Sum (Input: `[15, 21, 24, 30]`)
- **Map:** For each integer $x$, emit `(p, x)` for every distinct prime factor $p \mid x$:
  - `15` → `(3, 15), (5, 15)`
  - `21` → `(3, 21), (7, 21)`
  - `24` → `(2, 24), (3, 24)`
  - `30` → `(2, 30), (3, 30), (5, 30)`
- **Shuffle & Sort (grouped by prime `p`):**
  - `2 -> [24, 30]` | `3 -> [15, 21, 24, 30]` | `5 -> [15, 30]` | `7 -> [21]`
- **Reduce (sum each list):**
  - **`(2, 54), (3, 90), (5, 45), (7, 21)`**

#### Trace 2: Word Count (Input: `"cloud spark"`, `"cloud kafka spark"`)
- **Map:** `("cloud",1), ("spark",1), ("cloud",1), ("kafka",1), ("spark",1)`
- **Shuffle & Sort:** `"cloud" -> [1, 1]`, `"kafka" -> [1]`, `"spark" -> [1, 1]`
- **Reduce:** **`("cloud", 2), ("kafka", 1), ("spark", 2)`**

---

## 2. Apache Spark & Resilient Distributed Datasets (RDDs)

**Why Spark Replaced MapReduce for Iterative Workloads:** MapReduce **writes intermediate state to HDFS/disk after every single job**, causing crippling disk/network I/O on iterative algorithms (PageRank, K-means, gradient descent) and interactive queries. Spark holds working datasets **in memory (RAM)** across iterations — **10–100× faster**!

### Architecture: Driver, Cluster Manager & Executors
- **Driver Program:** Runs `main()`, builds **`SparkContext` / `SparkSession`**, converts RDD transformations into a **DAG of Stages**, and schedules tasks.
- **Cluster Manager:** Allocates worker resources (`Standalone`, `YARN`, `Kubernetes`, `Mesos`).
- **Executors:** Long-lived worker JVMs storing cached RDD partitions in RAM/disk and executing tasks in parallel.

### RDD (Resilient Distributed Dataset)
An **immutable, partitioned, fault-tolerant** distributed collection of records. Internally, every RDD is defined by **5 properties**:
1. A list of **partitions** (atomic unit of parallelism).
2. A **compute function** for transforming each split.
3. A list of **dependencies** on parent RDDs (**Lineage DAG**).
4. Optional **partitioner** (e.g., `HashPartitioner` for key–value RDDs).
5. Optional **preferred locations** (data locality hints, e.g., HDFS block hosts).

### Fault Tolerance via Lineage DAG (Zero 3× Replication Overhead!)
Instead of replicating intermediate datasets 3× to disk between stages, Spark records the **exact deterministic recipe (lineage graph)** that created each RDD. If a worker crashes and loses partition `P3`, Spark simply **recomputes only `P3`** from its parent partitions! *(For very long iterative lineage chains, `.checkpoint()` truncates the lineage to HDFS.)*

### Transformations vs. Actions (Lazy Evaluation!)
| Category | Execution Timing | Return Type | Common Examples |
| :--- | :--- | :--- | :--- |
| **Transformations** | **LAZY** (only appends a node to the DAG; zero compute!) | New **RDD** | `map`, `filter`, `flatMap`, `union`, `distinct`, `sample`, `groupByKey`, `reduceByKey`, `aggregateByKey`, `join`, `repartition` |
| **Actions** | **EAGER** (triggers DAG execution & job scheduling!) | Value on Driver or written to storage | `count`, `collect`, `first`, `take(k)`, `reduce`, `foreach`, `saveAsTextFile` |

### Narrow vs. Wide Dependencies (STAGE BOUNDARIES!)
```text
   NARROW Dependency (No Shuffle)           WIDE Dependency (Network Shuffle!)
   [P0] ---> [C0]                           [P0] --\   /--> [C0]
   [P1] ---> [C1]                                   \ /
   [P2] ---> [C2]                           [P1] --- X ---> [C1]
   Examples: map, filter, union,            [P2] --/   \--> [C2]
             flatMap, mapValues             Examples: groupByKey, reduceByKey,
   (Pipelined in 1 Stage! Fast recovery!)             join, repartition, sortByKey
                                            (Creates a NEW STAGE boundary!)
```
- **Performance Rule:** Always prefer **`reduceByKey()`** over **`groupByKey()`**!
  - `groupByKey()` shuffles **EVERY raw `(k, v)` pair** across the network first, then aggregates.
  - `reduceByKey()` runs a **local combiner on each partition first**, drastically cutting network shuffle traffic and avoiding OOM crashes on skewed keys!

### Caching / Persistence Levels
Calling **`.cache()`** (shorthand for `MEMORY_ONLY`) or **`.persist(level)`** pins reused RDDs across iterations:
- `MEMORY_ONLY` (fastest; recomputes evicted partitions).
- `MEMORY_AND_DISK` (spills overflow partitions to local disk).
- `MEMORY_ONLY_SER` (serialized bytes — saves RAM, slight CPU cost).

### Iterative PageRank in Spark
$$PR(u) = (1 - d) + d \sum_{v \in \text{In}(u)} \frac{PR(v)}{\text{outdegree}(v)} \qquad (\text{typically } d = 0.85)$$
- **Key Spark Optimization:** Keep the static graph adjacency list `links = edges.groupByKey().partitionBy(...).cache()` **cached and co-partitioned in RAM**, so every iteration joins `links` with updated `ranks` **without** re-reading or re-shuffling the graph edges!

### Spark GraphX (Distributed Graph Analytics on RDDs)
Extends Spark with a **Property Graph** abstraction `G = (V, E)` where both vertices (`VertexRDD`) and edges (`EdgeRDD`) carry arbitrary typed attributes (plus `EdgeTriplet` view joining src/edge/dst).

- **Edge-Cut vs. Vertex-Cut Partitioning (CRITICAL!):**
  - **Edge-cut:** Assigns vertices to machines and cuts edges across machines → terrible skew on **power-law graphs** (social networks where celebrities have millions of edges!).
  - **Vertex-cut (GraphX default!):** Assigns **edges** to machines and **replicates high-degree vertices** across machines → balanced load and much less communication on natural graphs!
- **Core Operators:** `mapVertices`, `mapEdges`, `mapTriplets`, `subgraph`, **`aggregateMessages`** (vertex-centric message passing — implements **Pregel API**!).
- **Built-in GraphX Algorithms:** `pageRank`, `connectedComponents`, `stronglyConnectedComponents`, `triangleCount`.

---

## 3. Apache Kafka (Distributed Event Streaming Platform)

Originally built at **LinkedIn**, Kafka is a **distributed, durable, horizontally scalable, append-only commit log** engineered for high-throughput real-time event streaming (millions of msgs/sec).

### Unifying Two Classic Messaging Models
| Model | Behavior | Strength |
| :--- | :--- | :--- |
| **Point-to-Point (Queue)** | Each message goes to **exactly ONE** consumer in a group | Parallel load-balanced processing |
| **Publish–Subscribe (Topic)** | Each message goes to **ALL** subscribed consumers | Multiple independent downstream apps |

**How Kafka Does BOTH Simultaneously via Consumer Groups:**
- **Within the SAME Consumer Group:** Each partition is assigned to **exactly one** consumer → **Queue semantics** (parallel scaling!).
- **Across DIFFERENT Consumer Groups:** Every group independently reads *all* partitions with its **own offsets** → **Pub-Sub semantics**!

### Kafka Architecture & Core Concepts
```text
Producers ---> [Broker 1: P0(L), P1(F)]   [Broker 2: P1(L), P2(F)]   [Broker 3: P2(L), P0(F)]
                     |
   Topic "clicks" = ordered, immutable log split into Partitions P0, P1, P2
   Partition P0:  [ offset 0 | offset 1 | offset 2 | offset 3 | ... ]  (append-only!)
                     |
   Consumer Group A (analytics): [C1 reads P0, P1]  [C2 reads P2]   <-- max active = #partitions!
   Consumer Group B (billing):   [C3 reads P0, P1, P2]              <-- independent offset!
```
- **Topic:** Named logical stream/category of events.
- **Partition:** Ordered, immutable sequence of records on disk — the **fundamental unit of ordering, replication, and parallelism**.
  - **CRITICAL RULE:** Kafka guarantees strict message ordering **ONLY within a single partition**, *NEVER* globally across multiple partitions of a topic!
- **Offset:** Monotonically increasing 64-bit integer ID assigned to each record inside a partition. **Consumers pull records and track their own offsets** (enables **replaying old messages** from any offset!).
- **Consumer Group Parallelism Formula:**
  $$\text{Active consumers} = \min(|\text{consumers}|, |\text{partitions}|), \qquad \text{Idle consumers} = \max(0, |\text{consumers}| - |\text{partitions}|)$$
- **Broker:** A Kafka server storing partition replicas as segmented log files.
- **Leader & ISR (In-Sync Replicas):** Every partition has **1 Leader** (handles *all* producer writes and consumer reads) and $R - 1$ **Followers**. Followers actively replicating and caught up form the **ISR (In-Sync Replica)** set. *(Modern Kafka uses **KRaft** consensus instead of legacy Apache ZooKeeper for cluster metadata!)*

### Producer Routing, Acknowledgements & Delivery Semantics
- **Routing:** Message with `key = NULL` → round-robin/sticky batching. Message with `key != NULL` → `hash(key) mod num_partitions` (ensures all events for the same user/order land in the **same partition** and preserve order!).
- **Producer `acks` Settings:**
  - `acks = 0`: Fire-and-forget (fastest, may lose data).
  - `acks = 1`: Wait only for **Leader** write (balanced; loses data if leader dies before replication).
  - `acks = all` (`-1`): Wait for **ALL ISRs** to confirm (strongest durability!).
- **Three Delivery Semantics:** **At-most-once** (commit offset *before* processing — may drop), **At-least-once** (commit *after* processing — may duplicate), **Exactly-once** (idempotent producer + transactional commits).

### Why Kafka Is So Fast
1. **Sequential disk I/O:** Strictly append-only log writes (as fast as RAM on modern OS!).
2. **OS Page Cache:** Leverages Linux kernel page cache instead of bloated JVM heap objects (avoids GC pauses).
3. **Zero-Copy (`sendfile()`):** Streams bytes directly from page cache → NIC socket buffer without copying through user-space JVM memory!
4. **Batching & Compression:** Producers batch messages and compress with `gzip`, `snappy`, `lz4`, or `zstd`.

### Log Retention & Compaction
- **Time/Size Retention:** Deletes old log segments after e.g. `7 days` or `100 GB` (even if read or unread!).
- **Log Compaction:** Retains **at least the latest value for every unique key** (ideal for changelog/state recovery topics!).

### Classic Kafka Use Cases
Real-time log aggregation, website clickstream tracking, metrics & alerting pipelines, stream processing (with Spark Streaming / Flink), event-driven microservices, and database Change Data Capture (CDC).

---

## 4. Master Comparison: MapReduce vs. Spark vs. Kafka

| Feature | MapReduce (Hadoop) | Apache Spark | Apache Kafka |
| :--- | :--- | :--- | :--- |
| **Primary role** | Offline batch processing | Fast batch, iterative ML, graph, micro-batch | Distributed event streaming & durable log |
| **Intermediate state** | Written to **disk/HDFS** between jobs | Kept **in RAM** (RDDs) | Append-only **sequential disk log** + page cache |
| **Fault tolerance** | Re-run failed Map/Reduce tasks | **Lineage DAG** recomputation | Leader + **ISR replication** |
| **Relative speed** | Slower (disk I/O barrier) | **10–100× faster** for iterative jobs | Millions msgs/sec, ms latency |

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **MapReduce Failure Recovery:** Dead **Map** worker → re-run **completed AND in-progress** map tasks (local disk lost). Dead **Reduce** worker → re-run **only in-progress** reduces (completed outputs already on HDFS/GFS).
> 2. **MapReduce Combiner:** Must be **associative AND commutative** — naive `average` is **WRONG** as a combiner! (Emit `(sum, count)` instead.)
> 3. **Spark Lazy Evaluation:** Transformations (`map`, `filter`, `flatMap`, `reduceByKey`, `groupByKey`) are **lazy**; only Actions (`count`, `collect`, `reduce`, `saveAsTextFile`) trigger execution.
> 4. **Spark Narrow vs. Wide:** Narrow = no shuffle (`map`, `filter`). Wide = shuffle & **stage boundary** (`groupByKey`, `reduceByKey`, `join`). Prefer **`reduceByKey`** over `groupByKey`!
> 5. **Spark GraphX Partitioning:** Uses **vertex-cut** (replicates high-degree vertices across machines) for power-law graphs.
> 6. **Kafka Ordering Guarantee:** Guaranteed **STRICTLY within a single partition**, *NOT* across an entire multi-partition topic.
> 7. **Kafka Consumer Group:** Max active consumers in one group = number of partitions; extra consumers sit **idle**.
> 8. **Kafka Offsets:** Tracked by **consumers** (pull model), enabling message **replay**.

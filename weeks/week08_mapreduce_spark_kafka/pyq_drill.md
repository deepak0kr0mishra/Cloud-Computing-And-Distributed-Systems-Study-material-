# Week 8 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** In **MapReduce**, if a worker node fails **after completing** several Map tasks and one Reduce task, which tasks must the Master re-execute?
- (A) Only the in-progress Reduce task
- (B) **All completed Map tasks** from that node (local disk lost), plus the **in-progress** Reduce task (completed Reduce outputs are already in HDFS/GFS)
- (C) All Map and Reduce tasks of the entire job
- (D) No tasks need re-execution

**Q2.** How does Google's MapReduce mitigate the problem of **stragglers** (slow machines delaying job completion)?
- (A) Terminating the entire job immediately
- (B) Launching **backup (speculative execution)** copies of the remaining in-progress tasks
- (C) Removing the Shuffle phase
- (D) Switching from TCP to UDP

**Q3.** Which operation is **SAFE** to run directly as a MapReduce **Combiner**?
- (A) Arithmetic mean (`avg(values)`)
- (B) Median
- (C) Sum (`sum(values)`)
- (D) Standard deviation

**Q4.** *(Trace)* In the classic NPTEL **Prime-Divisor MapReduce** problem, the input list is `[6, 10, 15]`. What is the reduced output for prime key **`3`** and prime key **`5`**?
- (A) `(3, 21)` and `(5, 25)`
- (B) `(3, 15)` and `(5, 10)`
- (C) `(3, 2)` and `(5, 2)`
- (D) `(3, 6)` and `(5, 15)`

**Q5.** Consider the following two statements about **Apache Spark**:  
- **Statement 1:** Spark achieves fault tolerance primarily by replicating every intermediate RDD 3 times to HDFS after each transformation.  
- **Statement 2:** Spark records the **lineage DAG** of deterministic transformations to recompute lost partitions on demand.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q6.** Which of the following Spark operations is an **ACTION** (triggers eager execution) rather than a transformation?
- (A) `map()`
- (B) `filter()`
- (C) `reduceByKey()`
- (D) `collect()`

**Q7.** What distinguishes a **wide dependency** from a **narrow dependency** in Spark RDDs?
- (A) Narrow dependencies require a full network shuffle; wide dependencies do not
- (B) Wide dependencies require a **network shuffle** across partitions and define **stage boundaries**
- (C) Wide dependencies only run on single-core laptops
- (D) Narrow dependencies can never be pipelined

**Q8.** Why is `reduceByKey()` generally faster than `groupByKey()` in Apache Spark?
- (A) `reduceByKey()` skips creating RDDs
- (B) `reduceByKey()` performs **local combining** within each partition before shuffling data over the network
- (C) `groupByKey()` uses disk-only MapReduce internally
- (D) `reduceByKey()` ignores keys completely

**Q9.** What partitioning strategy does **Spark GraphX** use to handle high-degree vertices in power-law graphs?
- (A) Random row hashing
- (B) **Vertex-cut** partitioning
- (C) Single-machine master-only storage
- (D) Consistent token rings of size 160

**Q10.** In **Apache Kafka**, where is strict **message ordering** guaranteed?
- (A) Globally across all topics in the cluster
- (B) Globally across all partitions of a multi-partition topic
- (C) **Strictly within a single partition**
- (D) Only across different consumer groups

**Q11.** *(Numerical)* A Kafka topic has **`4` partitions**. A single consumer group starts **`6` consumer instances** subscribed to that topic. How many consumers will sit **idle**?
- (A) `0`
- (B) `2`
- (C) `4`
- (D) `6`

**Q12.** How does Apache Kafka support **both** point-to-point queuing and publish–subscribe broadcasting simultaneously?
- (A) Consumers in the **same** consumer group share partitions (queue); **different** consumer groups each read the full topic independently (pub-sub)
- (B) By deleting messages immediately upon the very first read
- (C) By storing every message inside ZooKeeper ephemeral znodes
- (D) By converting topics into Spark DataFrames

**Q13.** Who is responsible for tracking the **read offset** of messages in modern Apache Kafka?
- (A) The Producer
- (B) Each **Consumer / Consumer Group** (allowing message replay from any offset)
- (C) The physical network switch
- (D) The HDFS NameNode

**Q14.** Which MapReduce phase guarantees that **all values sharing the same intermediate key** arrive together at the same Reducer?
- (A) Input Split
- (B) Partition + Shuffle & Sort
- (C) Speculative Execution
- (D) Local Disk Formatting

**Q15.** In Spark **PageRank**, why should the static graph `links` RDD be cached in memory (`.cache()` / `.persist()`) before the iterative loop?
- (A) So the static graph edges are **not re-read/recomputed** from disk on every iteration
- (B) Because actions cannot run without caching
- (C) To automatically convert PageRank into Kafka topics
- (D) To disable lineage tracking

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(B)** Completed map outputs reside on the failed worker's *local disk* and must be re-run; completed reduce outputs are durable in HDFS/GFS.
2. **(B)** Backup (speculative) execution runs redundant copies of stragglers and accepts whichever finishes first.
3. **(C)** Combiners require **associative & commutative** functions; `sum` satisfies both, while naive `avg`, median, and stddev do not.
4. **(A)** `6 -> (2,6),(3,6)`; `10 -> (2,10),(5,10)`; `15 -> (3,15),(5,15)`. Summing: key `3` = `6+15 = 21`; key `5` = `10+15 = 25`.
5. **(D)** Spark avoids costly 3x HDFS writes between stages and recovers lost partitions by recomputing from the **lineage DAG**.
6. **(D)** `collect()` is an **action** that triggers DAG evaluation and returns data to the driver.
7. **(B)** Wide dependencies (`groupByKey`, `reduceByKey`, `join`) trigger network shuffles and create stage boundaries.
8. **(B)** `reduceByKey()` aggregates locally per partition before network shuffle, drastically reducing data transfer.
9. **(B)** GraphX uses **vertex-cut** partitioning to split edges of high-degree vertices across multiple workers.
10. **(C)** Kafka guarantees total order **only within a single partition** (via monotonically increasing offsets).
11. **(B)** Within one consumer group, at most 1 consumer can own each partition → 4 active, `6 - 4 = 2` idle consumers.
12. **(A)** Same group = load-balanced queue; different groups = independent pub-sub broadcasts.
13. **(B)** Kafka's pull model stores immutable logs while consumers track their own offsets, enabling replay.
14. **(B)** Partitioner (`hash(key) mod R`) + Shuffle & Sort route and group all identical keys to the same Reducer.
15. **(A)** Caching keeps the immutable graph adjacency list in RAM across PageRank iterations, avoiding repeated disk I/O.

</details>

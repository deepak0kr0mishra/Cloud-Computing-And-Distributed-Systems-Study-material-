# START HERE — The Absolute Beginner's Step-by-Step Guide to 100/100

> **First, relax.** You are NOT dumb. Distributed Systems just sounds scary because professors throw 20 fancy words at you in one slide.  
> Follow this checklist **top to bottom, one checkbox at a time.** Do NOT jump ahead. Do NOT read everything at once. Just do the next box.

---

## Step 0: Pick Your ONE Main File (30 Seconds)

You only ever need to open **one** PDF while studying:

- **Main PDF (open beside lectures & assignments):** [`book/CCDS_106104182_Master_Companion.pdf`](book/CCDS_106104182_Master_Companion.pdf) *(84 pages — has everything inside: notes, cheatsheets, lab commands, 120 practice questions, formula sheet, and the 50-question mock exam).*

If you just want a smaller file later:
- Quick revision only: [`book/CCDS_106104182_Cheatsheets.pdf`](book/CCDS_106104182_Cheatsheets.pdf)
- Only the 50-question mock test: [`book/CCDS_106104182_Mock_Exam_50Q.pdf`](book/CCDS_106104182_Mock_Exam_50Q.pdf)

*(Ignore `setup/docker-compose.yml` and `mininet_topology.py` completely unless you finish early and feel curious. You do NOT need Docker or Mininet to score 100/100!)*

---

## Your Exact Daily Routine (Use This for Every Single Week)

For **every week (Week 1 → Week 8)**, do these exact **4 simple steps**:

1. **Watch the NPTEL videos** for that week (1.25x or 1.5x speed is totally fine).
2. **Keep that week's `notes.md`** (or the matching pages in `Master_Companion.pdf`) open. Don't memorize every sentence — just highlight the **tables** and the red **"High-Yield Exam Traps"** box at the bottom.
3. **Run the Python lab** (copy-paste the 1 command below into your terminal). Watching the output print out makes the weird math click in 10 seconds.
4. **Close the notes and take `pyq_drill.md` (15 questions).**
   - Check the answers at the bottom.
   - Got less than **12 / 15**? Read the 1-line explanation for every wrong one, wait 10 minutes, and redo only the ones you missed.
5. **Next morning (5 minutes):** Read that week's **`cheatsheet.md`**. That locks it in your brain.

---

## The Exact Week-by-Week Path (Check Off Every Box!)

### Week 1 — Clouds, Virtual Machines & Sandpiper
*What it's really about:* Renting computers on the internet (IaaS/PaaS/SaaS), running fake computers inside real ones (VMs), and moving a busy VM to a chill server (**Sandpiper**).
- [ ] **Read:** [`weeks/week01_clouds_virtualization/notes.md`](weeks/week01_clouds_virtualization/notes.md)
  - *Don't leave Week 1 until you can solve:* Sandpiper Volume `V = 1/(1-cpu) × 1/(1-net) × 1/(1-mem)` *(remember: `50%` = `0.5`, NOT `50`!)*
- [ ] **Run lab:**
  ```bash
  python3 weeks/week01_clouds_virtualization/labs/sandpiper_hotspot_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week01_clouds_virtualization/pyq_drill.md`](weeks/week01_clouds_virtualization/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week01_clouds_virtualization/cheatsheet.md`](weeks/week01_clouds_virtualization/cheatsheet.md)

---

### Week 2 — Docker, Virtual Networks & SDN
*What it's really about:* Lighter fake computers (Docker containers), virtual network switches (OVS vs SR-IOV), and putting one smart brain in charge of dumb network switches (SDN / OpenFlow).
- [ ] **Read:** [`weeks/week02_network_sdn/notes.md`](weeks/week02_network_sdn/notes.md)
  - *Simple trick:* **Namespaces** = what a container can *see*. **cgroups** = how much CPU/RAM it can *use*.
- [ ] **Run lab (no root needed!):**
  ```bash
  python3 weeks/week02_network_sdn/labs/sdn_flow_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week02_network_sdn/pyq_drill.md`](weeks/week02_network_sdn/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week02_network_sdn/cheatsheet.md`](weeks/week02_network_sdn/cheatsheet.md)

---

### Week 3 — Picking a Boss (Leader Election) & ZooKeeper
*What it's really about:* How a bunch of computers pick ONE boss (**LCR, HS, Bully**) and how **ZooKeeper** keeps them organized using tiny files called **znodes**.
- [ ] **Read:** [`weeks/week03_leader_election_zookeeper/notes.md`](weeks/week03_leader_election_zookeeper/notes.md)
  - *Simple trick:* **LCR** = slow ring `O(n²)`. **HS** = smart two-way ring `O(n log n)`. **ZooKeeper watches** only ring **ONCE**!
- [ ] **Run lab:**
  ```bash
  python3 weeks/week03_leader_election_zookeeper/labs/leader_election_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week03_leader_election_zookeeper/pyq_drill.md`](weeks/week03_leader_election_zookeeper/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week03_leader_election_zookeeper/cheatsheet.md`](weeks/week03_leader_election_zookeeper/cheatsheet.md)

---

### Week 4 — Clocks, Screenshots (Snapshots) & Taking Turns (Mutex)
*What it's really about:* Every computer's watch is slightly wrong (Cristian/NTP/Berkeley), how to order events without a real clock (Lamport/Vector), taking a consistent photo of the whole system (Chandy–Lamport), and making sure only ONE computer touches a shared thing at a time (Mutex).
- [ ] **Read:** [`weeks/week04_clocks_snapshots_mutex/notes.md`](weeks/week04_clocks_snapshots_mutex/notes.md)
  - *Simple trick:* Only **Vector Clocks** tell you for sure who came first. **Lamport** can lie!
- [ ] **Run BOTH labs:**
  ```bash
  python3 weeks/week04_clocks_snapshots_mutex/labs/clocks_and_snapshots.py
  python3 weeks/week04_clocks_snapshots_mutex/labs/mutex_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week04_clocks_snapshots_mutex/pyq_drill.md`](weeks/week04_clocks_snapshots_mutex/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week04_clocks_snapshots_mutex/cheatsheet.md`](weeks/week04_clocks_snapshots_mutex/cheatsheet.md)

---

### Week 5 — Getting Everyone to Agree (Paxos, Liars & Crashes)
*What it's really about:* How servers agree on one answer even when messages disappear (**Paxos**) or some servers literally lie (**Byzantine**), plus saving progress so a crash doesn't erase everything (**Koo–Toueg**).
- [ ] **Read:** [`weeks/week05_consensus_paxos_recovery/notes.md`](weeks/week05_consensus_paxos_recovery/notes.md)
  - *Simple trick:* Crash faults need **`2f + 1`** servers. Lying (Byzantine) faults need **`3f + 1`** servers and **`f + 1`** rounds.
- [ ] **Run BOTH labs:**
  ```bash
  python3 weeks/week05_consensus_paxos_recovery/labs/paxos_sim.py
  python3 weeks/week05_consensus_paxos_recovery/labs/byzantine_check.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week05_consensus_paxos_recovery/pyq_drill.md`](weeks/week05_consensus_paxos_recovery/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week05_consensus_paxos_recovery/cheatsheet.md`](weeks/week05_consensus_paxos_recovery/cheatsheet.md)

---

### Week 6 — Giant Databases (Cassandra & HBase)
*What it's really about:* Storing terabytes across many cheap computers (NoSQL), checking if a key *might* exist without hitting disk (**Bloom Filter**), and making sure reads see the newest write (**`R + W > N`**).
- [ ] **Read:** [`weeks/week06_nosql_cassandra_hbase/notes.md`](weeks/week06_nosql_cassandra_hbase/notes.md)
  - *Simple trick:* **Bloom filter** can say "maybe yes" when it's no (false positive), **NEVER** says "no" when it's actually yes (zero false negatives!).
- [ ] **Run lab:**
  ```bash
  python3 weeks/week06_nosql_cassandra_hbase/labs/cassandra_internals_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week06_nosql_cassandra_hbase/pyq_drill.md`](weeks/week06_nosql_cassandra_hbase/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week06_nosql_cassandra_hbase/cheatsheet.md`](weeks/week06_nosql_cassandra_hbase/cheatsheet.md)

---

### Week 7 — Finding Files Without a Boss (P2P & DHTs)
*What it's really about:* How torrents (BitTorrent) and giant peer-to-peer rings (**Chord, Pastry, Kelips**) find any file in just a few hops without a central server.
- [ ] **Read:** [`weeks/week07_p2p_dht/notes.md`](weeks/week07_p2p_dht/notes.md)
  - *Simple trick:* **Chord** = `O(log N)` hops, `O(log N)` memory. **Kelips** = `O(1)` hops, `O(√N)` memory.
- [ ] **Run lab:**
  ```bash
  python3 weeks/week07_p2p_dht/labs/chord_dht_sim.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week07_p2p_dht/pyq_drill.md`](weeks/week07_p2p_dht/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week07_p2p_dht/cheatsheet.md`](weeks/week07_p2p_dht/cheatsheet.md)

---

### Week 8 — Processing Huge Data (MapReduce, Spark & Kafka)
*What it's really about:* Splitting giant files across hundreds of computers (**MapReduce**), doing it 10–100× faster in RAM (**Spark**), and passing live event messages reliably (**Kafka**).
- [ ] **Read:** [`weeks/week08_mapreduce_spark_kafka/notes.md`](weeks/week08_mapreduce_spark_kafka/notes.md)
  - *Simple trick:* **Map** crash → re-run finished maps (output was on local disk). **Kafka** keeps order **ONLY inside one partition**.
- [ ] **Run BOTH labs:**
  ```bash
  python3 weeks/week08_mapreduce_spark_kafka/labs/mapreduce_sim.py
  python3 weeks/week08_mapreduce_spark_kafka/labs/spark_pagerank.py
  ```
- [ ] **Practice (15 Qs):** [`weeks/week08_mapreduce_spark_kafka/pyq_drill.md`](weeks/week08_mapreduce_spark_kafka/pyq_drill.md)
- [ ] **Next-day 5-min recap:** [`weeks/week08_mapreduce_spark_kafka/cheatsheet.md`](weeks/week08_mapreduce_spark_kafka/cheatsheet.md)

---

## Final Exam Week Plan (Last 4 Days Before the Exam)

- [ ] **Day 1 — Memorize the Two Golden Sheets**
  - [`pyq_bank/master_complexity_matrix.md`](pyq_bank/master_complexity_matrix.md) *(write it once on blank paper from memory!)*
  - [`pyq_bank/master_formula_sheet.md`](pyq_bank/master_formula_sheet.md) *(solve 1 tiny practice number for each formula!)*
- [ ] **Day 2 — Take the Timed Mock Exam (Closed Book!)**
  - [`pyq_bank/mock_exam_50q.md`](pyq_bank/mock_exam_50q.md) — set a **90-minute timer**, no peeking!
  - Score yourself out of 100. Circle every wrong question.
- [ ] **Day 3 — Fix Only Your Weak Spots**
  - For every question you missed in the mock exam, open that week's `notes.md`, re-read just that section, and redo that week's `pyq_drill.md`.
- [ ] **Day 4 — Chill Final Sweep (60 Minutes Max)**
  - Flip through [`book/CCDS_106104182_Cheatsheets.pdf`](book/CCDS_106104182_Cheatsheets.pdf) once.
  - Sleep well! Do NOT cram new stuff at 2 AM.

---

## The 8 "Free Marks" Rules (Memorize These Right Now!)

Even if your brain blanks in the exam hall, these 8 lines alone save tons of marks:

1. **Sandpiper Volume:** `V = 1/(1-cpu) × 1/(1-net) × 1/(1-mem)` — always use decimals (`0.5`, not `50`).
2. **VSR:** Divide Volume by **RAM size** (biggest VSR moves first).
3. **LCR vs HS:** LCR = `O(n²)` (one-way ring). HS = `O(n log n)` (two-way ring).
4. **Mutex messages:** Central = **`3`** | Lamport = **`3(N-1)`** | Ricart–Agrawala = **`2(N-1)`** | Maekawa = **`3√N–5√N`** (can deadlock!).
5. **Faults:** Paxos/ZooKeeper/Raft = **`2f + 1`** | Lying Byzantine (oral) = **`3f + 1`** and **`f + 1` rounds**.
6. **Cassandra Quorum:** Strong consistency iff **`R + W > N`** *(strictly greater, NOT equal!)*.
7. **Chord Finger:** `start = (n + 2^(i-1)) mod 2^m`, then pick the **next node clockwise (`successor`)**.
8. **Kafka Ordering:** Guaranteed **ONLY inside a single partition**. If consumers in one group > partitions, extras sit **idle**.

You've got this. Start at **Week 1, Box 1** right now! 🚀

# NPTEL 106104182: Cloud Computing and Distributed Systems

**Institution:** IIT Patna | **Instructor:** Prof. Rajiv Misra  
**Goal:** 100/100 in Assignment + Final Proctored Exam  
**Platform:** Ubuntu Linux (Lightweight Python-first labs + optional Docker services)

> **New here or feeling overwhelmed?** Open **[START_HERE.md](START_HERE.md)** for the plain-English, checkbox-by-checkbox study path (what to read, which lab command to run, and what to practice in exact order).

---

## Workspace Structure

```text
.
├── README.md                          # Master dashboard, tracker, 100/100 exam strategy
├── setup/
│   ├── INSTALL.md                     # Step-by-step Ubuntu setup guide
│   ├── setup_env.sh                   # Creates Python venv & installs lightweight deps
│   ├── requirements.txt               # Minimal Python dependencies
│   └── docker-compose.yml             # Optional ZooKeeper, Cassandra, Kafka (-Xmx256m)
├── book/
│   ├── build_pdfs.py                  # Rebuilds all PDFs via headless Chrome (no TeX Live needed)
│   ├── CCDS_106104182_Book.pdf        # Complete 8-week textbook + TOC + appendices
│   ├── CCDS_106104182_Cheatsheets.pdf # Rapid-revision cheatsheets + matrices + formulas
│   ├── CCDS_106104182_PYQ_Bank_120Q.pdf # All 120 weekly PYQs with answer keys
│   └── CCDS_106104182_Mock_Exam_50Q.pdf # Printable 50-question timed mock + answer key
├── pyq_bank/
│   ├── master_complexity_matrix.md    # Message, time, space, and fault bounds
│   ├── master_formula_sheet.md        # All exam formulas in one place
│   └── mock_exam_50q.md               # Timed 50-question NPTEL mock exam + key
└── weeks/
    ├── week01_clouds_virtualization/  # notes.md, cheatsheet.md, pyq_drill.md, labs/
    ├── week02_network_sdn/
    ├── week03_leader_election_zookeeper/
    ├── week04_clocks_snapshots_mutex/
    ├── week05_consensus_paxos_recovery/
    ├── week06_nosql_cassandra_hbase/
    ├── week07_p2p_dht/
    └── week08_mapreduce_spark_kafka/
```

---

## 8-Week Study Tracker

| Week | Module | Key Lab(s) | Notes | Cheatsheet | PYQ Drill | Lab Run |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **01** | [Clouds, Virtualization & VM](weeks/week01_clouds_virtualization/) | `sandpiper_hotspot_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **02** | [Network Virtualization & Geo-DCs](weeks/week02_network_sdn/) | `mininet_topology.py`, `sdn_flow_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **03** | [Leader Election & ZooKeeper](weeks/week03_leader_election_zookeeper/) | `leader_election_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **04** | [Clocks, Snapshots & Mutual Exclusion](weeks/week04_clocks_snapshots_mutex/) | `clocks_and_snapshots.py`, `mutex_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **05** | [Consensus, Paxos & Recovery](weeks/week05_consensus_paxos_recovery/) | `paxos_sim.py`, `byzantine_check.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **06** | [NoSQL: Cassandra & HBase](weeks/week06_nosql_cassandra_hbase/) | `cassandra_internals_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **07** | [P2P Systems & DHTs](weeks/week07_p2p_dht/) | `chord_dht_sim.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **08** | [MapReduce, Spark & Kafka](weeks/week08_mapreduce_spark_kafka/) | `mapreduce_sim.py`, `spark_pagerank.py` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

---

## Quick Start

```bash
# 1. Set up the lightweight Python environment
chmod +x setup/setup_env.sh
./setup/setup_env.sh
source .venv/bin/activate

# 2. (Optional) Start low-memory ZooKeeper / Cassandra / Kafka
docker compose -f setup/docker-compose.yml up -d zookeeper

# 3. Rebuild all printable PDFs (uses Python markdown + headless Chrome)
python3 book/build_pdfs.py
```

See [setup/INSTALL.md](setup/INSTALL.md) for full Ubuntu installation instructions.

---

## 100/100 NPTEL Exam Strategy (Prof. Rajiv Misra Style)

NPTEL **106104182** rewards precision over vague intuition. Almost every mark lost comes from one of five question archetypes:

1. **Statement 1 / Statement 2 (True/False) Traps:**
   - Watch subtle quantifier swaps: *"worst-case"* vs *"average-case"*, *"synchronous"* vs *"asynchronous"*, *"at-least-once"* vs *"exactly-once"*, *"strong consistency"* vs *"eventual consistency"*, *"ephemeral"* vs *"sequential"* znodes.
   - Always check if **both** statements are independently true AND whether one explains the other.

2. **Exact Message & Time Complexities:**
   - Memorize exact expressions, not just vague Big-O (e.g., Ricart-Agrawala = `2(N-1)` messages per CS entry; Lamport Mutex = `3(N-1)`; Maekawa = `O(sqrt(N))` with `3*sqrt(N)` / `5*sqrt(N)`; LCR = `O(n^2)` worst case; HS = `O(n log n)` worst case; Bully = `O(n^2)` worst case, `O(n)` best case).
   - Reference [pyq_bank/master_complexity_matrix.md](pyq_bank/master_complexity_matrix.md) (generated in Phase 6).

3. **Quorum & Fault-Tolerance Math:**
   - **Byzantine Generals (LSP):** Requires `n >= 3f + 1` nodes and `f + 1` rounds of message exchange for synchronous oral messages.
   - **Crash-stop Paxos:** Requires `n >= 2f + 1` acceptors (majority quorum `floor(n/2) + 1`).
   - **Dynamo / Cassandra Quorum:** Strong consistency when `R + W > N`; write latency depends on `W`, read latency on `R`.
   - **Sandpiper Volume:** `V = 1/(1 - cpu) * 1/(1 - net) * 1/(1 - mem)` (also check CPU/Mem/Net normalized fractions — never percentages > 1).

4. **Algorithm Hand-Traces:**
   - Practice tracing **Cristian's algorithm** error bounds (`T_new = T_server + RTT/2`, accuracy `±(RTT/2 - min)`).
   - Trace **Lamport & Vector clocks** (strictly check `V(a) < V(b)` vs concurrent `V(a) || V(b)`).
   - Trace **Chandy-Lamport** channel state (in-transit messages recorded between receiving the first marker and receiving a marker on that incoming channel).
   - Trace **Chord finger tables** (`start = (n + 2^(i-1)) mod 2^m`, successor of `start`).
   - Trace **MapReduce** Map → Combine/Partition → Shuffle/Sort → Reduce key-value pairs (especially word-count and prime-divisor traces).

5. **Two-Pass Revision Cadence:**
   - **Weeks 1–8:** Read `notes.md` → run `labs/*.py` to build visual intuition → solve `pyq_drill.md` closed-book → review `cheatsheet.md` the next morning.
   - **Final Week:** Memorize `pyq_bank/master_complexity_matrix.md` + `pyq_bank/master_formula_sheet.md`, then take `pyq_bank/mock_exam_50q.md` under a strict 90-minute timer. Re-drill every missed question's source section in `notes.md`.

---

## Grading Snapshot

| Component | Weight | Target |
| :--- | :---: | :---: |
| Weekly Assignments (Best 8 of 12 / proportional) | 25% | 25 / 25 |
| Proctored Final Exam (MCQ / MSQ / Numerical) | 75% | 75 / 75 |
| **Total** | **100%** | **100 / 100** |

# Master Formula Sheet — NPTEL 106104182

Every numerical formula tested in **Cloud Computing and Distributed Systems (Prof. Rajiv Misra)** on one page.

---

### Week 1 — Virtualization & Sandpiper
- **Popek & Goldberg Condition:** $\text{Sensitive} \subseteq \text{Privileged}$
- **Sandpiper Volume** (*normalized fractions* $\text{cpu}, \text{net}, \text{mem} \in [0, 1)$):
  $$V = \frac{1}{1 - \text{cpu}} \times \frac{1}{1 - \text{net}} \times \frac{1}{1 - \text{mem}}$$
- **Volume-to-Size Ratio (VSR):**
  $$\text{VSR}(VM) = \frac{V(VM)}{\text{Memory Size}(VM)}$$

### Week 2 — SDN, VXLAN & Geo-Distributed WANs
- **VLAN IDs (12-bit):** $2^{12} = 4{,}096$ networks
- **VXLAN VNIs (24-bit):** $2^{24} = 16{,}777{,}216$ tenant networks
- **Microsoft SWAN Congestion-Free Update Bound** (scratch capacity $s \in (0,1)$):
  $$\text{Stages} \le \left\lceil \frac{1}{s} \right\rceil - 1$$

### Week 3 — Leader Election & ZooKeeper
- **LCR Worst-Case Messages:** $\frac{n(n+1)}{2} = \Theta(n^2)$
- **ZooKeeper Quorum Ensemble:** $N = 2f + 1$ (tolerates $f$ crashes)
- **`zxid` (64-bit):** `upper 32 bits = epoch` | `lower 32 bits = counter`

### Week 4 — Clocks, Snapshots & Mutual Exclusion
- **External $\implies$ Internal Skew:** External bound $D \implies$ internal bound $2D$
- **Max Resync Interval** (max drift $\rho$, allowed skew $\delta$):
  $$\Delta t = \frac{\delta}{2\rho}$$
- **Cristian's Algorithm:**
  $$\text{RTT} = T_1 - T_0, \qquad T_{\text{new}} = T_{\text{server}} + \frac{\text{RTT}}{2}, \qquad \text{Error} \le \pm\left(\frac{\text{RTT}}{2} - \text{min}\right)$$
- **NTP Round-Trip Delay & Offset:**
  $$d = (t_4 - t_1) - (t_3 - t_2), \qquad o = \frac{(t_2 - t_1) + (t_3 - t_4)}{2}, \qquad \text{Error} \le \pm\frac{d}{2}$$
- **Lamport Timestamp (on recv $t$):** $L_i = \max(L_i, t) + 1$
- **Chandy–Lamport Markers:** $|E|$ total markers (1 per directed channel)
- **Mutex Messages per CS Entry:**
  - Centralized = $3$ | Lamport = $3(N-1)$ | Ricart–Agrawala = $2(N-1)$ | Maekawa = $3\sqrt{N}$ to $5\sqrt{N}$

### Week 5 — Consensus, Byzantine & Availability
- **Crash-Stop Quorum (Paxos / Raft / ZAB):** $n \ge 2f + 1$, quorum $Q = \lfloor n/2 \rfloor + 1$
- **Byzantine Generals Oral (LSP):** $n \ge 3f + 1$, rounds = $f + 1$
- **Byzantine Generals Signed (LSP):** $n \ge f + 2$
- **Availability Downtime / Month (30.4375 days):**
  - `99.9%` (3 nines) ≈ **43.8 min** | `99.99%` (4 nines) ≈ **4.38 min** | `99.999%` (5 nines) ≈ **26.3 sec**

### Week 6 — NoSQL, Quorums & Bloom Filters
- **Strong Quorum Consistency:** $R + W > N$
- **Write–Write Conflict Avoidance:** $W > N/2$
- **Bloom Filter False-Positive Rate** ($m$ bits, $n$ keys, $k$ hashes):
  $$p \approx \left(1 - e^{-kn/m}\right)^k$$
- **Bloom Filter Optimal Hash Count:**
  $$k_{\text{opt}} = \frac{m}{n}\ln 2 \approx 0.693 \frac{m}{n}$$

### Week 7 — P2P & DHTs
- **Chord Finger Entry $i$ ($1 \le i \le m$, ring size $2^m$):**
  $$\text{finger}[i].\text{start} = \left(n + 2^{i-1}\right) \bmod 2^m, \qquad \text{finger}[i].\text{node} = \text{successor}(\text{start})$$
- **Chord Lookup Hops:** $O(\log_2 N)$ (avg $\approx \frac{1}{2}\log_2 N$)
- **Kelips Affinity Groups:** $k = \sqrt{N}$

### Week 8 — MapReduce, Spark & Kafka
- **MapReduce Partitioner:** $\text{reducer} = \text{hash}(k_2) \bmod R$
- **Spark PageRank:**
  $$PR(u) = (1 - d) + d \sum_{v \in \text{In}(u)} \frac{PR(v)}{\text{outdegree}(v)} \quad (d = 0.85)$$
- **Kafka Consumer Group Idle Consumers:** $\max(0,\ |\text{consumers}| - |\text{partitions}|)$

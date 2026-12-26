# Week 4 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** *(Numerical)* In **Cristian's algorithm**, a client sends a request at `T0 = 200 ms`, receives server timestamp `T_server = 1050 ms` at `T1 = 230 ms`. If the minimum one-way network delay is `min = 5 ms`, what are `T_new` and the maximum error bound?
- (A) `1065 ms`, `±10 ms`
- (B) `1065 ms`, `±15 ms`
- (C) `1080 ms`, `±10 ms`
- (D) `1050 ms`, `±5 ms`

**Q2.** If a system is **externally synchronized** within bound $D$ of UTC, what is the worst-case **internal skew** between any two nodes in the system?
- (A) $D / 2$
- (B) $D$
- (C) $2D$
- (D) $D^2$

**Q3.** Which clock synchronization algorithm achieves **internal synchronization** by having a master average non-outlier clocks and send **relative adjustments** (offsets)?
- (A) Cristian's algorithm
- (B) NTP Stratum-0
- (C) Berkeley algorithm
- (D) Chandy–Lamport algorithm

**Q4.** Consider the following two statements about **Lamport** and **Vector** clocks:  
- **Statement 1:** For Lamport timestamps, $L(a) < L(b)$ guarantees that event $a$ happened before event $b$ ($a \to b$).  
- **Statement 2:** For Vector timestamps, $V(a) < V(b)$ if and only if $a \to b$.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q5.** *(Trace)* Two events have vector timestamps `V(a) = [2, 1, 3]` and `V(b) = [1, 2, 3]`. What is the causal relationship between `a` and `b`?
- (A) `a → b`
- (B) `b → a`
- (C) `a ∥ b` (concurrent)
- (D) `a = b`

**Q6.** What channel property is **strictly required** for the **Chandy–Lamport** global snapshot algorithm to record a consistent global state?
- (A) Synchronous broadcast channels
- (B) FIFO point-to-point channels
- (C) Unreliable UDP multicast
- (D) Shared physical memory

**Q7.** In **Chandy–Lamport**, when process $P_j$ receives its **first** `MARKER` message on incoming channel $c$, what state is recorded for channel $c$?
- (A) All future messages forever
- (B) Empty set ($\emptyset$)
- (C) Only the last message ever sent
- (D) Equal to $P_j$'s local variable state

**Q8.** How many `MARKER` messages are sent by **Chandy–Lamport** in a strongly connected graph with $N$ nodes and $E$ directed edges?
- (A) $N$
- (B) $E$
- (C) $N^2$
- (D) $2E$

**Q9.** What is the exact number of messages per Critical Section entry in **Ricart–Agrawala** vs. **Lamport** distributed mutual exclusion for $N$ processes?
- (A) Ricart–Agrawala: `3(N-1)` | Lamport: `2(N-1)`
- (B) Ricart–Agrawala: `2(N-1)` | Lamport: `3(N-1)`
- (C) Both use `2(N-1)`
- (D) Both use `N(N-1)`

**Q10.** *(Numerical)* For a distributed system with **$N = 16$** processes, how many messages per CS entry does **Ricart–Agrawala** require compared to **Centralized** mutex?
- (A) `30` vs `3`
- (B) `45` vs `3`
- (C) `32` vs `1`
- (D) `12` vs `3`

**Q11.** Which mutual exclusion algorithm achieves **$O(\sqrt{N})$** message complexity using intersecting voting quorums, and what is its main drawback?
- (A) Token Ring; high message complexity
- (B) Maekawa's algorithm; **deadlock-prone** without `INQUIRE`/`YIELD`/`FAILED`
- (C) Centralized; requires $N^2$ messages
- (D) Lamport; requires physical atomic clocks

**Q12.** Which of the following is **NOT** one of Coffman's four necessary conditions for deadlock?
- (A) Mutual exclusion
- (B) Hold and wait
- (C) Preemption allowed
- (D) Circular wait

**Q13.** What is the purpose of **NTP's Stratum 0**?
- (A) End-user laptops syncing over Wi-Fi
- (B) High-precision reference clocks (atomic/GPS) feeding Stratum 1 servers
- (C) Unsynchronized failed servers
- (D) Load balancers for HTTP traffic

**Q14.** *(Trace)* Process `P1` has Lamport clock `L1 = 4`. It receives a message carrying timestamp `t = 9`. What is `P1`'s new Lamport timestamp after the receive event?
- (A) `5`
- (B) `9`
- (C) `10`
- (D) `13`

**Q15.** In **Google Chubby**, what prevents a paused client (e.g., long GC pause) whose lock lease already expired from corrupting a file with a stale write?
- (A) Sequencer (opaque token checked by the server)
- (B) Disabling TCP checksums
- (C) Using a Type-2 hypervisor
- (D) Reducing clock drift to zero

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(A)** `RTT = 30 ms` → `T_new = 1050 + 15 = 1065 ms`; `Error = ±(15 - 5) = ±10 ms`.
2. **(C)** Triangle inequality: two nodes could be `+D` and `-D` away from UTC, giving max internal skew $2D$.
3. **(C)** Berkeley is an internal sync algorithm where the master computes a fault-tolerant average and pushes relative offsets.
4. **(D)** Lamport's converse is false (only $a \to b \implies L(a) < L(b)$); Vector clocks satisfy the exact iff condition.
5. **(C)** Neither vector is component-wise $\le$ the other (`2 > 1` at index 0, `1 < 2` at index 1), so `a ∥ b`.
6. **(B)** Chandy–Lamport relies on FIFO channels so markers act as exact causal boundaries between pre- and post-snapshot messages.
7. **(B)** Receiving the first marker on channel $c$ means no pre-snapshot message can arrive after it on FIFO channel $c$, so $c = \emptyset$.
8. **(B)** Every process sends exactly one `MARKER` along each outgoing directed edge → total $|E|$ markers.
9. **(B)** Ricart–Agrawala merges `ACK` and `RELEASE` into a deferred `REPLY`, cutting messages from $3(N-1)$ to $2(N-1)$.
10. **(A)** Ricart–Agrawala = $2(16-1) = 30$; Centralized = 3 (`REQUEST`, `GRANT`, `RELEASE`).
11. **(B)** Maekawa's intersecting quorums of size $\approx\sqrt{N}$ yield $3\sqrt{N}$–$5\sqrt{N}$ messages but can deadlock without extra messages.
12. **(C)** Deadlock requires **no preemption**, not preemption allowed.
13. **(B)** Stratum 0 comprises atomic clocks / GPS hardware directly connected to Stratum 1 servers.
14. **(C)** $\max(4, 9) + 1 = 10$.
15. **(A)** Chubby **sequencers** carry lock generation/name info so servers reject stale requests after a lease expires.

</details>

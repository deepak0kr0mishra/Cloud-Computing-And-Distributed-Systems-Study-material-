# Week 5 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key.

---

**Q1.** According to the **FLP Impossibility Theorem** (1985), deterministic consensus in a purely asynchronous system with reliable channels is impossible with even:
- (A) $f = 0$ failures
- (B) $f = 1$ crash failure
- (C) $f = n/2$ crash failures
- (D) Only Byzantine failures

**Q2.** What is the minimum number of **acceptors** required in **Paxos** to tolerate **$f = 3$** simultaneous crash-stop failures?
- (A) 4
- (B) 6
- (C) 7
- (D) 10

**Q3.** In **Single-Decree Paxos**, after receiving `PROMISE` responses from a majority quorum in Phase 1b, which value must the proposer send in its `ACCEPT(n, v)` message?
- (A) Its own proposed value always
- (B) The value with the **highest previously accepted proposal number** returned in the quorum (or its own if none)
- (C) The alphabetically smallest value returned
- (D) The most frequently occurring value returned

**Q4.** Consider the following two statements about **Paxos**:  
- **Statement 1:** Two competing proposers in basic Paxos can violate safety by causing two different values to be chosen.  
- **Statement 2:** Two competing proposers in basic Paxos can cause livelock (preventing termination).
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q5.** *(Numerical)* In the **Byzantine Generals Problem** with **oral (unsigned) messages** (Lamport–Shostak–Pease), what are the minimum number of generals ($n$) and message rounds needed to tolerate **$f = 2$** traitors?
- (A) $n = 5$, $2$ rounds
- (B) $n = 6$, $2$ rounds
- (C) $n = 7$, $3$ rounds
- (D) $n = 4$, $3$ rounds

**Q6.** Why is the 3-generals Byzantine problem with 1 traitor ($n = 3, f = 1$) unsolvable with oral messages?
- (A) Because $3 < 3(1) + 1 = 4$
- (B) Because TCP does not support 3 nodes
- (C) Because clocks drift faster than 1 second
- (D) Because $f = 1$ requires 0 rounds

**Q7.** Which statement accurately distinguishes **SLI**, **SLO**, and **SLA**?
- (A) SLI is a legal contract; SLO is a metric; SLA is a network protocol
- (B) SLI is a measured indicator, SLO is the target objective for that indicator, and SLA is the contract with consequences if the SLO is missed
- (C) SLO and SLA mean exactly the same thing
- (D) SLI stands for Server Load Index

**Q8.** Roughly how much **monthly downtime** is permitted by a **99.9% ("three nines")** availability SLO?
- (A) ~4.4 minutes
- (B) ~43.8 minutes
- (C) ~7.2 hours
- (D) ~26 seconds

**Q9.** Which message type makes a distributed checkpoint recovery line **inconsistent**?
- (A) In-transit message (send recorded, receive not recorded)
- (B) Orphan message (receive recorded, send NOT recorded)
- (C) Heartbeat message
- (D) Broadcast marker message

**Q10.** What is the **domino effect** in uncoordinated checkpointing?
- (A) Servers booting in sequential order
- (B) Cascading rollbacks across processes caused by orphan messages, potentially reverting all the way to the initial state
- (C) Faster parallel recovery using NVMe SSDs
- (D) Automatic leader election after a timeout

**Q11.** How does the **Koo–Toueg Coordinated Checkpointing** algorithm avoid the domino effect?
- (A) By using a 2-phase (tentative → commit/abort) protocol across only the causally dependent processes
- (B) By disabling all inter-process communication permanently
- (C) By storing every message forever on a single master disk
- (D) By requiring physical GPS clocks on every server

**Q12.** Consider the following two statements about **Koo–Toueg**:  
- **Statement 1:** Koo–Toueg requires every process in the entire data center to take a checkpoint on every run.  
- **Statement 2:** During Phase 2, tentative checkpoints are either all converted to permanent checkpoints or all discarded.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q13.** In **Paxos Phase 2a**, when does an acceptor **accept** an `ACCEPT(n, v)` request?
- (A) Only if `n < n_promised`
- (B) Only if `n >= n_promised` (it has not promised to ignore proposal `n`)
- (C) Always, regardless of `n_promised`
- (D) Only if it has never seen any message before

**Q14.** With **unforgeable signed messages** ($SM(f)$), what is the minimum number of generals required in LSP to tolerate $f$ traitors?
- (A) $n \ge f + 2$
- (B) $n \ge 2f + 1$
- (C) $n \ge 3f + 1$
- (D) $n \ge 4f + 1$

**Q15.** What does **livelock** during rollback recovery refer to?
- (A) All processes remain completely halted forever
- (B) Processes actively exchange messages and keep rolling each other back repeatedly without making forward progress
- (C) A disk runs out of space during log rotation
- (D) A leader crashes before Phase 1a

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(B)** FLP proves no deterministic consensus protocol is both safe and live in a pure asynchronous system with even $f = 1$ crash failure.
2. **(C)** Paxos needs $n \ge 2f + 1 = 2(3) + 1 = 7$ acceptors.
3. **(B)** To preserve safety across intersecting quorums, the proposer must reuse the value with the **highest `n_accepted`** returned.
4. **(D)** Paxos *never* violates safety; competing proposers can only cause **livelock** (violating liveness).
5. **(C)** LSP oral messages require $n \ge 3f + 1 = 7$ generals and $f + 1 = 3$ rounds.
6. **(A)** Tolerating $f = 1$ traitor with oral messages requires at least $3(1) + 1 = 4$ generals.
7. **(B)** SLI = indicator (measurement), SLO = objective (target), SLA = agreement (legal contract with penalties).
8. **(B)** $0.001 \times 30 \times 24 \times 60 = 43.2$ min (using 30.4375 days/month ≈ 43.8 min).
9. **(B)** An orphan message records the *receive* without the *send*, violating causality (effect without cause).
10. **(B)** Cascading rollbacks driven by orphan messages can wipe out all progress back to $t = 0$.
11. **(A)** Koo–Toueg coordinates tentative checkpoints across dependent processes and commits or aborts atomically.
12. **(D)** Koo–Toueg checkpoints only the *dependent subset* (not necessarily every node in the DC); Phase 2 commits or aborts atomically.
13. **(B)** An acceptor accepts iff `n >= n_promised`, honoring its Phase 1b promise not to accept older proposals.
14. **(A)** Digital signatures prevent equivocation forgery, reducing the threshold to $n \ge f + 2$.
15. **(B)** Processes stay active yet keep triggering mutual rollbacks without making useful progress.

</details>

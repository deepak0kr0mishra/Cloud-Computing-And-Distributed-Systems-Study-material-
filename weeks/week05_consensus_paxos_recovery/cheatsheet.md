# Week 5 Cheatsheet — Consensus, Paxos, Byzantine & Recovery

## Fault Tolerance & Consensus Bounds (MEMORIZE!)
| Setting | Min Nodes ($n$) | Rounds |
| :--- | :---: | :---: |
| Crash-stop synchronous | $f + 1$ | $f + 1$ |
| Crash-stop async deterministic (**FLP**) | **Impossible** ($f \ge 1$) | — |
| Crash-stop partial sync (**Paxos / Raft / ZAB**) | **$2f + 1$** | 2 phases (steady) |
| **Byzantine oral/unsigned (LSP $OM(f)$)** | **$3f + 1$** | **$f + 1$** |
| Byzantine signed (LSP $SM(f)$) | $f + 2$ | $f + 1$ |

## Single-Decree Paxos
- **Phase 1a (`PREPARE(n)`)** → **Phase 1b (`PROMISE(n, n_acc, v_acc)`)**: If `n > n_promised`, promise not to accept `< n`.
- **Proposer rule:** Choose `v` with the **highest `n_acc`** from the majority quorum (not majority vote of values!). If none, choose own value.
- **Phase 2a (`ACCEPT(n, v)`)** → **Phase 2b (`ACCEPTED(n, v)`)**: Accept iff `n >= n_promised`. Majority = chosen!
- **Dueling proposers** can cause livelock (liveness), never violates safety.

## SLI / SLO / SLA
- **SLI:** Measured indicator (e.g., error rate `0.05%`).
- **SLO:** Internal target (e.g., `99.9%` success).
- **SLA:** External contract with penalty/credit.
- **Downtime/month:** `99.9%` ≈ 43.8m | `99.99%` ≈ 4.4m | `99.999%` ≈ 26s.

## Checkpointing & Recovery
- **Orphan message:** `recv` inside cut, `send` outside cut → **INCONSISTENT** → **Domino effect**.
- **In-transit message:** `send` inside cut, `recv` outside cut → **Consistent** (log/resend).
- **Koo–Toueg Coordinated Checkpointing:** 2-phase (tentative → commit/abort) over dependent processes; **domino-effect free**, stores 1 permanent checkpoint per process.

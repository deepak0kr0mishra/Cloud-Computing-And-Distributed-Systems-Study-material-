# Week 3 Cheatsheet — Leader Election & Apache ZooKeeper

## Leader Election Complexity Table
| Algorithm | Topology | Best Msgs | Worst Msgs | Time |
| :--- | :--- | :---: | :---: | :---: |
| **LCR** | Unidirectional ring | $O(n)$ | **$O(n^2)$** | $O(n)$ |
| **HS** | Bidirectional ring | $O(n)$ | **$O(n \log n)$** | $O(n)$ |
| **Classic Ring** | Logical ring | $2n$ | $O(n^2)$ | $2n$ |
| **Bully** | Complete graph | $O(n)$ | **$O(n^2)$** | $O(1)$–$O(n)$ |

- **HS Trick:** Phase $\ell$ sends `OUT` up to distance $2^\ell$ both ways; advances iff **both** `IN` replies return.

## Google Chubby vs. Apache ZooKeeper
- **Chubby:** Coarse-grained **lock service**, uses **Multi-Paxos**.
- **ZooKeeper:** Hierarchical **coordination service**, uses **ZAB (ZooKeeper Atomic Broadcast)**.

## ZooKeeper Key Facts
- **Ensemble size:** Odd number $2f + 1$ tolerates $f$ crashes.
- **Roles:** **Leader** (all writes), **Followers** (reads + vote), **Observers** (reads only, **no voting**).
- **`zxid`:** 64-bit (`32-bit epoch` | `32-bit counter`).
- **Znode size limit:** 1 MB (metadata only, not bulk files).
- **Znode types:** `Persistent`, `Persistent Sequential`, `Ephemeral` (no children; deleted on session close), `Ephemeral Sequential` (distributed locks without herd effect).
- **Watches:** **One-time triggers** — must re-register after firing.
- **ACLs:** `scheme:id:perm` (`world`, `auth`, `digest`, `ip`); perms = **`C R D W A`**.
- **Case Studies:** **Katta** (distributed Lucene shard/master mgmt), **Yahoo! Message Broker (YMB)** (pub-sub broker coordination).

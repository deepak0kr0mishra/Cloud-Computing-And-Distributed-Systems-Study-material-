# Week 4 Cheatsheet — Clocks, Snapshots & Mutual Exclusion

## Physical Clock Sync Formulas
- **External ($\text{bound } D$)** $\implies$ **Internal ($\text{bound } 2D$)**.
- **Max resync interval:** $\Delta t = \delta / (2\rho)$.
- **Cristian (External):**
  $$T_{\text{new}} = T_{\text{server}} + \frac{\text{RTT}}{2}, \qquad \text{Error} \le \pm\left(\frac{\text{RTT}}{2} - \text{min}\right)$$
- **NTP (External, Strata 0–15):**
  $$d = (t_4 - t_1) - (t_3 - t_2), \qquad o = \frac{(t_2 - t_1) + (t_3 - t_4)}{2}$$
- **Berkeley (Internal):** Master averages non-outlier clocks, sends **relative offsets**.
- **DTP (Internal):** PHY-layer switch timestamping (sub-$\mu$s accuracy).

## Logical Clocks
- **Lamport ($O(1)$):** `a → b ⟹ L(a) < L(b)` (*converse FALSE*). On recv: `L = max(L, t) + 1`.
- **Vector ($O(N)$):** `a → b ⟺ V(a) < V(b)`. Concurrent iff incomparable (`V(a) ≰ V(b)` and `V(b) ≰ V(a)`).

## Chandy–Lamport Global Snapshot
- Requires **FIFO channels**; sends exactly **$|E|$ markers** (1 per directed channel).
- First `MARKER` on channel $c$: save local state, mark $c = \emptyset$, flood `MARKER` out, record all other incoming channels until their `MARKER` arrives.

## Distributed Mutual Exclusion (per CS entry)
| Algorithm | Messages | Sync Delay | Notes |
| :--- | :---: | :---: | :--- |
| **Centralized** | **3** | 2 | SPOF at coordinator |
| **Token Ring** | $1 \dots \infty$ | $1 \dots N-1$ | Lost token recovery |
| **Lamport** | **$3(N-1)$** | 2 | `REQ` + `ACK` + `REL` |
| **Ricart–Agrawala** | **$2(N-1)$** | 2 | `REQ` + deferred `REPLY` |
| **Maekawa** | **$3\sqrt{N}$–$5\sqrt{N}$** | 2 | Quorum overlap; **can deadlock** |

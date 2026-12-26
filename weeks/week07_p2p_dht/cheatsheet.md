# Week 7 Cheatsheet — P2P Systems & DHTs

## Unstructured P2P
- **Napster:** Central index (`O(1)` lookup), P2P transfer → SPOF.
- **Gnutella:** Flat pure P2P, TTL flooding (`O(N)` msgs) → bandwidth explosion.
- **FastTrack / KaZaA:** Hybrid 2-tier (**Supernodes** + ordinary peers).
- **BitTorrent:** **Rarest-first** piece selection + **Tit-for-Tat** (choking/unchoking + **optimistic unchoke**).

## Structured P2P / DHT Comparison (MUST MEMORIZE!)
| DHT | Topology / Method | Lookup Hops | State / Node |
| :--- | :--- | :---: | :---: |
| **Chord** | $m$-bit ring + finger table | **$O(\log N)$** | **$O(\log N)$** |
| **Pastry** | Prefix routing (base $2^b$) + Leaf Set | **$O(\log_{2^b} N)$** | **$O(\log N)$** |
| **Kelips** | $k=\sqrt{N}$ affinity groups + gossip | **$O(1)$** | **$O(\sqrt{N})$** |

## Chord Formulas
- Key $k$ belongs to **`successor(k)`** (first node clockwise $\ge k \bmod 2^m$).
- Finger entry $i$ ($1 \le i \le m$):
  $$\text{finger}[i].\text{start} = (n + 2^{i-1}) \bmod 2^m, \qquad \text{finger}[i].\text{node} = \text{successor}(\text{start})$$
- **Hop invariant:** Each hop halves the remaining clockwise distance → $O(\log N)$ hops.

## Pastry Data Structures
- **Routing Table:** Prefix match + physical locality (RTT).
- **Leaf Set:** Numerically closest smaller & larger node IDs (correctness).
- **Neighborhood Set:** Physically closest IP nodes (locality).

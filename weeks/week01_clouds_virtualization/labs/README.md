# Week 1 Lab — Sandpiper Hotspot & Live VM Migration Simulator

Zero external dependencies (Python 3 standard library only).

## Run Command

```bash
python3 weeks/week01_clouds_virtualization/labs/sandpiper_hotspot_sim.py
```

## What It Verifies
1. **Sandpiper Volume:** $V = \frac{1}{1-\text{cpu}} \cdot \frac{1}{1-\text{net}} \cdot \frac{1}{1-\text{mem}}$
2. **Hotspot Detection:** Triggers when any resource exceeds 75% or total Volume > 12.0.
3. **VSR Ranking:** Selects the VM with highest $\text{VSR} = V(\text{VM}) / \text{RAM}_{\text{GB}}$ from the hottest host and migrates it to the lowest-Volume feasible destination PM.

## Sample Expected Output

```text
=== Initial Cluster State ===
Host         CPU     NET     MEM    Volume   Hotspot?  VMs
--------------------------------------------------------------------------
PM-1       85.0%   65.0%   62.5%     50.79        YES  [VM-web1(4.0GB), VM-app1(2.0GB), VM-db1(4.0GB)]
PM-2       30.0%   25.0%   37.5%      3.05         no  [VM-web2(2.0GB), VM-cache(4.0GB)]
PM-3       15.0%    5.0%   12.5%      1.42         no  [VM-batch(2.0GB)]

=== Sandpiper Hotspot Mitigation Log ===
[MIGRATE #1] VM-app1 (VSR=0.95/GB, RAM=2.0GB): PM-1 (V: 50.79 -> 9.09)  ==>  PM-3 (V: 1.42 -> 2.96)
All hotspots mitigated. Cluster is balanced.
```

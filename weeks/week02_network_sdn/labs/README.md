# Week 2 Labs — SDN Flow Simulator & Mininet Topology

## 1. Pure-Python SDN Controller / Switch Simulator (No Root Required)

```bash
python3 weeks/week02_network_sdn/labs/sdn_flow_sim.py
```

Demonstrates:
- Proactive (`priority=200` Telnet ACL) vs. reactive (`PACKET_IN` → `FLOW_MOD`) OpenFlow rules.
- Overlapping IP addresses (`10.0.1.1`, `10.0.1.2`) isolated across different tenant VNIs (`100` vs `200`).
- Per-rule packet/byte counters and controller hit/miss tracking.

## 2. Optional Mininet Multi-Tenant Leaf-Spine Topology (Requires Root + Mininet)

```bash
sudo apt install -y mininet openvswitch-switch
sudo python3 weeks/week02_network_sdn/labs/mininet_topology.py
```

Creates a 1-spine, 2-leaf OVS topology with 4 hosts across two tenant subnets (`10.0.1.0/24` and `10.0.2.0/24`), runs `pingall`, and opens the Mininet CLI.

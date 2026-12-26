# Week 2 Cheatsheet — Network Virtualization, SDN & Geo-DCs

## Containers & Docker
- **OS-level virtualization** sharing the **host OS kernel** (startup: ms, size: MB).
- **Namespaces** = *visibility isolation* (`pid`, `net`, `mnt`, `ipc`, `uts`, `user`).
- **cgroups** = *resource limits* (CPU, memory, disk I/O, network).
- **OverlayFS/UnionFS** = read-only image layers + thin writable container layer.

## VM Networking: OVS vs. SR-IOV
| Property | Open vSwitch (SW) | SR-IOV (HW) |
| :--- | :--- | :--- |
| Speed / CPU overhead | Moderate / higher CPU | **Near-native / lowest CPU** |
| Live VM Migration | **Easy** | **Hard (HW-bound VF)** |
| Flexibility / Policies | High (OpenFlow, ACL, tunnels) | Fixed HW offloads |
- **SR-IOV:** **PF** (Physical Function, hypervisor-managed) + **VF** (Virtual Function, assigned directly to VM).
- **Mininet:** Single-machine SDN emulator using `netns` + `veth` + OVS.

## SDN Architecture
- Core idea: **Separate Control Plane (controller) from Data Plane (switches)**.
- **Southbound API:** Controller ↔ Switch (**OpenFlow**, OVSDB, P4Runtime).
- **Northbound API:** Controller ↔ Apps (REST APIs).
- **East/Westbound API:** Controller ↔ Controller (HA clustering / consensus).
- **OpenFlow Rule:** `Match` + `Priority` + `Counters` + `Actions` (`Forward`, `Drop`, `Modify`, `PACKET_IN`).

## Multi-Tenant Data Centers
- **VL2 (Microsoft):** Flat virtual L2 over Clos fabric.
  - **AA** (Application Address = VM ID, stable on migration) vs. **LA** (Location Address = physical ToR/host).
  - Uses **IP-in-IP encapsulation**, distributed Directory System, and **Valiant Load Balancing (VLB) + ECMP**.
- **NVP (VMware/Nicira):** Software overlay inside hypervisor OVS (STT/VXLAN/Geneve tunnels); zero physical switch changes.
- **VLAN vs. VXLAN:** 12-bit VLAN ($2^{12} = 4{,}096$) vs. 24-bit VXLAN VNI ($2^{24} \approx 16.7\text{M}$).

## Geo-Distributed Inter-DC WAN
- **MPLS / RSVP-TE:** Label switching; distributed greedy TE → **~30–40%** utilization.
- **Google B4:** SDN (OpenFlow) + merchant silicon + centralized max-min fair TE → **near 100%** utilization.
- **Microsoft SWAN:** Centralized TE + host rate limiting + **scratch capacity $s$** for congestion-free updates in $\le \lceil 1/s \rceil - 1$ steps.

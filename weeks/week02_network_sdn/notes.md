# Week 2: Network Virtualization, SDN & Geo-Distributed Clouds

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Docker & Linux Containers, VM Networking (SR-IOV vs Open vSwitch), Mininet, Software-Defined Networking (SDN), Multi-Tenant Data Centers, VL2, NVP, Geo-Distributed DCs, MPLS, Google B4, Microsoft SWAN.

---

## 1. Linux Containers & Docker

**Containers** provide **OS-level virtualization** by isolating processes on a **shared host kernel**. Instead of emulating hardware and booting a full Guest OS like a VM, a container simply groups processes with restricted views and resource quotas.

### Core Linux Kernel Primitives
| Primitive | Role | Examples |
| :--- | :--- | :--- |
| **Namespaces** | Isolate *what a process can see* | `pid`, `net`, `mnt`, `ipc`, `uts`, `user`, `cgroup` |
| **cgroups (Control Groups)** | Limit & meter *what a process can use* | CPU shares/quotas, RAM limits, block I/O, network bandwidth |
| **UnionFS / OverlayFS** | Layered copy-on-write (CoW) filesystem | Read-only base image layers + thin writable container layer |

### Virtual Machines vs. Containers (Docker)
| Feature | Virtual Machine (VM) | Container (Docker) |
| :--- | :--- | :--- |
| Virtualization layer | Hardware (via Hypervisor) | OS kernel (via Namespaces + cgroups) |
| Guest OS | Full separate OS per VM | Shares **host OS kernel** |
| Startup time | Seconds to minutes | Milliseconds |
| Disk / RAM footprint | GBs per VM | MBs per container |
| Isolation strength | **Stronger** (separate kernel) | Weaker (shared kernel attack surface) |
| Cross-OS support | Yes (Windows VM on Linux host) | No (Linux containers require Linux kernel) |
| Live migration | Mature (pre-copy / post-copy) | Harder (CRIU checkpoint/restore) |

**Docker Architecture:**
- **Docker Client (`docker` CLI)** → REST API → **Docker Daemon (`dockerd`)** → manages images, containers, networks, volumes (via `containerd` + `runc`).
- **Image:** Immutable, layered template built from a `Dockerfile`.
- **Container:** Running instance of an image with a thin writable top layer.

---

## 2. VM Networking: Hardware (SR-IOV) vs. Software (Open vSwitch)

Co-located VMs on a physical server must exchange packets with each other and the physical network.

### A. Software Switching — Open vSwitch (OVS)
**Open vSwitch (OVS)** is a production-quality, multilayer **software virtual switch** designed for multi-server virtualization and SDN control (OpenFlow).

```text
  [VM-1 eth0]       [VM-2 eth0]
       |                 |
   (vnet0 / tap)     (vnet1 / tap)
       +-------+---------+
               |
   +-----------v-----------+
   |     Open vSwitch      |  <-- Controlled via OpenFlow / OVSDB
   |  (ovs-vswitchd + DP)  |      Flow Table: Match -> Action
   +-----------+-----------+
               |
         [Physical NIC]
               |
      ToR Physical Switch
```

- **Key Advantages:** Rich programmable flow rules (L2/L3/L4 matching), VLAN/VXLAN tunneling, ACLs, QoS, seamless support for **live VM migration**.
- **Trade-off:** Consumes **host CPU cycles** for packet processing and memory copies between user/kernel space and VM rings.

### B. Hardware Virtualization — SR-IOV (Single Root I/O Virtualization)
**SR-IOV** is a PCIe specification allowing a **single physical NIC** to present itself as multiple independent PCIe devices directly to VMs.

| Concept | Meaning |
| :--- | :--- |
| **PF (Physical Function)** | Full-featured PCIe function managed by the hypervisor/host driver; configures and manages VFs. |
| **VF (Virtual Function)** | Lightweight PCIe function assigned **directly to a VM** (bypassing the hypervisor software switch & Dom0). |

| Criterion | Software (Open vSwitch) | Hardware (SR-IOV) |
| :--- | :--- | :--- |
| Packet path | VM → Hypervisor/OVS → NIC | VM → VF → Physical NIC (bypasses hypervisor) |
| Throughput & Latency | Moderate (CPU-bound at 10G/40G/100G) | **Near-native line rate**, very low latency |
| Host CPU overhead | Higher | Very low |
| Live VM Migration | **Easy** (software state moves) | **Difficult / limited** (tied to physical VF hardware) |
| Max endpoints | Practically unlimited (software) | Hardware-limited (fixed # of VFs per NIC) |
| Flexibility / Policies | Very rich (OpenFlow, stateful FW) | Limited to NIC hardware offloads |

### C. Mininet
**Mininet** is a lightweight network emulator using **Linux network namespaces (`netns`)**, `veth` pairs, and **Open vSwitch (OVS)** to emulate realistic SDN topologies (hosts, switches, links, controllers) on a single laptop.

---

## 3. Software-Defined Networking (SDN)

Traditional networks tightly couple the **control plane** (routing protocols like OSPF/BGP deciding *where* packets go) and the **data plane** (ASICs forwarding packets) inside every proprietary switch box.

### SDN Key Ideas
1. **Decouple Control Plane from Data Plane:** Switches become simple, fast forwarding devices.
2. **Logically Centralized Software Controller:** Maintains a global view of topology and traffic; computes optimal forwarding state (e.g., POX, Ryu, ONOS, OpenDaylight).
3. **Open, Programmable Interfaces:**
   - **Southbound API:** Controller ↔ Switches (**OpenFlow**, OVSDB, P4Runtime).
   - **Northbound API:** Controller ↔ Network Applications (REST APIs for TE, firewall, load balancer).
   - **East/Westbound API:** Controller ↔ Controller (for distributed controller clustering & consistency).

```text
+-------------------------------------------------------------------+
|  SDN Applications: Load Balancer | Firewall | Traffic Engineering |
+----------------------------^--------------------------------------+
                             |  Northbound API (REST / Python)
+----------------------------v--------------------------------------+
|          Logically Centralized SDN Controller (e.g., Ryu)         |
|              [Global Topology & Policy Engine]                    |
+----------------------------^--------------------------------------+
                             |  Southbound API (OpenFlow)
       +---------------------+---------------------+
       |                     |                     |
  [OVS Switch 1] <----> [OVS Switch 2] <----> [OVS Switch 3]
    (Data Plane: Match-Action Flow Tables in Hardware/Kernel)
```

### OpenFlow Match–Action Rule Model
Every switch maintains one or more **flow tables**. Each flow entry contains:
- **Match fields:** Ingress port, src/dst MAC, VLAN, src/dst IP, TCP/UDP ports, etc.
- **Priority:** Higher numeric priority wins when multiple rules match.
- **Counters:** Packet count, byte count, duration.
- **Actions / Instructions:** `Forward(port)`, `Drop`, `ModifyHeader`, `SendToController (PACKET_IN)`.

### SDN Evolution & Challenges
- **Evolution:** Active Networking → 4D / RCP (clean slate control plane) → Ethane (centralized policy) → **OpenFlow (Stanford, 2008)** → Google B4 / Microsoft SWAN / VMware NSX → P4 programmable data planes.
- **Key Challenges:**
  1. **Controller Scalability & Latency:** Single controller can become a bottleneck for `PACKET_IN` events.
  2. **Availability & Consistency:** Distributed controllers need consensus/state sync (Raft/ZooKeeper/Paxos) without sacrificing reactivity.
  3. **Failure Handling:** Control-channel outage, switch crash recovery, link failure convergence.
  4. **Security:** Compromising the logically centralized controller compromises the entire network.
  5. **Incremental Deployment:** Interoperability with legacy BGP/OSPF routers.

---

## 4. Multi-Tenant Data Centers, VL2 & NVP

In a multi-tenant cloud DC, thousands of independent tenants share the same physical Clos/leaf-spine fabric while expecting:
- **L2/L3 Isolation:** Tenant A must not sniff or spoof Tenant B's traffic.
- **Address Space Independence:** Two tenants can both use `10.0.0.1/24` simultaneously.
- **Agile VM Migration:** A VM should keep its IP address regardless of which physical rack it migrates to.
- **High Bisection Bandwidth & Load Balancing:** Avoid hotspots on core links.

### A. VL2 (Virtual Layer 2 — Microsoft Research, SIGCOMM 2009)
VL2 makes a large Clos data center look like one giant **virtual L2 switch** with flat addressing and uniform high capacity.
- **Core Technique 1 — Locator / Identifier Split:**
  - **AA (Application Address):** Tenant-visible stable IP address assigned to the VM (never changes on migration).
  - **LA (Location Address):** Physical topological IP address of the server/ToR hosting the VM.
  - **IP-in-IP Encapsulation:** Packets use `(src_LA, dst_LA)` in the outer header and `(src_AA, dst_AA)` in the inner header.
- **Core Technique 2 — Directory System:** Highly available distributed lookup service mapping `AA -> LA`.
- **Core Technique 3 — Valiant Load Balancing (VLB):** To handle unpredictable traffic matrices across the Clos fabric, traffic is first bounced to a **random intermediate switch** using **ECMP** before going to its destination ToR — spreads load evenly without central scheduling!

### B. NVP (Network Virtualization Platform — VMware/Nicira, NSDI 2014)
NVP provides **software-only network virtualization** inside hypervisor vSwitches (OVS) with zero changes to underlying physical switches.
- **Overlay Tunnels:** Encapsulates tenant L2 frames over the physical L3 IP underlay using **STT** (Stateless Transport Tunneling), **VXLAN** (UDP 4789, 24-bit VNI → 16M virtual networks), or **Geneve**.
- **Controller Cluster:** Runs Onix-based distributed controllers that compile logical tenant networks (logical switches, routers, ACLs) into OVS flow rules installed across hypervisors via **OVSDB + OpenFlow**.
- **Scale Challenge Solved:** Broadcast/multicast/ARP suppression and hypervisor-level pipeline caching (megaflows) keep CPU overhead low even at scale.

---

## 5. Geo-Distributed Data Centers & Inter-DC Networking

Major cloud providers operate multiple geographically separated data centers interconnected by **private Wide Area Networks (WANs)**. Traffic splits into:
- **User-facing (latency-sensitive):** Small, interactive requests (search, API calls).
- **Elastic / Batch (bandwidth-hungry):** VM/data replication, backups, MapReduce transfers between DCs.

### MPLS (Multiprotocol Label Switching)
Traditional IP routing picks shortest paths (OSPF), causing some links to congest while parallel paths sit idle.
- **MPLS** inserts a short fixed-length **label** between L2 and L3 headers and forwards packets along explicit **Label Switched Paths (LSPs)** engineered via **RSVP-TE**.
- **Limitation:** Distributed RSVP-TE switches make greedy, uncoordinated path decisions → typical private WAN link utilization is only **30–40%** (must reserve huge headroom for failures and bursts).

### Google B4 (SIGCOMM 2013)
Google's **software-defined inter-DC WAN** connecting global data centers using commodity merchant-silicon switches running **OpenFlow**.
- **Centralized Traffic Engineering (TE):** Global controller knows *exact* application demands and link capacities → computes optimal **max-min fair** allocations across multiple paths.
- **Split Architecture:** Local routing (Quagga/BGP/IS-IS) handles basic connectivity and failures; centralized **SDN TE Server** computes optimal tunnels and pushes forwarding groups via OpenFlow.
- **Result:** Drove average inter-DC WAN link utilization from ~30–40% up to **nearly 100%** (while prioritizing latency-sensitive traffic over bulk transfers)!

### Microsoft SWAN (SIGCOMM 2013)
**SWAN (Software-driven WAN)** achieves high utilization (~98% in simulation) on Microsoft's inter-DC WAN by coordinating *both* **traffic rates at sending hosts** and **network paths in switches**.
- **Key Problem Solved — Congestion-Free Network Updates:** Switching from old routing state $R_{\text{old}}$ to new routing state $R_{\text{new}}$ mid-flight can cause temporary link over-subscription.
- **SWAN's Solution — Scratch Capacity ($s$):** Leaves a small fraction $s$ (e.g., 10%) of free capacity on every link, enabling SWAN to transition between configurations in a provably **congestion-free sequence of at most $\lceil 1/s \rceil - 1$ steps** (with small TCAM rule churn!).

| Feature | Traditional MPLS / RSVP-TE | Google B4 | Microsoft SWAN |
| :--- | :--- | :--- | :--- |
| Control plane | Distributed routers | Centralized SDN (OpenFlow) | Centralized SDN + host rate-limiting |
| Link utilization | ~30–40% | **Near 100%** | **Up to ~98%** |
| Hardware | Expensive proprietary routers | Commodity merchant silicon | OpenFlow switches + host agents |
| Key hallmark | Greedy distributed LSPs | Max-min fair multipath TE | **Scratch capacity** for congestion-free updates |

---

## 6. Worked Numerical Example: SWAN Scratch Capacity & VXLAN IDs

1. **SWAN Update Steps:** If SWAN reserves **scratch capacity $s = 0.20$ (20%)** on every inter-DC link, what is the upper bound on transition steps to move between two valid configurations without congestion?
   $$\text{Steps} \le \left\lceil \frac{1}{s} \right\rceil - 1 = \left\lceil \frac{1}{0.20} \right\rceil - 1 = 5 - 1 = \mathbf{4\text{ steps}}$$
2. **VLAN vs. VXLAN Tenant Limit:** Classic IEEE 802.1Q VLAN uses a **12-bit** tag → $2^{12} = 4096$ networks (usable ~4094). **VXLAN** uses a **24-bit** VNI → $2^{24} = \mathbf{16{,}777{,}216}$ (~16M) isolated tenant networks!

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Namespaces vs. cgroups:** **Namespaces** = *visibility isolation* (PID, net, mnt). **cgroups** = *resource usage limits* (CPU, RAM, I/O). Don't swap them!
> 2. **SR-IOV vs. OVS:** **SR-IOV** gives higher throughput and lower CPU overhead via hardware VFs, **but** makes live VM migration harder than software **OVS**.
> 3. **SDN Southbound vs. Northbound:** **OpenFlow** is a **Southbound** protocol (Controller → Switch), *NOT* Northbound (App → Controller).
> 4. **VL2 Addressing:** **AA (Application Address)** stays fixed on migration; **LA (Location Address)** changes with the physical host/ToR. VL2 uses **Valiant Load Balancing (VLB)** + **ECMP**.
> 5. **B4 vs. SWAN:** **B4** = Google's OpenFlow inter-DC WAN achieving **~100% utilization** via centralized TE. **SWAN** = Microsoft's inter-DC WAN using **scratch capacity** for congestion-free updates.
> 6. **VLAN vs. VXLAN:** VLAN = 12-bit (~4K IDs); VXLAN = 24-bit (~16M VNIs).

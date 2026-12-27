# Week 2: Network Virtualization, SDN & Geo-Distributed Clouds

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Docker & Linux Containers (Namespaces, cgroups, OverlayFS), VM Networking (SR-IOV vs Open vSwitch), Mininet, SDN (Key Ideas, Evolution, OpenFlow, Challenges), Multi-Tenant Data Centers, Network Virtualization, VL2, NVP, Geo-Distributed DCs, Inter-DC Networking, MPLS, Google B4, Microsoft SWAN.

---

## 1. Linux Containers & Docker

**Containers** implement **OS-level virtualization**: multiple isolated user-space environments share a **single host Linux kernel**. Unlike VMs, containers do *not* emulate hardware or boot a separate guest OS kernel.

### The Three Core Linux Kernel Primitives
| Primitive | What It Does | Concrete Examples |
| :--- | :--- | :--- |
| **Namespaces** | Isolate **visibility** (*what a process can see*) | `pid` (process IDs), `net` (NICs, IPs, routes, ports), `mnt` (mount points), `ipc` (shared memory/semaphores), `uts` (hostname), `user` (UID/GID mapping), `cgroup` |
| **cgroups (Control Groups)** | Enforce **resource limits & accounting** (*what a process can use*) | CPU shares / CFS quota, memory hard limit (triggers **OOM killer** if exceeded), block I/O bandwidth, network priority, PID count |
| **UnionFS / OverlayFS** | **Layered copy-on-write (CoW)** filesystem | `lowerdir` (read-only image layers) + `upperdir` (thin writable container layer) + `merged` (unified view) |

> **How CoW works in OverlayFS:** Reading a file reads straight from the shared read-only `lowerdir`. The *first* time a container modifies a file, OverlayFS copies it up into its private `upperdir` and edits the copy — leaving the base image untouched for every other container!

### Virtual Machines vs. Containers (Docker)
| Feature | Virtual Machine (VM) | Container (Docker) |
| :--- | :--- | :--- |
| **Virtualization boundary** | Hardware layer (via Hypervisor) | OS kernel layer (Namespaces + cgroups) |
| **Kernel** | Independent full Guest OS kernel per VM | **Shares host Linux kernel** |
| **Startup time** | Seconds to minutes | **Milliseconds** |
| **Disk / RAM footprint** | Gigabytes per VM | Megabytes per container |
| **Security isolation** | **Stronger** (kernel exploit stays inside VM unless hypervisor breaks) | Weaker (kernel bug compromises host & sibling containers) |
| **Mixed OS support** | Yes (Windows VM on Linux host) | No (Linux containers require Linux kernel) |
| **Live migration** | Mature (pre-copy / post-copy) | Harder (requires user-space **CRIU** checkpoint/restore) |

### Docker Runtime Architecture & Networking Modes
- **Control flow:** `docker` CLI → REST API → **`dockerd`** (Docker Daemon) → **`containerd`** (lifecycle/images) → **`runc`** (OCI runtime that invokes Linux `clone()` namespaces + cgroups).
- **Image vs. Container:** An **image** is an immutable stack of read-only layers (built from a `Dockerfile`). A **container** is a running instance adding one thin writable layer on top.
- **Common Docker Network Drivers:** `bridge` (default isolated L2 bridge + NAT on host), `host` (shares host `net` namespace — zero NAT overhead, port conflicts possible), `none` (loopback only), `overlay` (multi-host VXLAN tunnel for Swarm/clusters).

---

## 2. VM Networking: Software (Open vSwitch) vs. Hardware (SR-IOV)

Co-located VMs on a physical server must communicate with each other and external racks at high speed while enforcing tenant security policies.

### A. Software Switching — Open vSwitch (OVS)
**Open vSwitch (OVS)** is a production multilayer **software virtual switch** designed for multi-server virtualization and programmable SDN control.

```text
   [VM-1 eth0]            [VM-2 eth0]
        |                      |
   (vnet0 / tap)          (vnet1 / tap)
        +----------+-----------+
                   |
   +---------------v---------------+
   |    Open vSwitch (OVS)         |  <-- Controlled via OpenFlow / OVSDB
   |  - ovs-vswitchd (user space)  |      1st packet: slow path (user space)
   |  - kernel datapath (cache)    |      Next packets: fast path (megaflow!)
   +---------------+---------------+
                   |
            [Physical NIC]
                   |
              ToR Switch
```

- **Two-Path Architecture (Crucial for Performance):**
  1. **Slow path (`ovs-vswitchd` in user space):** First packet of a new flow misses the kernel cache, goes to user space to evaluate OpenFlow tables, and installs a cached wildcard rule (**megaflow**).
  2. **Fast path (kernel datapath):** All subsequent packets of the flow match the megaflow cache directly in kernel space — no user-space context switch!
- **Pros:** Extremely flexible (OpenFlow L2/L3/L4 matching, VLAN/VXLAN/Geneve/STT tunneling, ACLs, QoS, sFlow/NetFlow) and **easy live VM migration** (software state moves with the VM).
- **Cons:** Consumes **host CPU cycles** and memory bandwidth at 10G/40G/100G line rates.

### B. Hardware Virtualization — SR-IOV (Single Root I/O Virtualization)
**SR-IOV** is a PCIe specification allowing **one physical NIC** to slice itself into multiple independent hardware PCIe interfaces assigned straight to VMs — completely bypassing the hypervisor software switch!

| Component | Meaning |
| :--- | :--- |
| **PF (Physical Function)** | Full-featured PCIe function owned by the hypervisor/host driver; configures, allocates, and manages VFs. |
| **VF (Virtual Function)** | Lightweight PCIe function assigned **directly to a guest VM** (bypasses OVS & Dom0); handles Tx/Rx data path straight through DMA. |
| **VEB / VEPA** | Internal hardware switch inside the SR-IOV NIC (**VEB** = Virtual Ethernet Bridge switching VM-to-VM locally on NIC; **VEPA** = bounces traffic out to external ToR switch for policy inspection). |

| Criterion | Software (Open vSwitch) | Hardware (SR-IOV) |
| :--- | :--- | :--- |
| **Data path** | VM → Hypervisor/OVS → Physical NIC | VM → VF → Physical NIC (**bypasses hypervisor**) |
| **Throughput & Latency** | Moderate (CPU-bound at high line rates) | **Near-native line rate**, minimal jitter/latency |
| **Host CPU overhead** | Higher | **Very low** |
| **Live VM Migration** | **Easy** (pure software state) | **Hard / restricted** (VM bound to physical hardware VF) |
| **Max virtual ports** | Virtually unlimited | Hardware-capped (fixed # of VFs per NIC, e.g., 64–256) |
| **Policy flexibility** | Very rich (OpenFlow, stateful FW, overlays) | Limited to NIC hardware offload features |

### C. Mininet (Single-Machine SDN Emulator)
**Mininet** creates realistic multi-switch, multi-host SDN networks on a single Ubuntu laptop using **three lightweight Linux mechanisms**:
1. **Network namespaces (`netns`)** → each virtual host gets its own isolated network stack, IP, and routing table.
2. **Virtual Ethernet (`veth`) pairs** → act as virtual patch cables connecting hosts to switches and switches to switches.
3. **Open vSwitch (OVS) + `tc` (Traffic Control)** → acts as programmable OpenFlow switches with configurable link bandwidth/delay/loss (`TCLink`).

- **Advantage:** Runs **real unmodified Linux apps and SDN controllers** (`Ryu`, `POX`, `ONOS`) at near-zero RAM cost.
- **Limitation:** Shares the **host CPU and kernel clock** — cannot accurately emulate 10 Gbps+ hardware line rates when CPU-saturated.

---

## 3. Software-Defined Networking (SDN)

Traditional networking embeds **all three planes** inside every proprietary switch/router box:
1. **Data Plane:** High-speed packet forwarding in ASICs (line rate).
2. **Control Plane:** Distributed routing protocols (OSPF, BGP, STP) computing forwarding tables.
3. **Management Plane:** CLI/SNMP configuration, monitoring, policies.

### SDN's Core Architectural Ideas
1. **Decouple Control Plane from Data Plane:** Switches become simple, fast programmable forwarding elements; control intelligence moves to software.
2. **Logically Centralized Controller:** Maintains a **global network view** (topology, link loads, failures) and installs rules consistently across switches.
3. **Open, Standardized Interfaces:**
   - **Northbound API:** Controller ↔ Network Applications (REST / Python APIs for TE, firewall, load balancer).
   - **Southbound API:** Controller ↔ Data-Plane Switches (**OpenFlow**, OVSDB, P4Runtime, NETCONF).
   - **East/Westbound API:** Controller ↔ Controller (state synchronization, leader election, fault tolerance in distributed controller clusters like Onix/ONOS).

```text
+----------------------------------------------------------------------+
|  SDN Applications: Load Balancer | Firewall | Traffic Engineering    |
+-----------------------------^----------------------------------------+
                              |   Northbound API (REST / Python)
+-----------------------------v----------------------------------------+
|       Logically Centralized SDN Controller (e.g., Ryu / ONOS)        |
|    [Global Topology Discovery | Routing | Policy | Fault Engine]     |
+-----------------------------^----------------------------------------+
                              |   Southbound API (OpenFlow)
         +--------------------+--------------------+
         |                    |                    |
   [OVS Switch 1] <----> [OVS Switch 2] <----> [OVS Switch 3]
   (Data Plane: Pipeline of Match-Action Flow Tables + Counters)
```

### OpenFlow Flow Table Mechanics
Each flow entry inside an OpenFlow switch contains:
- **Match Fields:** Ingress port, src/dst MAC, EtherType, VLAN ID/priority, src/dst IP, IP proto, TCP/UDP ports (wildcardable!).
- **Priority:** Higher numeric value **always wins** when multiple entries match a packet.
- **Counters:** Packet count, byte count, duration (used by controller for traffic engineering!).
- **Timeouts:** **`idle_timeout`** (expires if no packet matches for $t$ seconds) and **`hard_timeout`** (expires unconditionally after $t$ seconds).
- **Instructions / Actions:** `OUTPUT(port)`, `DROP`, `SET_FIELD` (rewrite header), `PUSH/POP_VLAN`, `GOTO_TABLE` (multi-table pipeline), or **`CONTROLLER` (`PACKET_IN`)**.

**Two Operating Modes:**
- **Reactive Mode:** Switch tables start empty; first packet of each flow triggers **`PACKET_IN`** → controller computes path → installs **`FLOW_MOD`**. Higher first-packet latency, dynamic fine-grained control.
- **Proactive Mode:** Controller pre-populates rules *before* traffic arrives (zero `PACKET_IN` delay, better resilience if controller temporarily disconnects!).

### SDN Evolution & Key Challenges
- **Historical Evolution:** Active Networking (1990s) → **4D / RCP** (separating routing from routers) → **SANE / Ethane** (centralized security policy) → **OpenFlow (Stanford, 2008)** → **Google B4 / Microsoft SWAN / VMware NVP** → **P4** (programmable parser + match-action ASICs).
- **Five Major Challenges:**
  1. **Controller Scalability:** High `PACKET_IN` rates can overwhelm a single controller CPU/link.
  2. **Distributed Controller Consistency:** Running multiple controllers for HA creates classic distributed-systems trade-offs (strong consistency vs. reaction latency).
  3. **Failure Handling:** Control-channel outage, switch crash, and fast link-failover convergence.
  4. **Security & Single Point of Trust:** Compromising the central controller compromises the **entire** network fabric.
  5. **Incremental Deployment:** Interoperating smoothly with legacy OSPF/BGP routers.

---

## 4. Multi-Tenant Data Centers, VL2 & NVP

Modern cloud data centers use **Clos / Leaf–Spine** topologies instead of legacy 3-tier spanning-tree hierarchies to eliminate blocked links and deliver high **bisection bandwidth**.
- **Bisection Bandwidth:** Worst-case aggregate bandwidth available when cutting the network topology in half (equal node counts).
- **Oversubscription Ratio:** Ratio of worst-case server access bandwidth to uplink bandwidth leaving a rack/pod (e.g., 40 × 10G servers sharing 4 × 40G uplinks = `400G : 160G = 2.5 : 1`).
- **Four Multi-Tenancy Requirements:** (1) L2/L3 isolation, (2) overlapping IP address independence, (3) agile VM migration (keep same IP anywhere), (4) uniform high load balancing across all paths.

### A. VL2 (Virtual Layer 2 — Microsoft Research, SIGCOMM 2009)
VL2 makes a massive Clos data center look like **one flat virtual Layer 2 switch** with agility and uniform capacity across all servers.

```text
  Src VM (AA1) on Host H1 (LA1)
         |
         v  [Lookup AA2 -> LA2 in Directory System]
  Encap: Outer (src=LA1, dst=LA_int) | Inner (src=AA1, dst=AA2)
         |
         v  (ECMP bounce to random Intermediate Spine Switch — VLB!)
  Decap & Re-encap toward dst=LA2
         |
         v  Dst ToR strips outer header -> delivers to Dst VM (AA2) on H2 (LA2)
```

- **Locator / Identifier Split:**
  - **AA (Application Address):** Tenant-visible IP assigned to the VM — **stays fixed** even if the VM migrates across racks!
  - **LA (Location Address):** Physical topological IP of the server/ToR currently hosting the VM.
- **IP-in-IP Encapsulation:** Packets carry `(src_LA, dst_LA)` in the outer header so physical switches route using tiny, stable LA tables, while `(src_AA, dst_AA)` sits untouched inside.
- **Directory System:** Distributed, replicated lookup service mapping `AA -> LA` (queried by lightweight host/hypervisor shims).
- **Valiant Load Balancing (VLB) + ECMP:** To handle unpredictable, bursty traffic matrices without central scheduling, every flow is bounced first through a **random intermediate spine switch** using **ECMP** (Equal-Cost Multi-Path), then routed to the destination ToR. Spreads traffic evenly across *all* Clos paths!

### B. NVP (Network Virtualization Platform — VMware/Nicira, NSDI 2014)
NVP implements complete multi-tenant virtual networks **strictly in software inside hypervisor vSwitches (OVS)** — **zero changes** to physical underlay switches!
- **Overlay Tunneling:** Encapsulates tenant L2 frames over the physical L3 IP network using **STT** (Stateless Transport Tunneling, leverages NIC TCP TSO offload), **VXLAN** (UDP port 4789, **24-bit VNI**), or **Geneve** (extensible TLV headers).
- **Distributed Control Plane (Onix):** Controllers translate logical tenant abstractions (logical switches, logical routers, ACLs) into concrete OVS flow entries pushed via **OVSDB + OpenFlow**.
- **Broadcast / ARP Suppression:** Instead of flooding ARP broadcasts to thousands of VMs across the underlay, hypervisor controllers resolve known IP→MAC mappings directly!

| Tunneling Standard | Identifier Width | Max Isolated Networks | Overhead Notes |
| :--- | :---: | :---: | :--- |
| **IEEE 802.1Q VLAN** | **12-bit** VID | `2^12 = 4,096` (~4,094 usable) | Underlay L2 tag; far too small for public clouds |
| **VXLAN** | **24-bit** VNI | `2^24 = 16,777,216` (~16.7M) | +50 bytes outer header (MAC + IP + UDP + VXLAN) |
| **NVGRE / Geneve** | **24-bit** VSID/VNI | `2^24 = 16,777,216` (~16.7M) | Geneve adds flexible option metadata |

---

## 5. Geo-Distributed Data Centers & Inter-DC WANs

Cloud providers link global data centers using **private long-haul fiber WANs** carrying two very different traffic classes:
1. **Interactive / User-facing:** Small, latency-sensitive requests (search, API responses) — highest priority!
2. **Elastic / Bulk:** Huge asynchronous replication, backups, MapReduce shuffles — bandwidth-hungry, tolerates delay.

### A. MPLS (Multiprotocol Label Switching) & RSVP-TE
- Inserts a **32-bit MPLS shim header** (`20-bit Label`, `3-bit TC`, `1-bit Bottom-of-Stack`, `8-bit TTL`) between L2 and L3.
- **LER (Label Edge Router)** pushes/pops labels at WAN edge; **LSR (Label Switch Router)** swaps labels in the core along explicit **LSPs (Label Switched Paths)**.
- **RSVP-TE** sets up LSPs dynamically in a **distributed, greedy** manner.
- **Big Limitation:** Uncoordinated routers pack flows greedily and keep huge headroom for bursts/failures → average private WAN link utilization is only **~30–40%**.

### B. Google B4 (Jain et al., SIGCOMM 2013)
Google's **software-defined inter-DC WAN** connecting global data centers using **commodity merchant-silicon switches** running **OpenFlow**.
- **Three-Layer Split Architecture:**
  1. **Switch Hardware Layer:** Simple OpenFlow switches (cheap merchant silicon instead of huge proprietary routers).
  2. **Site Controller Layer:** Local **Quagga** (BGP/IS-IS) maintains basic connectivity & fast local failure routing; **SDN Gateway** abstracts switch state to the global controller.
  3. **Global TE Server (Centralized):** Knows *every* application's exact demand and *every* link's capacity → runs **max-min fair multipath allocation** and pushes weighted ECMP groups via OpenFlow!
- **Key Achievement:** Drove average inter-DC WAN link utilization from ~30–40% up to **nearly 100%**, while protecting latency-sensitive user traffic via priority queues.

### C. Microsoft SWAN (Hong et al., SIGCOMM 2013)
**SWAN (Software-driven WAN)** achieves high utilization (up to **~98%**) by coordinating **both** network paths inside OpenFlow switches **and** sending rates at host-side agents.
- **Core Problem — Transient Congestion During Updates:** Updating multiple switches simultaneously from old routing state $R_{\text{old}}$ to new state $R_{\text{new}}$ can temporarily push a link over 100% capacity if packets follow mixed old/new rules.
- **SWAN's Solution — Scratch Capacity ($s$):** Leaves a small fraction $s \in (0, 1)$ (e.g., 10%) of free capacity on *every* link. Using linear programming, SWAN shifts traffic in a provably **congestion-free sequence of intermediate stages**:
  $$\text{Transition Stages} \le \left\lceil \frac{1}{s} \right\rceil - 1$$
- **TCAM Rule Budget:** Also optimizes rule placement to fit inside limited switch **TCAM** hardware tables.

### Inter-DC WAN Comparison Table
| Feature | Traditional MPLS / RSVP-TE | Google B4 | Microsoft SWAN |
| :--- | :--- | :--- | :--- |
| **Control plane** | Distributed routers | Centralized SDN (OpenFlow) + local Quagga | Centralized SDN + host rate-limiting |
| **Average link utilization** | ~30–40% | **Near 100%** | **Up to ~98%** |
| **Switch hardware** | Expensive proprietary routers | Commodity merchant silicon | OpenFlow switches |
| **Signature technique** | Greedy distributed LSPs | **Max-min fair multipath TE** | **Scratch capacity $s$** for congestion-free updates |

---

## 6. Worked Numerical Examples

1. **SWAN Scratch Capacity Update Steps:**
   - If $s = 0.20$ (20% reserved headroom): $\lceil 1 / 0.20 \rceil - 1 = 5 - 1 = \mathbf{4\text{ steps}}$.
   - If $s = 0.10$ (10% reserved headroom): $\lceil 1 / 0.10 \rceil - 1 = 10 - 1 = \mathbf{9\text{ steps}}$. *(Smaller scratch = higher utilization, but more update steps!)*
2. **VLAN vs. VXLAN Scale:**
   - 12-bit VLAN: $2^{12} = 4{,}096$ networks.
   - 24-bit VXLAN: $2^{24} = 16{,}777{,}216$ networks (**4,096×** more isolated tenant networks!).
3. **Oversubscription Ratio:**
   - A rack holds **32 servers**, each with a **10 Gbps** NIC (total server BW = 320 Gbps). The ToR switch connects to spine switches via **2 × 40 Gbps** uplinks (total uplink BW = 80 Gbps).
   - $\text{Oversubscription} = \frac{320}{80} = \mathbf{4 : 1}$.

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Namespaces vs. cgroups:** **Namespaces** = *visibility isolation* (`pid`, `net`, `mnt`). **cgroups** = *resource usage limits* (CPU, RAM, I/O). Don't swap them!
> 2. **SR-IOV vs. OVS:** **SR-IOV** gives higher throughput & lower CPU overhead via hardware **VFs**, **but** makes live VM migration *harder* than software **OVS**.
> 3. **OpenFlow Interface:** **OpenFlow** is a **Southbound API** (Controller ↔ Switch), *NOT* Northbound (App ↔ Controller).
> 4. **OpenFlow Rule Selection:** When multiple rules match a packet, the **highest priority number** always wins (not the longest rule or first-installed rule).
> 5. **VL2 Addressing:** **AA (Application Address)** stays fixed across VM migration; **LA (Location Address)** changes with the physical host/ToR.
> 6. **VLAN vs. VXLAN:** VLAN = **12-bit** (~4K); VXLAN = **24-bit** (~16.7M VNIs).
> 7. **Google B4 vs. Microsoft SWAN:** **B4** = OpenFlow + Quagga + max-min fair TE (**~100%** link utilization). **SWAN** = **scratch capacity $s$** for congestion-free updates in $\le \lceil 1/s \rceil - 1$ steps.

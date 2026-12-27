# Week 1: Introduction to Clouds, Virtualization & Live VM Migration

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Coverage:** Why/What is Cloud, Cloud vs Distributed, Utility Computing, Massive Scale, HaaS/IaaS/PaaS/SaaS, Data-Intensive Computing, Public/Private/Hybrid/Community Clouds, Virtualization Benefits, Bare-Metal vs Hosted Hypervisors, Processor/Memory/Full/Para/Device Virtualization, Enterprise Data Centers & Workloads, Sandpiper Architecture, Black-Box vs Gray-Box Monitoring, Live VM Migration (Pre-Copy & Post-Copy), Hotspot Mitigation.

---

## 1. Why Cloud Computing? What Is a Cloud?

**NIST Definition:** Cloud computing is a model for enabling ubiquitous, convenient, on-demand network access to a shared pool of configurable computing resources (networks, servers, storage, applications, and services) that can be rapidly provisioned and released with minimal management effort or service provider interaction.

### Why Cloud Emerged (The Economic & Technical Drivers)
1. **Avoiding the Provisioning Dilemma (Under- vs. Over-Provisioning):**
   - **Over-provisioning** for peak load (e.g., festival sales, exam result day) leaves 70–90% of expensive servers idle during normal hours — massive wasted **CapEx** (Capital Expenditure).
   - **Under-provisioning** drops user requests, hurts latency, and violates SLAs — permanent revenue and reputation loss.
   - Cloud solves both via **elasticity**: scale out during spikes, scale in when load drops.
2. **Economies of Scale:** Warehouse-scale cloud providers buy hardware, electricity, cooling, and network transit in bulk, slashing per-unit costs by 3–7× compared to small enterprise server rooms.
3. **Statistical Multiplexing:** Combining uncorrelated workloads from thousands of tenants smooths out aggregate demand. The peak of the sum of loads is much smaller than the sum of individual peaks!
4. **Hardware Failure as the Norm:** In a 10,000+ server data center, disk, RAM, NIC, and PSU failures happen **every single day**. Instead of buying ultra-expensive fault-tolerant mainframes (scale-up), clouds run cheap commodity hardware (scale-out) and handle failures in software.
5. **Energy Efficiency (PUE):** Cloud data centers optimize **Power Usage Effectiveness**:
   $$\text{PUE} = \frac{\text{Total Facility Power}}{\text{IT Equipment Power}} \ge 1.0$$
   Ideal PUE = `1.0`. Small enterprise rooms average `2.0–2.5`, while hyperscale cloud DCs achieve `1.1–1.2`.

### Five Essential NIST Characteristics
| Characteristic | Technical Meaning | Exam Cue |
| :--- | :--- | :--- |
| **On-demand self-service** | Users provision compute/storage automatically via API/portal without human provider tickets. | Zero human interaction |
| **Broad network access** | Services accessed over standard HTTP/TCP from heterogeneous thin or thick clients. | Laptops, phones, tablets |
| **Resource pooling** | Provider pools physical/virtual resources across **multiple tenants** dynamically (location independence). | Multi-tenancy |
| **Rapid elasticity** | Capacity expands and contracts rapidly (often automatically), appearing unlimited to consumers. | Auto-scaling |
| **Measured service** | Automated metering tracks CPU-hours, GB-months, and egress bytes for billing and optimization. | Pay-per-use |

### Cloud Computing vs. Traditional Distributed Computing
| Dimension | Traditional Distributed Computing | Cloud Computing |
| :--- | :--- | :--- |
| **Primary goal** | Cooperatively solve large scientific/parallel problems across networked nodes | Deliver elastic, metered, virtualized IT resources as a utility service |
| **Ownership** | Usually single organization (university grid, HPC cluster) | Provider owns & operates infrastructure; tenants rent on demand |
| **Scale & Elasticity** | Often fixed cluster size; manual hardware expansion | Elastic auto-scaling from 1 to 10,000+ nodes |
| **Multi-tenancy & Isolation** | Often single-tenant or cooperative batch users | Strong isolation (VMs/containers) between mutually untrusted tenants |
| **Economic model** | Upfront budget / internal allocation (CapEx) | Metered pay-as-you-go billing (OpEx) |
| **Relationship** | Foundational science (consensus, clocks, replication, storage) | Commercial & architectural realization built **on top of** distributed systems |

---

## 2. Utility Computing, Massive Scale & Data-Intensive Computing

- **Utility Computing:** Packaging compute, storage, and networking like electricity or water — users pay *only* for what they consume (e.g., per vCPU-second, per GB-month). Converts unpredictable upfront **CapEx** into elastic **OpEx**.
- **Massive Scale:** Hyperscale cloud data centers operate **tens to hundreds of thousands of commodity servers** organized in racks, rows, clusters, and global **Availability Zones (AZs)** / **Regions**. At this scale, even a 0.1% failure rate means dozens of failed machines simultaneously.
- **Data-Intensive Computing:** Workloads dominated by **I/O, storage throughput, and network data movement** rather than pure CPU FLOPs (e.g., web indexing, clickstream analytics, genomics, log processing).
  - **Golden Rule:** **Move computation to the data**, rather than dragging petabytes of data across saturated network links to a central compute node. (This directly motivates MapReduce, HDFS, and Apache Spark.)

---

## 3. Cloud Service Models: HaaS / IaaS / PaaS / SaaS

```text
+-------------------+-------------------+-------------------+-------------------+
|   On-Premises     |       IaaS        |       PaaS        |       SaaS        |
+-------------------+-------------------+-------------------+-------------------+
| Applications      | Applications      | Applications      | [Applications]    |  <- Provider
| Data              | Data              | Data              | [Data]            |     Manages
| Runtime           | Runtime           | [Runtime]         | [Runtime]         |
| Middleware        | Middleware        | [Middleware]      | [Middleware]      |
| OS                | OS                | [OS]              | [OS]              |
| Virtualization    | [Virtualization]  | [Virtualization]  | [Virtualization]  |
| Servers           | [Servers]         | [Servers]         | [Servers]         |
| Storage           | [Storage]         | [Storage]         | [Storage]         |
| Networking        | [Networking]      | [Networking]      | [Networking]      |
+-------------------+-------------------+-------------------+-------------------+
  [ ... ] = Managed by Cloud Provider     Unbracketed = Managed by Customer
```

| Model | Full Name | Provider Exposes | Consumer Controls | Real-World Examples |
| :--- | :--- | :--- | :--- | :--- |
| **HaaS** | Hardware as a Service | Raw physical bare-metal servers/racks (bottom layer beneath IaaS) | Hypervisor/OS, virtualization, apps | Bare-metal dedicated servers, rack colocation |
| **IaaS** | Infrastructure as a Service | Virtual machines, block/object storage, VPCs, load balancers | Guest OS, runtime, middleware, apps, data | AWS EC2/S3, GCP Compute Engine, Azure VMs, OpenStack |
| **PaaS** | Platform as a Service | Managed OS, runtime, middleware, DB, auto-scaling platform | Application source code and app data | Google App Engine, Heroku, AWS Elastic Beanstalk |
| **SaaS** | Software as a Service | Turnkey end-user software via browser/API | User configuration and data only | Gmail, Salesforce, Microsoft 365, Google Docs |

> **Responsibility Rule:** Moving left → right (**On-Prem → IaaS → PaaS → SaaS**), the **provider manages more** and the **consumer gains speed/simplicity while losing low-level control**.

---

## 4. Deployment Models: Public, Private, Hybrid & Community Clouds

| Model | Ownership & Tenancy | Cost Profile | Control & Security | Elasticity |
| :--- | :--- | :--- | :--- | :--- |
| **Public Cloud** | Owned by third-party provider; **multi-tenant** shared hardware | Pure OpEx (zero upfront CapEx) | Standard compliance / SLAs; less physical control | Very high (vast pool) |
| **Private Cloud** | Dedicated to **single organization** (on-prem or hosted) | High CapEx + maintenance OpEx | Maximum control, strict regulatory/data-sovereignty compliance | Limited by owned capacity |
| **Hybrid Cloud** | Combines private + public clouds via encrypted interconnects | Balanced (base on private, burst to public) | Sensitive data stays private; elastic load bursts to public | High (cloud bursting) |
| **Community Cloud** | Shared by several organizations with common mission/policy | Shared CapEx/OpEx | Joint governance (e.g., government/healthcare consortiums) | Medium |

---

## 5. Virtualization & Hypervisors (VMM)

**Virtualization** inserts a software/firmware layer called a **Virtual Machine Monitor (VMM)** or **Hypervisor** between physical hardware and guest software, presenting each **Virtual Machine (VM)** with the illusion of dedicated CPU, memory, disk, and network hardware.

### Core Benefits of Virtualization
1. **Server Consolidation:** Pack 5–20 under-utilized OS instances (each at 5–15% CPU) onto one physical server → huge power, cooling, and floor-space savings.
2. **Fault & Security Isolation:** A kernel panic, crash, or compromise inside VM-A does not crash or leak into VM-B.
3. **Encapsulation:** A VM's complete state (virtual disk, RAM, CPU registers, device state) is stored as files → instant cloning, snapshotting, checkpointing, and live migration.
4. **Hardware Independence:** Legacy OSes (e.g., Windows Server 2008, old Linux kernels) run unmodified on modern servers without driver rewrites.
5. **Dynamic Load Balancing & Maintenance:** Zero-downtime patching of physical hosts by live-migrating VMs off the machine first.

### Bare-Metal (Type-1) vs. Hosted (Type-2) Hypervisors

```text
     Type-1 (Bare-Metal)                     Type-2 (Hosted)
+--------+       +--------+            +--------+       +--------+
| App(s) |       | App(s) |            | App(s) |       | App(s) |
|Guest OS|       |Guest OS|            |Guest OS|       |Guest OS|
+--------+       +--------+            +--------+       +--------+
|    Hypervisor (VMM)     |            |    Hypervisor (VMM)     |
+-------------------------+            +-------------------------+
|    Physical Hardware    |            |         Host OS         |
+-------------------------+            +-------------------------+
                                       |    Physical Hardware    |
Examples: Xen, VMware ESXi,            +-------------------------+
MS Hyper-V, KVM*                       Examples: VirtualBox,
(*KVM turns Linux kernel               VMware Workstation, QEMU
 into a Type-1 hypervisor)
```

| Criterion | Bare-Metal (Type-1) | Hosted (Type-2) |
| :--- | :--- | :--- |
| **Execution layer** | Directly on physical hardware | Runs as an application atop a conventional Host OS |
| **Overhead / Latency** | Very low (direct CPU/memory scheduling) | Higher (I/O and interrupts traverse Host OS + VMM) |
| **Performance** | Near-native; standard for production DCs | Lower; ideal for laptops, dev, testing, education |
| **Hardware driver support** | Must include/maintain own device drivers | Reuses mature Host OS drivers automatically |
| **Examples** | Xen, VMware ESXi, Microsoft Hyper-V, KVM | Oracle VirtualBox, VMware Workstation, Parallels |

---

## 6. Processor (CPU) Virtualization, Popek & Goldberg, Full vs. Para

### x86 Protection Rings & Ring Deprivileging
Classic x86 CPUs define 4 hardware privilege rings: **Ring 0** (highest privilege — OS kernel), **Ring 1 & 2** (device drivers / OS services), and **Ring 3** (lowest privilege — user applications).
- Normally: OS runs in **Ring 0**, apps in **Ring 3**.
- When virtualized (software-only): The **hypervisor takes Ring 0**. The **guest OS** must be **deprivileged to Ring 1** (the **0/1/3 model**), or in 64-bit x86 / Xen PV, Ring 3 (the **0/3/3 model**).

### Popek & Goldberg Virtualizability Theorem (1974)
Every machine instruction falls into one of these classes:
- **Privileged instructions:** Trap if executed outside Ring 0 (in user/deprivileged mode).
- **Sensitive instructions:** Either read/modify **hardware configuration/state** (*control-sensitive*) or behave differently depending on the current privilege level (*behavior-sensitive*).
- **Innocuous instructions:** Neither privileged nor sensitive.

> **Theorem:** A processor architecture is **classically virtualizable** (via pure trap-and-emulate) **if and only if**:
> $$\text{Sensitive Instructions} \subseteq \text{Privileged Instructions}$$

### Why Classic x86 Was NOT Classically Virtualizable
Classic x86 had **17 sensitive, unprivileged instructions** that violated Popek & Goldberg! Instead of trapping when executed by a deprivileged Guest OS in Ring 1, they either **failed silently** or **leaked real hardware privilege state**:
- **`POPF` (Pop Flags):** In Ring 1, silently *ignores* attempts to change the Interrupt Enable (`IF`) flag instead of trapping!
- **`SGDT`, `SIDT`, `SLDT`, `SMSW`:** Read sensitive global descriptor / interrupt / machine status registers without trapping.
- **`PUSH CS` / `LAR` / `LSL`:** Reveal the guest's real privilege level (`CPL=1` instead of expected `CPL=0`).

### Three Ways to Virtualize x86 CPUs
| Technique | Guest OS Modified? | How Sensitive Instructions Are Handled | Performance | Examples |
| :--- | :---: | :--- | :--- | :--- |
| **1. Full Virtualization (Software BT)** | **No** | **Direct Execution (DE)** for safe user code + **Binary Translation (BT)** rewrites non-trapping kernel blocks dynamically and caches them | Good (small translation overhead on kernel code) | Classic VMware ESXi, QEMU TCG |
| **2. Paravirtualization (PV)** | **Yes** (kernel patched) | Guest OS replaces sensitive instructions with explicit **hypercalls** (direct trap into VMM, analogous to syscalls) | Very high (avoids BT/trap storms) | Xen PV mode |
| **3. Hardware-Assisted Full (HVM)** | **No** | **Intel VT-x / AMD-V** adds **VMX Root** (VMM) & **VMX Non-Root** (Guest) modes + **VMCS**; sensitive ops trigger hardware **VM-Exit** cleanly | **Near-native** (standard today) | KVM, VMware ESXi, Hyper-V, Xen HVM |

> **Key VT-x / AMD-V Lifecycle:** VMM configures guest state inside **VMCS** (Virtual Machine Control Structure) → executes `VMLAUNCH`/`VMRESUME` (**VM-Entry**) → guest runs directly on CPU in non-root mode → sensitive op/interrupt triggers **VM-Exit** back to VMM → VMM emulates & resumes.

---

## 7. Memory Virtualization

Every OS expects contiguous **physical memory starting at address `0`**. With multiple VMs sharing one host's RAM, memory virtualization introduces **three address spaces**:
- **GVA (Guest Virtual Address):** Seen by apps inside the guest VM.
- **GPA (Guest Physical Address):** Believed by Guest OS to be physical RAM starting at `0`.
- **HPA / MA (Host Physical / Machine Address):** Actual hardware RAM address owned by the hypervisor.

$$\text{GVA (Guest Virtual)} \xrightarrow{\text{Guest Page Table}} \text{GPA (Guest Physical)} \xrightarrow{\text{Hypervisor Mapping}} \text{HPA (Host Physical)}$$

### A. Software Shadow Page Tables
- Hardware MMU (and `CR3` register) only understands **one** page table level.
- The hypervisor maintains a composed **Shadow Page Table** mapping `GVA -> HPA` directly and loads it into hardware `CR3`.
- To keep shadow tables consistent, the hypervisor marks **guest page tables read-only**. Whenever the guest OS updates its own page table, a **hidden page fault (VM-Exit)** traps to the VMM, which mirrors the update into the shadow table.
- **Trade-off:** Fast on TLB hits, but **high VM-exit overhead** on process creation, context switches, and heavy page-table churn.

### B. Hardware-Assisted Nested Paging (Intel EPT / AMD RVI)
- CPU MMU natively walks **both** the guest page table (`GVA -> GPA`) **and** the hypervisor's **Extended Page Table / Nested Page Table** (`GPA -> HPA`) directly in hardware — **no shadow page tables, no page-table write-protect traps!**
- **Trade-off:** Eliminates VM-exits, *but* a **TLB miss** now requires a **2D page walk**: for 4-level guest and 4-level host paging, worst-case memory accesses rise from $4$ to $(4+1)\times(4+1) - 1 = \mathbf{24}$ memory lookups! (Mitigated by huge pages and VPID tagging.)

### C. Memory Reclamation Techniques
- **Memory Ballooning:** Hypervisor inflates a special *balloon driver* inside a guest VM, causing the guest OS to allocate and pin idle pages (using its *own* page-replacement policy — avoids **double paging**!) and hand their HPAs back to the hypervisor for other VMs.
- **Content-Based Page Sharing (TPS / KSM):** Hypervisor hashes guest pages and merges **identical read-only pages** (e.g., identical OS kernel/library pages across 10 Ubuntu VMs) using **copy-on-write (CoW)**.
- **Host-Level Swapping (Last Resort):** VMM swaps arbitrary guest pages to disk if the balloon driver cannot reclaim fast enough (worst performance; risks double paging).

---

## 8. Device (I/O) Virtualization

| Approach | How It Works | Compatibility | Performance | Live Migration |
| :--- | :--- | :---: | :---: | :---: |
| **Full Device Emulation** | VMM traps every register read/write & emulates a legacy device (e.g., Intel `e1000`, IDE) | Highest (any OS) | Lowest (many VM-exits) | Easy |
| **Paravirtualized I/O (Split-Driver)** | Guest runs a **frontend driver**, Host/Dom0 runs a **backend driver**; communicate via **shared-memory ring buffers** + **event channels** (e.g., `virtio`, Xen PV) | Needs guest PV driver | High | Easy |
| **Direct Pass-Through** | Dedicates an entire physical PCIe device directly to one VM using **IOMMU** (`Intel VT-d` / `AMD-Vi`) for safe DMA & interrupt remapping | Standard vendor driver | **Near-native** | **Very hard / breaks** (tied to physical HW) |
| **SR-IOV** *(Week 2)* | One physical NIC exposes multiple hardware **Virtual Functions (VFs)** shared safely across VMs | Needs VF driver | **Near-native** | Hard / limited |

*(In Xen, **Dom0** is the privileged management VM that owns real device drivers and hosts backend drivers; **DomU** are unprivileged guest VMs.)*

---

## 9. Enterprise Data Centers, Workloads & Sandpiper Architecture

Enterprise data centers host heterogeneous multi-tier applications (Web → App → DB) with **diurnal and bursty workloads**. A **hotspot** occurs when a physical machine (PM) saturates CPU, memory, or network capacity — degrading SLA latency/throughput for co-located VMs.

### Sandpiper Architecture (Wood et al., NSDI 2007)
Sandpiper is an automated **hotspot detection, profiling, and live VM migration** framework designed for Xen data centers.

```text
+----------------------------------------------------------------------+
|                      Control Plane (Centralized)                     |
|  +------------------+   +---------------------+   +---------------+  |
|  | Hotspot Detector |-->|  Profiler / Model   |-->|   Migration   |  |
|  | (k of m window)  |   | (AR prediction +    |   |    Manager    |  |
|  |                  |   |  Volume & VSR sort) |   | (move / swap) |  |
|  +------------------+   +---------------------+   +---------------+  |
+-----------^----------------------------------------------|-----------+
            | Periodic stats / logs                        | Live migrate
+-----------+--------------------+   +---------------------v-----------+
| Physical Host PM-1             |   | Physical Host PM-2              |
|  [Nucleus] in Dom0 (monitor)   |   |  [Nucleus] in Dom0 (monitor)    |
|  [VM1] [VM2] [VM3]             |   |  [VM4] [VM5]                    |
+--------------------------------+   +---------------------------------+
```

- **Nucleus:** Runs on every physical server inside **Dom0**; collects resource metrics periodically and reports them to the centralized Control Plane.
- **Hotspot Detector:** Uses a **sustained threshold window ($k$ out of $m$ intervals)** plus an **autoregressive (AR) time-series predictor** so brief transient spikes do *not* trigger needless VM migrations!
- **Profiler:** Estimates each VM's true resource demand (CPU, net, memory) and ranks PMs/VMs using Volume and VSR.
- **Migration Manager:** Chooses the destination PM, initiates Xen live VM migration, or performs a **multi-VM swap** if no single target fits.

### Black-Box vs. Gray-Box Monitoring in Sandpiper
| Dimension | Black-Box Approach | Gray-Box Approach |
| :--- | :--- | :--- |
| **OS visibility** | **Completely OS-agnostic**; observes *only* external hypervisor metrics (CPU %, disk I/O, network I/O) | Runs a lightweight **OS-level daemon** inside each VM to inspect guest memory, swap activity, and app logs |
| **Memory accuracy** | **Blind** to OS page cache vs. active working set (only sees total allocated RAM) | Knows **true active memory demand**, page-fault/swap rate, and memory pressure |
| **Application awareness** | Cannot see HTTP errors or response latency | Monitors **request drops, queue length, and response latency** directly |
| **Reactivity** | **Reactive only** (detects hotspot *after* saturation starts) | **Proactive** (detects impending memory thrashing or latency spikes *before* SLA breach) |
| **Deployment ease** | Zero changes inside guest VMs | Requires installing an agent inside each guest OS |

### Sandpiper Volume & VSR Formulas
Sandpiper combines CPU, network, and memory utilization into a single scalar **Volume ($V$)**:

$$V = \frac{1}{1 - \text{cpu}} \times \frac{1}{1 - \text{net}} \times \frac{1}{1 - \text{mem}}$$

where $\text{cpu}, \text{net}, \text{mem} \in [0, 1)$ are **normalized fractional utilizations** (never raw percentages!).

- **Why multiplication instead of addition?** Adding `0.95 + 0.0 + 0.0 = 0.95` looks identical to `0.32 + 0.32 + 0.31 = 0.95` even though the first server is completely CPU-starved! Multiplying $\frac{1}{1-u}$ makes Volume explode toward $\infty$ whenever *any single resource* approaches 100%.

To choose **which VM to move** off an overloaded PM (maximizing relief per unit of migration cost), Sandpiper computes the **Volume-to-Size Ratio (VSR)**:

$$\text{VSR}(VM) = \frac{\text{Volume}(VM)}{\text{Size}(VM)}$$

where $\text{Size}(VM)$ is the VM's **memory footprint** (since live migration time is dominated by transferring RAM pages over the network).

### Sandpiper Hotspot Mitigation Algorithm
1. Sort all overloaded PMs in **decreasing order of Volume ($V$)**.
2. Pick the hottest PM; sort its VMs in **decreasing order of VSR**.
3. Sort non-overloaded candidate destination PMs in **increasing order of Volume ($V$)** (least loaded first).
4. Place the highest-VSR VM onto the **lowest-$V$ destination PM** that has enough headroom for all three resources without creating a *new* hotspot.
5. **Fallback — Multi-VM Swap:** If no single destination can absorb the VM directly, try swapping the high-VSR VM on the hotspot PM with one or more **low-VSR VMs** from another PM (as long as both PMs drop below hotspot threshold).
6. **Note on Replicated Apps:** Sandpiper also supports **gray-box replication/load-redirection** when a single VM's demand exceeds an entire host.

---

## 10. Worked Numerical Examples

### Numerical 1: Sandpiper Volume — Single Bottleneck vs. Balanced Host
Compare **PM-A** (`cpu=75%, net=50%, mem=60%`) and **PM-B** (`cpu=60%, net=60%, mem=60%`).
- PM-A: $\text{cpu}=0.75, \text{net}=0.50, \text{mem}=0.60$:
  $$V_A = \frac{1}{1-0.75} \times \frac{1}{1-0.50} \times \frac{1}{1-0.60} = 4 \times 2 \times 2.5 = \mathbf{20.0}$$
- PM-B: $\text{cpu}=0.60, \text{net}=0.60, \text{mem}=0.60$:
  $$V_B = \frac{1}{0.40} \times \frac{1}{0.40} \times \frac{1}{0.40} = 2.5^3 = \mathbf{15.625}$$
- **Result:** PM-A is hotter (**20.0 > 15.625**) even though its *average* utilization (61.7%) is barely above PM-B's (60.0%).

### Numerical 2: VM Migration Selection via VSR
On overloaded PM-A, choose which VM migrates first:
- **VM1:** `cpu=0.50, net=0.20, mem=0.50`, RAM Size = **2 GB**
- **VM2:** `cpu=0.60, net=0.50, mem=0.20`, RAM Size = **1 GB**
- **VM3:** `cpu=0.20, net=0.20, mem=0.20`, RAM Size = **0.5 GB**

**Solution:**
- $V(\text{VM1}) = 2 \times 1.25 \times 2 = 5.0 \implies \text{VSR}(\text{VM1}) = \frac{5.0}{2} = \mathbf{2.50\text{ GB}^{-1}}$
- $V(\text{VM2}) = 2.5 \times 2 \times 1.25 = 6.25 \implies \text{VSR}(\text{VM2}) = \frac{6.25}{1} = \mathbf{6.25\text{ GB}^{-1}}$
- $V(\text{VM3}) = 1.25^3 = 1.953 \implies \text{VSR}(\text{VM3}) = \frac{1.953}{0.5} = \mathbf{3.91\text{ GB}^{-1}}$
- **Order of migration:** **VM2 → VM3 → VM1** (strictly decreasing VSR!).

### Numerical 3: Live Migration Stop-and-Copy Downtime
A VM has **4 GB RAM** migrated over a **1 Gbps** link (assume 1 Gbps = 125 MB/s). After iterative pre-copy finishes, **25 MB** of final dirty pages remain in the writable working set (WWS). Approximate the **Stop-and-Copy downtime**:
$$\text{Downtime} = \frac{25\text{ MB}}{125\text{ MB/s}} = \mathbf{0.2\text{ s} = 200\text{ ms}}$$
*(Meanwhile, total migration time is much larger — e.g., ~35–50 seconds — because earlier rounds copy the full 4 GB plus multiple dirty-page rounds!)*

---

## 11. Live VM Migration (Pre-Copy, Post-Copy & Hybrid)

**Live VM Migration** moves a running VM across physical servers on the same LAN with **millisecond downtime** and without dropping active TCP connections (VM keeps its IP and MAC).

### Six Classic Pre-Copy Stages (Clark et al., Xen, NSDI 2005)
```text
Source PM                                           Destination PM
  [0. Pre-Migration]  -- Select target w/ capacity -->  (ready)
  [1. Reservation]    -- Reserve VM container      -->  [Container ACK]
  [2. Iterative Pre-Copy]
      Round 1: Send ALL RAM pages ------------------->  (VM keeps running)
      Round 2..k: Send ONLY dirty pages ------------->  (dirty-page bitmap)
  [3. Stop-and-Copy]  ** Suspend VM! **
      Send final dirty pages + CPU registers -------->  [DOWNTIME WINDOW]
  [4. Commitment]     <--- ACK valid full copy -------  (copy complete)
      Discard source VM
  [5. Activation]                                       Resume VM + send
                                                        Gratuitous ARP!
```

**Pre-Copy Termination Conditions** (when Round $k$ stops and enters Stop-and-Copy):
1. Remaining dirty memory falls below a small threshold (e.g., 50 pages / few MB).
2. Maximum number of pre-copy rounds is reached (e.g., 29 rounds in Xen).
3. Dirty page generation rate exceeds network link bandwidth (no progress possible).
- **Important Term — Writable Working Set (WWS):** The subset of memory pages being dirtied *faster* than they can be sent over the network; these are always held until the final **Stop-and-Copy** round.

### Comparison: Cold vs. Pre-Copy vs. Post-Copy vs. Hybrid Migration
| Type | When VM Suspends | Memory Transfer Pattern | Downtime | Total Time | Key Risk / Limitation |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Cold Migration** | Before copying anything | Copy entire RAM/state once while powered off | **Highest** (seconds–min) | Shortest | Long service outage |
| **Pre-Copy Live** | Only in final Stop-and-Copy | Iterative rounds; dirty pages may be sent **multiple times** | **Very low** (ms) | Longer (re-sends) | High write-rate workloads stall |
| **Post-Copy Live** | Immediately at start (moves CPU state first) | Pages pulled on demand / active push; each page sent **at most once** | **Very low** (ms) | Bounded (optimal) | **Residual dependency**: if source crashes mid-copy, VM crashes! |
| **Hybrid Live** | Brief 1-round pre-copy → stop → post-copy | 1 pre-copy pass + post-copy for remaining pages | Very low (ms) | Low | Combines benefits; slightly more complex |

- **Network Continuity:** At the final **Activation** stage, the destination emits a **gratuitous ARP** reply mapping the VM's unchanged IP/MAC to the destination's physical switch port. *(This classic mechanism assumes source and destination share the same **Layer 2 subnet/LAN** — cross-subnet migration requires tunneling/SDN overlays covered in Week 2!)*

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Sensitivity vs. Privilege:** Popek & Goldberg requires **Sensitive ⊆ Privileged**, *NOT* Privileged ⊆ Sensitive.
> 2. **Full vs. Para:** *Paravirtualization* modifies the guest OS kernel to use **hypercalls**. *Full virtualization* runs an unmodified guest OS via **binary translation** or hardware assist (**VT-x / AMD-V**).
> 3. **EPT / Nested Paging Trade-off:** Eliminates shadow-table VM-exits, **but** makes TLB misses more expensive (2D page-table walk: up to 24 accesses for 4-level/4-level).
> 4. **Memory Ballooning vs. Host Swapping:** Ballooning uses the **guest OS's own page replacement** to reclaim idle pages cleanly (avoids **double paging**).
> 5. **Sandpiper Volume Units:** Always plug in **fractions in `[0, 1)`**, never raw percentages like `75`!
> 6. **VSR Denominator:** Always divide Volume by **RAM size**, NOT CPU cores or disk size.
> 7. **Black-Box vs. Gray-Box:** *Black-box* is OS-agnostic & reactive (cannot see swap or HTTP drops). *Gray-box* reads OS/app metrics inside the VM (proactive).
> 8. **Pre-Copy vs. Post-Copy:** Pre-copy may send a hot dirty page **multiple times**; post-copy sends each page **at most once** (but creates a **residual dependency** on the source host).
> 9. **Gratuitous ARP:** Sent in the final **Activation** stage of live migration to update L2 switch port tables (classic same-subnet migration).

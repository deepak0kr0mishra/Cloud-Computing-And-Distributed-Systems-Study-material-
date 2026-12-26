# Week 1: Introduction to Clouds, Virtualization & VM Migration

**Course:** NPTEL 106104182 — Cloud Computing and Distributed Systems (IIT Patna, Prof. Rajiv Misra)  
**Syllabus Focus:** Cloud fundamentals, Service/Deployment models, Hypervisors & Virtualization types, Enterprise Data Centers, Sandpiper Architecture, Black-box vs Gray-box monitoring, Live VM Migration, Hotspot Mitigation.

---

## 1. Why Cloud Computing? What Is a Cloud?

**Definition (NIST-aligned):** Cloud computing is a model for enabling ubiquitous, convenient, on-demand network access to a shared pool of configurable computing resources (networks, servers, storage, applications, services) that can be rapidly provisioned and released with minimal management effort or service provider interaction.

### Why Cloud Emerged (Key Drivers)
1. **Economies of Scale:** Massive data centers lower per-unit cost of power, cooling, real estate, and hardware procurement.
2. **Elasticity & On-Demand Self-Service:** Avoid over-provisioning for peak load (CapEx) vs under-provisioning (SLA violations). Pay-as-you-go (OpEx).
3. **Shift from On-Premise Clusters to Utility Computing:** Computing delivered like electricity, water, or telephony.
4. **Hardware Failure as the Norm:** At warehouse scale (tens of thousands of commodity servers), daily hardware failures are expected and handled in software.

### Five Essential Characteristics
| Characteristic | Meaning |
| :--- | :--- |
| On-demand self-service | User provisions compute/storage automatically without human provider interaction. |
| Broad network access | Accessible over standard network protocols from heterogeneous clients (laptops, phones). |
| Resource pooling | Multi-tenant provider pools physical/virtual resources dynamically across consumers. |
| Rapid elasticity | Capabilities can scale outward/inward rapidly (often appearing infinite to the consumer). |
| Measured service | Metering enables pay-per-use optimization, billing, and transparent resource tracking. |

### Cloud Computing vs. Traditional Distributed Computing
| Dimension | Distributed Computing | Cloud Computing |
| :--- | :--- | :--- |
| Primary goal | Share resources / solve large problems cooperatively across networked nodes | Deliver elastic, metered, virtualized IT resources as a utility service |
| Ownership | Often single organization (university grid, HPC cluster) | Provider owns infrastructure; tenants rent on demand |
| Scalability | Typically fixed cluster size (manual expansion) | Elastic auto-scaling on demand |
| Multi-tenancy & Isolation | Usually single-tenant or cooperative batch jobs | Strong isolation (VMs/containers) across mutually untrusted tenants |
| Billing | Free / internal allocation | Pay-as-you-go metered billing |
| Relationship | Foundational paradigm (algorithms, consensus, storage) | Commercial/architectural realization built *on top of* distributed systems |

---

## 2. Utility Computing, Massive Scale & Data-Intensive Computing

- **Utility Computing:** Packaging computing resources (CPU, RAM, disk, bandwidth) as a metered service billed per unit consumed (e.g., per vCPU-hour, per GB-month). Reduces upfront **CapEx** (Capital Expenditure) into predictable **OpEx** (Operational Expenditure).
- **Massive Scale:** Cloud data centers operate **hundreds of thousands of commodity servers** across global availability zones. Traditional reliability through expensive fault-tolerant hardware (scale-up) is replaced by cheap commodity nodes + software fault tolerance (scale-out).
- **Data-Intensive Computing:** Workloads dominated by **I/O and data movement** rather than pure CPU FLOPs (e.g., web indexing, log analytics, clickstream aggregation). Key principle: **Move computation to the data**, not massive data to the computation (basis of MapReduce and Hadoop/Spark).

---

## 3. Service Models: HaaS / IaaS / PaaS / SaaS

```text
+-------------------+-------------------+-------------------+-------------------+
|   On-Premises     |       IaaS        |       PaaS        |       SaaS        |
+-------------------+-------------------+-------------------+-------------------+
| Applications      | Applications      | Applications      | [Applications]    |  <- Provider
| Data              | Data              | Data              | [Data]            |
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

| Model | Full Name | What Provider Exposes | Examples | Typical User |
| :--- | :--- | :--- | :--- | :--- |
| **HaaS** | Hardware as a Service | Bare-metal / raw physical hardware (often treated as the bottom layer beneath IaaS) | Bare-metal servers, rackspace colocation | System engineers / enterprises |
| **IaaS** | Infrastructure as a Service | Virtual machines, raw storage, virtual networks, load balancers | AWS EC2/S3, GCP Compute Engine, Azure VMs, OpenStack | Sysadmins / DevOps |
| **PaaS** | Platform as a Service | Managed runtime, OS, middleware, database, auto-scaling framework | Google App Engine, Heroku, AWS Elastic Beanstalk | Application developers |
| **SaaS** | Software as a Service | Complete ready-to-use software over browser/API | Gmail, Salesforce, Office 365, Google Docs | End users |

---

## 4. Deployment Models: Private vs. Public Clouds

| Feature | Public Cloud | Private Cloud |
| :--- | :--- | :--- |
| Ownership | Third-party cloud service provider (AWS, Azure, GCP) | Single organization (on-prem or dedicated hosted) |
| Tenancy | Multi-tenant (shared physical hardware) | Single-tenant (dedicated infrastructure) |
| Cost model | Pay-as-you-go (zero upfront CapEx) | High upfront CapEx + maintenance OpEx |
| Control & Security | Lower low-level control; compliance relies on provider SLAs | Maximum control, strict regulatory compliance |
| Elasticity | Very high (vast pool) | Limited by owned hardware capacity |

*(Hybrid cloud combines private and public clouds with portable data/apps; Community cloud is shared by organizations with common concerns.)*

---

## 5. Virtualization & Hypervisors

**Virtualization** decouples software (OS + applications) from physical hardware by presenting an abstract, isolated execution environment called a **Virtual Machine (VM)** via a **Virtual Machine Monitor (VMM)** / **Hypervisor**.

### Benefits of Virtualization
- **Server Consolidation:** Run many under-utilized VMs on fewer physical machines → saves power, cooling, floor space.
- **Isolation:** Faults, crashes, and security breaches in one VM do not affect co-located VMs.
- **Encapsulation:** Entire VM state (OS, memory, disk, devices) is captured in files → easy cloning, snapshotting, and migration.
- **Hardware Independence:** Legacy OSes run unmodified on modern hardware.
- **Load Balancing & Fault Tolerance:** Live migration moves running VMs off overloaded or failing hosts.

### Bare-Metal (Type-1) vs. Hosted (Type-2) Hypervisors

```text
   Type-1 (Bare-Metal)                 Type-2 (Hosted)
+--------+   +--------+            +--------+   +--------+
| App(s) |   | App(s) |            | App(s) |   | App(s) |
|Guest OS|   |Guest OS|            |Guest OS|   |Guest OS|
+--------+   +--------+            +--------+   +--------+
| Hypervisor (VMM)    |            | Hypervisor (VMM)    |
+---------------------+            +---------------------+
|  Physical Hardware  |            |       Host OS       |
+---------------------+            +---------------------+
                                   |  Physical Hardware  |
Examples: Xen, VMware ESXi,        +---------------------+
Hyper-V, KVM*                      Examples: VirtualBox,
(*KVM turns Linux kernel           VMware Workstation, QEMU
 into a Type-1 hypervisor)
```

| Criterion | Bare-Metal (Type-1) | Hosted (Type-2) |
| :--- | :--- | :--- |
| Runs on | Directly on physical hardware | On top of a conventional Host OS |
| Overhead | Low (direct hardware scheduling) | Higher (passes through Host OS) |
| Performance | Near-native; suited for production DCs | Lower; suited for dev/test/desktop |
| Management | Harder hardware driver support | Reuses Host OS device drivers |
| Examples | Xen, VMware ESXi, MS Hyper-V | Oracle VirtualBox, VMware Workstation |

---

## 6. Types of Virtualization

### A. Processor (CPU) Virtualization
x86 CPUs have 4 protection rings (**Ring 0** = most privileged kernel, **Ring 3** = least privileged user apps). A guest OS expects to run in Ring 0. When virtualized, the hypervisor occupies Ring 0 and the guest OS must be deprivileged (e.g., Ring 1).
- **Popek & Goldberg (1974) Theorem:** A processor architecture is classically virtualizable iff **all sensitive instructions are a subset of privileged instructions** ($\text{Sensitive} \subseteq \text{Privileged}$).
- Classic x86 violated this because **17 sensitive unprivileged instructions** (e.g., `POPF`, `SGDT`, `SIDT`, `LIDT`, `SMSW`) failed silently or exposed real hardware state instead of trapping!

### B. Full Virtualization vs. Paravirtualization
| Aspect | Full Virtualization | Paravirtualization |
| :--- | :--- | :--- |
| Guest OS modification | **None** (runs unmodified OS binaries) | **Required** (guest OS kernel patched to invoke hypercalls) |
| Technique | **Binary Translation** (rewrites sensitive non-trapping instructions at runtime) + direct execution | **Hypercalls** (direct trap interface from Guest OS to Hypervisor, analogous to syscalls) |
| Hardware-assisted | Intel VT-x / AMD-V introduces root/non-root mode (VMX) so sensitive instructions trap natively | Not strictly required |
| Performance | Good with VT-x/AMD-V; slight overhead with pure binary translation | Very high (avoids costly trap-and-emulate / binary translation) |
| Portability | Excellent (supports proprietary OSes like Windows) | Lower (cannot easily modify closed-source OSes) |
| Examples | VMware ESXi, QEMU/KVM | Xen (PV mode) |

### C. Memory Virtualization
Guest OS assumes it owns contiguous **Guest Physical Addresses (GPA)** starting at 0, while the hypervisor controls **Host Physical / Machine Addresses (HPA / MA)**:
$$\text{GVA (Guest Virtual)} \xrightarrow{\text{Guest Page Table}} \text{GPA (Guest Physical)} \xrightarrow{\text{Hypervisor Mapping}} \text{HPA (Host Physical)}$$

Two key mechanisms:
1. **Shadow Page Tables (Software):** Hypervisor maintains a direct $\text{GVA} \to \text{HPA}$ mapping loaded into hardware CR3. Guest page table updates trap to the hypervisor to keep shadow tables synchronized (high VM-exit overhead).
2. **Hardware-Assisted Nested Paging (Intel EPT / AMD RVI):** CPU MMU walks *both* guest page table and hypervisor Extended Page Table directly in hardware, dramatically reducing VM-exits.
- **Memory Ballooning:** Hypervisor inflates a balloon driver inside the guest OS to reclaim unused guest pages safely for other VMs.

### D. Device (I/O) Virtualization
| Approach | Mechanism | Trade-off |
| :--- | :--- | :--- |
| **Emulation** | VMM traps every register read/write and emulates a legacy device (e.g., Intel e1000) | Maximum compatibility, lowest performance |
| **Paravirtualized I/O (Split-Driver)** | Frontend driver in Guest OS + Backend driver in Host/Dom0 communicate via shared-memory ring buffers (e.g., `virtio`, Xen PV) | High performance, requires guest driver |
| **Direct Assignment / Pass-through** | Dedicated PCIe device assigned directly to one VM using **IOMMU** (Intel VT-d / AMD-Vi) | Near-native speed, **breaks/complicates live migration** & limits sharing |
| **SR-IOV** (covered in Week 2) | One physical NIC exposes multiple hardware Virtual Functions (VFs) | Near-native speed + sharing across VMs |

---

## 7. Enterprise Data Centers, Workloads & Sandpiper Architecture

Enterprise data centers host heterogeneous multi-tier web applications with **dynamic, bursty workloads**. Static provisioning either wastes capacity or triggers **hotspots** (physical host resource saturation on CPU, memory, or network).

### Sandpiper Architecture (Wood et al., NSDI 2007)
Sandpiper is an automated **hotspot detection, profiling, and live VM migration** system built for Xen data centers.

```text
+-------------------------------------------------------------------+
|                   Control Plane (Centralized)                     |
|  +------------------+   +--------------------+   +-------------+  |
|  | Hotspot Detector |-->|   Profiler / Model |-->|  Migration  |  |
|  | (Thresholds, m,k)|   | (Resource Demands) |   |   Manager   |  |
|  +------------------+   +--------------------+   +-------------+  |
+----------^----------------------------------------------|---------+
           | Stats / Logs                                 | Migrate
+----------+------------------+   +-----------------------v---------+
| Physical Server PM-1        |   | Physical Server PM-2            |
|  [Nucleus] -> Dom0 monitor  |   |  [Nucleus] -> Dom0 monitor      |
|  [VM1] [VM2] [VM3]          |   |  [VM4] [VM5]                    |
+-----------------------------+   +---------------------------------+
```

### Black-Box vs. Gray-Box Monitoring in Sandpiper
| Feature | Black-Box Approach | Gray-Box Approach |
| :--- | :--- | :--- |
| Visibility | **OS-agnostic**; observes *only* external hypervisor metrics (CPU %, disk I/O, network I/O) | Uses lightweight **OS-level daemon** inside VM to read memory usage, page swaps, and app logs |
| Memory visibility | Blind to OS page cache vs active working set (only sees allocated RAM) | Knows true active memory demand, swap activity, and request drop/latency rates |
| Proactive detection | Reactive only (detects hotspot *after* saturation) | Proactive (can detect memory pressure and HTTP latency spikes *before* saturation) |
| Deployment ease | Very easy (works with any closed-source guest OS) | Requires cooperation/agent inside each guest VM |

### Sandpiper Volume & VSR Formulas
Sandpiper defines the combined load **Volume ($V$)** of a physical server (PM) or virtual machine (VM) across CPU, Network, and Memory:

$$V = \frac{1}{1 - \text{cpu}} \times \frac{1}{1 - \text{net}} \times \frac{1}{1 - \text{mem}}$$

where $\text{cpu}, \text{net}, \text{mem} \in [0, 1)$ are **normalized fractional utilizations** (not percentages).

> **Intuition:** As *any* single resource approaches 100% ($u \to 1$), $\frac{1}{1 - u} \to \infty$. Thus, a host saturated on just one bottleneck dimension gets a massive volume.

To decide *which* VM to migrate off a hotspot (to minimize migration cost while maximizing load relief), Sandpiper ranks VMs on the overloaded PM in **decreasing order of Volume-to-Size Ratio (VSR)**:

$$\text{VSR} = \frac{\text{Volume}(VM)}{\text{Size}(VM)}$$

where $\text{Size}(VM)$ is the VM's **memory footprint** (because migration cost is dominated by transferring RAM pages).

---

## 8. Worked Numerical Examples

### Example 1: Sandpiper Volume Calculation
A physical server PM-A has CPU utilization = **75%**, Network utilization = **50%**, Memory utilization = **60%**.  
A second server PM-B has CPU = **60%**, Network = **60%**, Memory = **60%**.  
Which server has the higher Sandpiper Volume?

**Solution:**
- Convert percentages to fractions:
  - PM-A: $\text{cpu}=0.75,\ \text{net}=0.50,\ \text{mem}=0.60$
  $$V_A = \frac{1}{1-0.75} \times \frac{1}{1-0.50} \times \frac{1}{1-0.60} = 4 \times 2 \times 2.5 = \mathbf{20.0}$$
  - PM-B: $\text{cpu}=0.60,\ \text{net}=0.60,\ \text{mem}=0.60$
  $$V_B = \frac{1}{0.40} \times \frac{1}{0.40} \times \frac{1}{0.40} = 2.5^3 = \mathbf{15.625}$$
- **Conclusion:** PM-A has the higher Volume (**20.0 > 15.625**) because a single heavily loaded resource (75% CPU) penalizes volume nonlinearly.

### Example 2: Choosing a VM to Migrate Using VSR
On overloaded PM-A, two candidate VMs exist:
- **VM1:** `cpu=0.50, net=0.20, mem=0.50`, RAM Size = **2 GB**
- **VM2:** `cpu=0.60, net=0.50, mem=0.20`, RAM Size = **1 GB**

**Solution:**
- $V(\text{VM1}) = \frac{1}{0.5} \times \frac{1}{0.8} \times \frac{1}{0.5} = 2 \times 1.25 \times 2 = 5.0$  
  $$\text{VSR}(\text{VM1}) = \frac{5.0}{2} = \mathbf{2.50\text{ GB}^{-1}}$$
- $V(\text{VM2}) = \frac{1}{0.4} \times \frac{1}{0.5} \times \frac{1}{0.8} = 2.5 \times 2 \times 1.25 = 6.25$  
  $$\text{VSR}(\text{VM2}) = \frac{6.25}{1} = \mathbf{6.25\text{ GB}^{-1}}$$
- **Decision:** Migrate **VM2** first — it removes more load per GB of RAM transferred.

---

## 9. Live VM Migration & Hotspot Mitigation

**Live VM Migration** moves a running VM from a source host to a destination host with **negligible downtime** and without breaking open TCP connections (uses unsolicited **ARP** reply on the destination host to update switch tables).

### Pre-Copy Live Migration (6 Classic Stages — Clark et al., Xen)
1. **Stage 0 — Pre-Migration:** Select target PM with sufficient spare capacity; reserve resources.
2. **Stage 1 — Reservation:** Confirm target container/VM shell is initialized on destination PM.
3. **Stage 2 — Iterative Pre-Copy:**
   - **Round 1:** Copy *all* VM memory pages from source to destination while VM keeps running.
   - **Rounds $2 \dots k$:** Copy only pages **dirtied** during the previous round (tracked via hypervisor dirty-page bitmap).
4. **Stage 3 — Stop-and-Copy:** Suspend source VM when dirty working set is small enough (or max iterations / write-rate threshold reached). Copy remaining dirty pages + CPU register state. *(This is the only downtime window!)*
5. **Stage 4 — Commitment:** Destination acknowledges full valid copy; source discards original VM.
6. **Stage 5 — Activation:** Destination resumes VM, sends **gratuitous ARP** to bind VM's IP/MAC to the new switch port.

| Migration Type | When VM Stops | Downtime | Total Migration Time |
| :--- | :--- | :--- | :--- |
| **Cold Migration** | Before copying anything | High (full copy) | Shortest |
| **Pre-Copy Live** | Only in final Stop-and-Copy | Very low (ms) | Longer (dirty pages sent multiple times) |
| **Post-Copy Live** | Immediately at start (copies CPU state, faults pages over network) | Very low (ms) | Bounded (each page sent **at most once**) |

**Hotspot Mitigation Workflow in Sandpiper:**
1. Detect hotspot (sustained threshold breach for $k$ out of $m$ intervals to avoid transient spikes).
2. Order overloaded PMs by **decreasing Volume ($V$)**.
3. For the hottest PM, order its VMs by **decreasing VSR**.
4. Place the chosen VM on the **least-loaded (lowest $V$)** feasible PM.
5. If no single destination can fit the VM, perform a **swap** (exchange a high-VSR VM with a low-VSR VM on another PM).

---

> ### High-Yield Exam Traps (Prof. Rajiv Misra Style)
> 1. **Sensitivity vs. Privilege:** Popek & Goldberg requires **Sensitive $\subseteq$ Privileged**, *NOT* Privileged $\subseteq$ Sensitive.
> 2. **Full vs. Para:** *Paravirtualization* modifies the guest OS kernel to use **hypercalls**. *Full virtualization* runs an unmodified guest OS using **binary translation** or hardware assist (VT-x/AMD-V).
> 3. **Sandpiper Volume Units:** Always plug in **fractions** in $[0, 1)$, never raw percentages like `70` (which gives negative volume!).
> 4. **VSR Denominator:** Sandpiper divides Volume by **memory size**, NOT CPU cores or disk size.
> 5. **Black-Box vs. Gray-Box:** *Black-box* is OS-agnostic and cannot see true swap/page-cache inside the VM. *Gray-box* reads OS-level memory/swap/application logs inside the VM.
> 6. **Pre-Copy vs. Post-Copy:** In pre-copy, a rapidly dirtied page may be transferred **multiple times**; in post-copy, each page is transferred **at most once**.
> 7. **Gratuitous ARP:** Used in the final **Activation** stage of live migration so switches redirect packets for the VM's unchanged IP/MAC to the new host.

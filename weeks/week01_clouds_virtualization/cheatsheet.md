# Week 1 Cheatsheet — Clouds, Virtualization & Live VM Migration

## Core Definitions & Models
- **Cloud Computing:** On-demand, metered, elastic, multi-tenant, broad network access to pooled virtualized resources.
- **Utility Computing:** Metered pay-as-you-go IT; converts **CapEx → OpEx**.
- **Data-Intensive Computing:** I/O-bound; rule = **move compute to data**.
- **Service Models (Provider-managed scope increases left → right):**
  - **HaaS:** Raw hardware / bare metal
  - **IaaS:** Virtualization + Servers + Storage + Net (e.g., EC2, S3, OpenStack)
  - **PaaS:** Above + OS + Middleware + Runtime (e.g., App Engine, Heroku)
  - **SaaS:** Everything including App + Data (e.g., Gmail, Salesforce)
- **Public vs. Private:** Public = multi-tenant, OpEx, high elasticity. Private = single-tenant, CapEx, high control/compliance.

## Hypervisors & Virtualization
| Type | Placement | Examples |
| :--- | :--- | :--- |
| **Type-1 (Bare-Metal)** | Directly on hardware | Xen, VMware ESXi, Hyper-V, KVM |
| **Type-2 (Hosted)** | On top of Host OS | VirtualBox, VMware Workstation |

- **Popek & Goldberg Condition:** Classic trap-and-emulate works iff `Sensitive ⊆ Privileged`. Classic x86 has **17** sensitive unprivileged instructions.
- **Full Virtualization:** Unmodified Guest OS + Binary Translation (or Intel VT-x / AMD-V).
- **Paravirtualization:** Modified Guest OS kernel + **Hypercalls** (e.g., Xen PV).
- **Memory Virtualization:** `GVA → GPA → HPA` via **Shadow Page Tables** (SW) or **Intel EPT / AMD RVI** (HW nested paging). **Ballooning** reclaims idle guest RAM.
- **I/O Virtualization:** Emulation (slowest, compatible) | Split-driver PV (`virtio`, fast) | Direct pass-through (IOMMU/VT-d, near-native, hard to live migrate).

## Sandpiper Formulas (EXAM GOLD)
- **Volume** (with normalized fractions `cpu, net, mem ∈ [0, 1)`):
  $$V = \frac{1}{1 - \text{cpu}} \cdot \frac{1}{1 - \text{net}} \cdot \frac{1}{1 - \text{mem}}$$
- **Volume-to-Size Ratio (VSR):**
  $$\text{VSR} = \frac{V(VM)}{\text{Memory Size}(VM)}$$
- **Hotspot Mitigation Order:**
  1. Sort overloaded PMs by **decreasing $V$**.
  2. Sort VMs on hottest PM by **decreasing VSR**.
  3. Place VM on **lowest-$V$** PM that fits (else perform a **swap**).
- **Black-Box:** OS-agnostic, external hypervisor stats only (no swap/app latency visibility).
- **Gray-Box:** Lightweight OS/app stats inside VM (sees active memory, swap, HTTP drops).

## Live VM Migration (6 Stages, Pre-Copy)
1. **Pre-Migration** → 2. **Reservation** → 3. **Iterative Pre-Copy** (send dirty pages) → 4. **Stop-and-Copy** (*only downtime window*) → 5. **Commitment** → 6. **Activation** (**gratuitous ARP**).
- **Pre-Copy:** Page may be sent *multiple* times; low downtime; bad for very high write rates.
- **Post-Copy:** Page sent *at most once*; VM faults missing pages over network; risk of residual dependency if source fails before completion.

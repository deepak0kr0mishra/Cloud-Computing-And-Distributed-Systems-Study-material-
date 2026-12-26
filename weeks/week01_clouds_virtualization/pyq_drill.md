# Week 1 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key at the bottom.

---

**Q1.** According to the NIST model, which of the following is **NOT** one of the five essential characteristics of cloud computing?
- (A) On-demand self-service
- (B) Broad network access
- (C) Static hardware provisioning
- (D) Measured service

**Q2.** Consider the following two statements:  
- **Statement 1:** In PaaS, the cloud consumer manages the operating system, middleware, and runtime environment.  
- **Statement 2:** In IaaS, the cloud provider manages the physical servers, storage, networking, and virtualization layer.
- (A) Both Statement 1 and Statement 2 are true
- (B) Both Statement 1 and Statement 2 are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q3.** According to Popek and Goldberg's theorem (1974), a CPU architecture is classically virtualizable if and only if:
- (A) All privileged instructions are a subset of sensitive instructions
- (B) All sensitive instructions are a subset of privileged instructions
- (C) The set of sensitive and privileged instructions are disjoint
- (D) The CPU supports at least four protection rings

**Q4.** Consider the following two statements about virtualization techniques:  
- **Statement 1:** Full virtualization requires modifying the guest operating system kernel to invoke hypercalls.  
- **Statement 2:** Paravirtualization allows completely unmodified proprietary operating systems to execute via binary translation.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q5.** Which hypervisor type executes directly on physical hardware without an underlying host operating system?
- (A) Type-2 (Hosted) hypervisor
- (B) Type-1 (Bare-Metal) hypervisor
- (C) User-space emulator
- (D) Container engine

**Q6.** In memory virtualization, what is the primary advantage of hardware-assisted nested paging (Intel EPT / AMD RVI) over software shadow page tables?
- (A) It eliminates the need for guest operating system page tables
- (B) It reduces expensive VM-exits caused by synchronizing guest and shadow page tables
- (C) It prevents the need for any physical RAM on the host
- (D) It replaces the IOMMU for DMA isolation

**Q7.** *(Numerical)* A physical server has CPU utilization = `50%`, Network utilization = `60%`, and Memory utilization = `80%`. What is its **Sandpiper Volume ($V$)**?
- (A) `12.5`
- (B) `20.0`
- (C) `25.0`
- (D) `40.0`

**Q8.** *(Numerical)* Two VMs on an overloaded host are evaluated for migration:
- `VM_A`: `cpu=0.5, net=0.5, mem=0.5`, RAM size = `4 GB`
- `VM_B`: `cpu=0.5, net=0.0, mem=0.5`, RAM size = `1 GB`  
Which VM should Sandpiper migrate **first**?
- (A) `VM_A` because its Volume is higher (`8.0` vs `4.0`)
- (B) `VM_B` because its VSR is higher (`4.0` vs `2.0`)
- (C) `VM_A` because migrating a larger VM frees more RAM immediately
- (D) Either VM, because both have identical VSR

**Q9.** What is the key difference between Sandpiper's **black-box** and **gray-box** monitoring approaches?
- (A) Black-box reads application HTTP logs; gray-box ignores all OS metrics
- (B) Black-box observes only external hypervisor metrics (OS-agnostic); gray-box gathers OS/application-level stats inside the VM
- (C) Gray-box works only on Type-2 hypervisors
- (D) Black-box requires kernel patches inside every guest VM

**Q10.** During pre-copy live VM migration, which stage accounts for virtually all of the VM's **downtime**?
- (A) Pre-Migration
- (B) Reservation
- (C) Iterative Pre-Copy
- (D) Stop-and-Copy

**Q11.** Consider the following two statements about live VM migration:  
- **Statement 1:** In pre-copy live migration, a memory page dirtied repeatedly during migration may be transferred multiple times.  
- **Statement 2:** In post-copy live migration, each memory page is transferred at most once from the source to the destination.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q12.** Why does the destination host send a **gratuitous ARP** packet during the Activation stage of live VM migration?
- (A) To allocate a brand-new IP address from the DHCP server
- (B) To inform network switches that the VM's existing IP/MAC now resides on a new switch port
- (C) To flush dirty memory pages from the source CPU cache
- (D) To terminate all open TCP connections cleanly

**Q13.** Which of the following is the primary guiding principle of **data-intensive computing** in cloud platforms?
- (A) Move massive raw datasets to a central supercomputer for processing
- (B) Move computation close to where the data resides
- (C) Replace all disk storage with CPU registers
- (D) Avoid partitioning datasets across nodes

**Q14.** In Sandpiper, if a hotspot PM has a high-VSR VM that cannot fit directly onto any single destination PM because of insufficient free capacity, what fallback action does Sandpiper take?
- (A) Permanently shuts down the VM
- (B) Performs a **swap** (exchanges a high-VSR VM with a low-VSR VM from another PM)
- (C) Doubles the host's Sandpiper Volume threshold permanently
- (D) Switches the hypervisor from Type-1 to Type-2

**Q15.** *(Trace)* A physical host runs with `cpu=0.90, net=0.00, mem=0.00` (`V1`), while another runs with `cpu=0.50, net=0.50, mem=0.50` (`V2`). Which statement is correct?
- (A) `V1 = 10.0 > V2 = 8.0`; single-resource saturation dominates Sandpiper Volume
- (B) `V2 = 8.0 > V1 = 1.9`; balanced load always has higher volume
- (C) `V1 = V2 = 8.0`
- (D) `V1 = 1.0`, because two resources are idle

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(C)** Static hardware provisioning contradicts rapid elasticity; the five NIST characteristics are on-demand self-service, broad network access, resource pooling, rapid elasticity, and measured service.
2. **(D)** In PaaS, the *provider* manages OS, middleware, and runtime (consumer manages app + data); Statement 2 accurately describes IaaS.
3. **(B)** Popek & Goldberg requires $\text{Sensitive} \subseteq \text{Privileged}$; x86 failed this due to 17 sensitive unprivileged instructions.
4. **(B)** The two definitions are swapped! Full virtualization runs unmodified OS via binary translation/VT-x; paravirtualization modifies the guest OS to use hypercalls.
5. **(B)** Type-1 (bare-metal) hypervisors (e.g., Xen, ESXi, Hyper-V) run directly on physical hardware.
6. **(B)** EPT/RVI performs 2D page-table walks in hardware, avoiding frequent VM-exits needed to synchronize software shadow page tables.
7. **(C)** $V = \frac{1}{1-0.5} \times \frac{1}{1-0.6} \times \frac{1}{1-0.8} = 2 \times 2.5 \times 5 = 25.0$.
8. **(B)** `VSR(VM_A) = 8/4 = 2.0`, `VSR(VM_B) = 4/1 = 4.0`. Sandpiper picks highest VSR to maximize load relief per GB transferred.
9. **(B)** Black-box is OS-agnostic using external metrics only; gray-box inspects OS-level memory/swap and app metrics inside the VM.
10. **(D)** Stop-and-Copy briefly suspends the source VM to transmit the final dirty pages and CPU state.
11. **(A)** Both statements are true; pre-copy resends dirty pages across rounds while post-copy pulls each page at most once.
12. **(B)** Gratuitous ARP updates L2 switch tables so traffic reaches the VM's unchanged IP/MAC at the destination host.
13. **(B)** Moving compute to data minimizes costly network I/O bottlenecks.
14. **(B)** Sandpiper attempts a multi-VM **swap** when no direct one-way migration destination has enough capacity.
15. **(A)** $V_1 = \frac{1}{0.1} \cdot 1 \cdot 1 = 10.0$; $V_2 = 2 \cdot 2 \cdot 2 = 8.0$. Any single resource nearing 100% explodes Volume nonlinearly.

</details>

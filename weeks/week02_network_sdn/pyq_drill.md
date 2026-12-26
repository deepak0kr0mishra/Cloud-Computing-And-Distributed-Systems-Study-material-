# Week 2 PYQ Drill — 15 NPTEL-Style Questions

Attempt all 15 questions closed-book before expanding the answer key at the bottom.

---

**Q1.** In Linux containers (Docker), which kernel mechanism is responsible for **limiting CPU and memory usage** of a container?
- (A) Namespaces
- (B) Control Groups (cgroups)
- (C) Hypercalls
- (D) Shadow page tables

**Q2.** Consider the following two statements:  
- **Statement 1:** Docker containers run their own independent OS kernel inside each container.  
- **Statement 2:** Because containers share the host kernel, they start in milliseconds and have a smaller footprint than traditional VMs.
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q3.** In **SR-IOV** network virtualization, what is assigned directly to a guest VM to achieve near-native network performance?
- (A) Physical Function (PF)
- (B) Virtual Function (VF)
- (C) Open vSwitch kernel daemon
- (D) Loopback `veth` interface

**Q4.** Which statement correctly compares **Open vSwitch (OVS)** and **SR-IOV**?
- (A) OVS bypasses the hypervisor entirely; SR-IOV routes all packets through host CPU
- (B) SR-IOV simplifies live VM migration compared to OVS
- (C) OVS offers greater policy flexibility and easier live migration, while SR-IOV delivers lower CPU overhead and higher line-rate throughput
- (D) Both require modifying the guest OS kernel to use OpenFlow

**Q5.** What is the defining architectural principle of **Software-Defined Networking (SDN)**?
- (A) Combining control and data planes into proprietary ASICs inside every switch
- (B) Decoupling the control plane from the data plane with a logically centralized programmable controller
- (C) Replacing TCP with UDP for all inter-switch forwarding
- (D) Eliminating flow tables from network switches

**Q6.** **OpenFlow** is classified as which type of SDN interface?
- (A) Northbound API (Applications ↔ Controller)
- (B) Southbound API (Controller ↔ Data-plane Switches)
- (C) East-West API (Controller ↔ Controller)
- (D) Hypervisor API (Guest OS ↔ Hardware)

**Q7.** Which three Linux components does **Mininet** combine to emulate a complete SDN network on a single machine?
- (A) Xen, KVM, and QEMU
- (B) Network namespaces (`netns`), `veth` pairs, and Open vSwitch
- (C) SR-IOV, Intel VT-d, and DPDK
- (D) Docker Swarm, Kubernetes, and Etcd

**Q8.** In **VL2** (Virtual Layer 2), which statement about **AA (Application Address)** and **LA (Location Address)** is correct?
- (A) AA changes whenever a VM migrates; LA stays permanently fixed
- (B) AA stays fixed for the VM; LA identifies the physical host/ToR location and changes on migration
- (C) Both AA and LA are replaced by MAC addresses during IP-in-IP encapsulation
- (D) VL2 eliminates the need for any directory lookup service

**Q9.** What load-balancing technique does **VL2** use across a Clos data-center fabric to handle unpredictable traffic matrices without central flow scheduling?
- (A) Round-robin DNS
- (B) Valiant Load Balancing (VLB) with ECMP
- (C) Spanning Tree Protocol (STP)
- (D) Static single-path OSPF

**Q10.** Why can **VXLAN** support vastly more isolated multi-tenant networks than standard IEEE 802.1Q **VLAN**?
- (A) VLAN uses a 12-bit ID (~4K), whereas VXLAN uses a 24-bit VNI (~16.7M)
- (B) VLAN uses 24-bit tags while VXLAN uses 48-bit MAC tags
- (C) VXLAN removes all Ethernet headers permanently
- (D) VLAN cannot traverse Layer 2 switches

**Q11.** Consider the following two statements about **VMware/Nicira NVP**:  
- **Statement 1:** NVP requires replacing all physical top-of-rack and spine switches with custom OpenFlow hardware.  
- **Statement 2:** NVP implements virtual networks using software overlay tunnels between hypervisor vSwitches (OVS).
- (A) Both are true
- (B) Both are false
- (C) Statement 1 is true, Statement 2 is false
- (D) Statement 1 is false, Statement 2 is true

**Q12.** What typical link utilization is achieved by traditional distributed **MPLS / RSVP-TE** WANs versus Google's SDN-driven **B4** inter-DC WAN?
- (A) MPLS: ~95% | B4: ~30%
- (B) MPLS: ~30–40% | B4: nearly 100%
- (C) Both achieve ~50% max utilization
- (D) Both achieve ~99% utilization

**Q13.** What key mechanism does **Microsoft SWAN** use to guarantee **congestion-free updates** when transitioning between routing configurations on an inter-DC WAN?
- (A) Dropping all bulk traffic for 5 minutes during every update
- (B) Reserving a small fraction of **scratch capacity** on every link for multi-stage transitions
- (C) Using Valiant Load Balancing across satellite links
- (D) Disabling OpenFlow counters permanently

**Q14.** *(Numerical)* If **Microsoft SWAN** reserves scratch capacity `s = 0.25` (25%) on each link, what is the upper bound on update stages to transition congestion-free between two valid configurations?
- (A) `2` stages
- (B) `3` stages
- (C) `4` stages
- (D) `5` stages

**Q15.** *(Trace)* An OpenFlow switch has two matching flow rules for an incoming TCP packet to `10.0.0.2:80`:  
- Rule 1: `priority=100, dst_ip=10.0.0.2, action=FORWARD(port 2)`  
- Rule 2: `priority=200, dst_ip=10.0.0.2, dst_port=80, action=DROP`  
What happens to the packet?
- (A) Forwarded to port 2 (shorter match wins)
- (B) Dropped (higher priority rule `200` matches first)
- (C) Sent to controller as `PACKET_IN`
- (D) Duplicated to both port 2 and drop queue

---

<details>
<summary><b>Click to expand Answer Key & 1-Line Explanations</b></summary>

1. **(B)** `cgroups` limit and meter CPU, RAM, and I/O resources; `namespaces` provide visibility isolation.
2. **(D)** Containers *share* the host OS kernel (Statement 1 is false), which directly enables ms startup and small size (Statement 2 is true).
3. **(B)** Each VM receives a lightweight **Virtual Function (VF)** directly; the hypervisor owns the Physical Function (PF).
4. **(C)** OVS is flexible and migration-friendly in software; SR-IOV gives near-native line-rate performance by bypassing the hypervisor switch.
5. **(B)** SDN separates control and data planes, placing control logic in a logically centralized software controller.
6. **(B)** OpenFlow is the canonical **Southbound API** between the SDN controller and switches.
7. **(B)** Mininet creates lightweight virtual topologies using Linux `netns`, `veth` pairs, and OVS switches.
8. **(B)** VL2's Locator/ID split keeps AA stable across VM migrations while updating the `AA -> LA` mapping in the directory service.
9. **(B)** VL2 bounces flows across random intermediate switches using VLB + ECMP to spread load evenly across the Clos fabric.
10. **(A)** 12-bit VLAN = $2^{12} = 4{,}096$ IDs; 24-bit VXLAN VNI = $2^{24} = 16{,}777{,}216$ virtual networks.
11. **(D)** NVP runs purely as software overlays over hypervisor OVS switches with zero changes required to physical switches.
12. **(B)** Greedy distributed RSVP-TE wastes capacity (~30–40% utilized); Google B4's centralized OpenFlow TE drives links near 100%.
13. **(B)** SWAN reserves **scratch capacity $s$** on links to shift traffic safely across valid intermediate states.
14. **(B)** $\lceil 1/s \rceil - 1 = \lceil 1/0.25 \rceil - 1 = 4 - 1 = 3$ stages.
15. **(B)** OpenFlow always selects the matching entry with the **highest priority** (`200 > 100`), so the packet is dropped.

</details>
